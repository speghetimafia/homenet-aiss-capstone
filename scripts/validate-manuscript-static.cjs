// =========================================================================
// HomeNet-AiSS Static LaTeX and Manuscript Consistency Validator
// Governance: PAPER-WORKFLOW-AMENDMENT-20260820-001
// =========================================================================

const fs = require('fs');
const path = require('path');

function validateStaticManuscript() {
  const repoRoot = path.resolve(__dirname, '..');
  const draftsDir = path.join(repoRoot, 'research', 'manuscript-evidence', 'drafts');
  const bibFile = path.join(repoRoot, 'manuscript', 'sn-bibliography.bib');
  const stagingFile = path.join(repoRoot, 'manuscript', 'sn-article-staging.tex');

  const errors = [];

  // 1. Read Bibliography Keys
  if (!fs.existsSync(bibFile)) {
    errors.push('Missing staging bibliography file: manuscript/sn-bibliography.bib');
    return { valid: false, errors };
  }
  const bibContent = fs.readFileSync(bibFile, 'utf8');
  const bibKeyRegex = /@\w+\s*\{\s*([^,]+),/g;
  const bibKeys = new Set();
  let bibMatch;
  while ((bibMatch = bibKeyRegex.exec(bibContent)) !== null) {
    bibKeys.add(bibMatch[1].trim());
  }

  // 2. Read Draft Files
  const draftFiles = fs.readdirSync(draftsDir).filter(f => f.endsWith('.tex'));
  const definedLabels = new Set();
  const definedSections = [];

  draftFiles.forEach(file => {
    const filePath = path.join(draftsDir, file);
    const content = fs.readFileSync(filePath, 'utf8');

    // Check brace balance
    let openBraces = (content.match(/\{/g) || []).length;
    let closeBraces = (content.match(/\}/g) || []).length;
    if (openBraces !== closeBraces) {
      errors.push(`${file}: Brace mismatch (open: ${openBraces}, close: ${closeBraces})`);
    }

    // Check citation keys
    const citeRegex = /\\citep?\{([^}]+)\}/g;
    let citeMatch;
    while ((citeMatch = citeRegex.exec(content)) !== null) {
      const keys = citeMatch[1].split(',').map(k => k.trim());
      keys.forEach(k => {
        if (!bibKeys.has(k)) {
          errors.push(`${file}: Undefined citation key '\\cite{${k}}'`);
        }
      });
    }

    // Check duplicate labels
    const labelRegex = /\\label\{([^}]+)\}/g;
    let labelMatch;
    while ((labelMatch = labelRegex.exec(content)) !== null) {
      const label = labelMatch[1].trim();
      if (definedLabels.has(label)) {
        errors.push(`${file}: Duplicate label definition '\\label{${label}}'`);
      }
      definedLabels.add(label);
    }

    // Check section commands
    const secRegex = /\\section\{([^}]+)\}/g;
    let secMatch;
    while ((secMatch = secRegex.exec(content)) !== null) {
      definedSections.push({ file, title: secMatch[1].trim() });
    }
  });

  // 3. Check staging file input paths
  const stagingContent = fs.readFileSync(stagingFile, 'utf8');
  const inputRegex = /\\input\{([^}]+)\}/g;
  let inputMatch;
  while ((inputMatch = inputRegex.exec(stagingContent)) !== null) {
    const relPath = inputMatch[1].trim();
    const resolvedPath = path.resolve(path.join(repoRoot, 'manuscript'), relPath);
    if (!fs.existsSync(resolvedPath)) {
      errors.push(`sn-article-staging.tex: Input path does not exist '${relPath}' (resolved: ${resolvedPath})`);
    }
  }

  // 4. Check for Stale Numeric Values and Unsafe Claims across all drafts
  const stalePatterns = [
    { pattern: /\b0\.0032\b/, name: 'Stale AND FPR 0.0032 (expected 0.0023)' },
    { pattern: /\b0\.3340\b/, name: 'Stale AND F1 0.3340 (expected 0.283247)' },
    { pattern: /Isolation Forest[^.\n]*FPR[^.\n]*0\.0097/i, name: 'Stale IF FPR 0.0097 (expected 0.0088)' },
    { pattern: /\bL\s*=\s*50\b/, name: 'Stale bootstrap block length L=50 (expected L=100)' },
    { pattern: /\bB\s*=\s*(?:1000|1,000)\b/, name: 'Stale bootstrap replication count B=1000 (expected B=2000)' },
    { pattern: /\b1,000,000\s+(?:timed|scalar|policy|evaluat)/i, name: 'Stale 1,000,000 evaluation count (expected 100,000)' }
  ];

  draftFiles.forEach(file => {
    const filePath = path.join(draftsDir, file);
    const content = fs.readFileSync(filePath, 'utf8');

    stalePatterns.forEach(({ pattern, name }) => {
      if (pattern.test(content)) {
        errors.push(`${file}: Detected ${name}`);
      }
    });
  });

  // 5. Validate Overleaf Transfer Package (self-contained sn-article.tex)
  const overleafArticle = path.join(repoRoot, 'manuscript', 'overleaf-package', 'sn-article.tex');
  const overleafBib = path.join(repoRoot, 'manuscript', 'overleaf-package', 'sn-bibliography.bib');
  if (fs.existsSync(overleafArticle)) {
    const ovContent = fs.readFileSync(overleafArticle, 'utf8');

    // Check brace balance in assembled document
    let ovOpen = (ovContent.match(/\{/g) || []).length;
    let ovClose = (ovContent.match(/\}/g) || []).length;
    if (ovOpen !== ovClose) {
      errors.push(`overleaf-package/sn-article.tex: Brace mismatch (open: ${ovOpen}, close: ${ovClose})`);
    }

    // Ensure no relative repo draft paths
    if (ovContent.includes('../research/manuscript-evidence/drafts/')) {
      errors.push('overleaf-package/sn-article.tex: Contains unresolved repo-relative draft input paths');
    }

    // Check all required section headings exist
    const requiredSections = [
      'Introduction',
      'Related Work',
      'Dataset and Experimental Setup',
      'HomeNet-AiSS System Architecture and Design',
      'Experimental Methodology',
      'Experimental Results',
      'Discussion',
      'Limitations, Threats to Validity',
      'Conclusion and Future Directions'
    ];
    requiredSections.forEach(sec => {
      if (!ovContent.includes(`\\section{${sec}`) && !ovContent.includes(`\\section{${sec.split(',')[0]}`)) {
        errors.push(`overleaf-package/sn-article.tex: Missing required section '${sec}'`);
      }
    });

    // Check abstract presence
    if (!ovContent.includes('\\abstract{')) {
      errors.push('overleaf-package/sn-article.tex: Missing \\abstract{...} environment');
    }
  } else {
    errors.push('Missing manuscript/overleaf-package/sn-article.tex');
  }

  if (!fs.existsSync(overleafBib)) {
    errors.push('Missing manuscript/overleaf-package/sn-bibliography.bib');
  }

  return {
    valid: errors.length === 0,
    errors,
    totalDrafts: draftFiles.length,
    totalBibKeys: bibKeys.size,
    totalLabels: definedLabels.size,
    totalSections: definedSections.length
  };
}

if (require.main === module) {
  const result = validateStaticManuscript();
  if (!result.valid) {
    console.error('Static Manuscript Validation FAILED:');
    result.errors.forEach(e => console.error('  - ' + e));
    process.exit(1);
  }
  console.log(`Static Manuscript Validation PASSED: ${result.totalDrafts} draft files, ${result.totalBibKeys} BibTeX keys, ${result.totalLabels} labels, ${result.totalSections} sections checked.`);
}

module.exports = { validateStaticManuscript };
