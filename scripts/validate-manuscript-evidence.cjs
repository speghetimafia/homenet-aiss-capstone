#!/usr/bin/env node
const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..');
const evidenceDir = path.join(repoRoot, 'research', 'manuscript-evidence');
const promptsDir = path.join(evidenceDir, 'claude-prompts');

function readJson(filename) {
  const filePath = path.join(evidenceDir, filename);
  if (!fs.existsSync(filePath)) {
    throw new Error(`Missing expected manuscript evidence file: ${filename}`);
  }
  return JSON.parse(fs.readFileSync(filePath, 'utf8'));
}

function readText(filename) {
  const filePath = path.join(evidenceDir, filename);
  if (!fs.existsSync(filePath)) {
    throw new Error(`Missing expected manuscript evidence file: ${filename}`);
  }
  return fs.readFileSync(filePath, 'utf8');
}

function validateManuscriptEvidence() {
  const errors = [];

  // 1. Validate Master Registry
  const master = readJson('evidence-registry.json');
  if (master.schema_version !== '1.0.0') {
    errors.push('evidence-registry.json: schema_version must be 1.0.0');
  }
  if (master.governance_status !== 'RESEARCH_SCOPE_COMPLETE_WITH_DECLARED_DEFERRALS') {
    errors.push(`evidence-registry.json: invalid governance_status ${master.governance_status}`);
  }
  if (master.manuscript_readiness_status !== 'MANUSCRIPT_EVIDENCE_CORRECTED_AND_READY_FOR_EXTERNAL_REVIEW') {
    errors.push(`evidence-registry.json: invalid manuscript_readiness_status ${master.manuscript_readiness_status}`);
  }

  const ds = master.frozen_evidence_summary.dataset;
  if (ds.benign_train_rows !== 333556 || ds.benign_validation_rows !== 111183 ||
      ds.benign_final_test_rows !== 111193 || ds.attack_final_test_rows !== 6506674 ||
      ds.total_final_evaluation_rows !== 6617867 || ds.devices_count !== 9 ||
      ds.features_count !== 115 || ds.attack_source_files_count !== 80) {
    errors.push('evidence-registry.json: dataset split counts mismatch frozen authoritative values');
  }

  // 2. Validate RQ1 Master Registry Summary
  const rq1Summary = master.frozen_evidence_summary.rq1;
  if (rq1Summary.h1_status !== 'NOT_SUPPORTED') {
    errors.push('evidence-registry.json: RQ1 H1 status must be NOT_SUPPORTED');
  }
  if (rq1Summary.primary_q01.ae_macro_tpr !== 0.7207 || rq1Summary.primary_q01.ae_macro_fpr !== 0.0097 ||
      rq1Summary.primary_q01.or_macro_fpr !== 0.0162 || rq1Summary.primary_q01.if_macro_fpr !== 0.0088) {
    errors.push('evidence-registry.json: RQ1 primary q=0.01 values do not match frozen values');
  }

  // 3. Validate RQ4 Master Registry Summary
  const rq4Summary = master.frozen_evidence_summary.rq4;
  if (!rq4Summary || rq4Summary.gate_status !== 'RQ4_CLOSED_WITH_FROZEN_FINDINGS') {
    errors.push('evidence-registry.json: RQ4 gate_status must be RQ4_CLOSED_WITH_FROZEN_FINDINGS');
  }
  if (rq4Summary.h5_status !== 'H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD') {
    errors.push('evidence-registry.json: RQ4 H5 status must be H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD');
  }
  if (rq4Summary.accounting.submitted !== 247995 || rq4Summary.accounting.accepted_processed !== 228774 ||
      rq4Summary.accounting.dropped !== 19221 || rq4Summary.accounting.residual !== 0) {
    errors.push('evidence-registry.json: RQ4 accounting does not match frozen values (247995/228774/19221/0)');
  }

  // 4. Validate Table Registry
  const tables = readJson('table-registry.json');
  if (tables.total_tables !== 10 || tables.tables.length !== 10) {
    errors.push(`table-registry.json: expected 10 tables, found ${tables.tables.length}`);
  }

  const t1 = tables.tables.find(t => t.table_id === 'T1');
  if (!t1 || t1.intended_section !== 'Related Work') {
    errors.push('table-registry.json: T1 must be Related Work comparison table');
  }

  const t2 = tables.tables.find(t => t.table_id === 'T2');
  if (!t2 || t2.population_summary.benign_train_rows !== 333556 || t2.population_summary.total_final_evaluation_rows !== 6617867) {
    errors.push('table-registry.json: T2 population summary does not match frozen values');
  }

  const t3 = tables.tables.find(t => t.table_id === 'T3');
  if (!t3 || t3.preprocessing_specifications.features_retained !== 115 ||
      !t3.preprocessing_specifications.normalization.includes('StandardScaler')) {
    errors.push('table-registry.json: T3 preprocessing specifications do not match frozen contract');
  }

  const t4 = tables.tables.find(t => t.table_id === 'T4');
  if (!t4 || t4.detector_specifications.isolation_forest.max_samples !== 'auto' ||
      t4.detector_specifications.autoencoder.batch_size !== 256 ||
      t4.detector_specifications.autoencoder.max_epochs !== 100) {
    errors.push('table-registry.json: T4 detector specifications do not match frozen contract');
  }

  const t5 = tables.tables.find(t => t.table_id === 'T5');
  if (!t5 || !t5.policy_definitions.P0 || !t5.policy_definitions.P1 || !t5.policy_definitions.P2) {
    errors.push('table-registry.json: T5 policy definitions do not match frozen contract');
  }

  const t6 = tables.tables.find(t => t.table_id === 'T6');
  if (!t6 || t6.empirical_values_q01.AE.macro_tpr !== 0.7207 || t6.empirical_values_q01.OR.macro_fpr !== 0.0162 ||
      t6.empirical_values_q01.AND.macro_fpr !== 0.0023 || t6.empirical_values_q01.IF.macro_fpr !== 0.0088 ||
      t6.empirical_values_q05.IF.macro_f1 !== 0.731297 || t6.empirical_values_q05.OR.macro_fpr !== 0.0841) {
    errors.push('table-registry.json: T6 RQ1 primary/secondary values do not match frozen values');
  }

  const t7 = tables.tables.find(t => t.table_id === 'T7');
  const expectedBatches = [1, 16, 64, 256, 1024];
  expectedBatches.forEach(b => {
    if (!t7.throughput_rows_per_sec[`batch_${b}`]) {
      errors.push(`table-registry.json: T7 missing batch size ${b}`);
    }
  });
  if (!t7 || t7.arm64_portability.pass_status !== 'ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE') {
    errors.push('table-registry.json: T7 ARM64 portability status does not match frozen contract');
  }

  const t8 = tables.tables.find(t => t.table_id === 'T8');
  if (!t8 || Math.abs(t8.statistical_summary.delta_ucr.cross_seed_mean - (-0.0032169365237775817)) > 1e-12 ||
      t8.statistical_summary.delta_acr.cross_seed_mean !== 0.0) {
    errors.push('table-registry.json: T8 Delta_UCR / Delta_ACR mean does not match frozen values');
  }

  const t9 = tables.tables.find(t => t.table_id === 'T9');
  if (!t9 || t9.workload_characteristics.total_accounting.submitted !== 247995 ||
      t9.workload_characteristics.total_accounting.dropped !== 19221) {
    errors.push('table-registry.json: T9 RQ4 workload characteristics do not match frozen values');
  }

  const t10 = tables.tables.find(t => t.table_id === 'T10');
  if (!t10 || !t10.governance_scope_matrix || t10.governance_scope_matrix.length < 5) {
    errors.push('table-registry.json: T10 governance scope matrix missing required entries');
  }

  // 5. Validate Figure Registry
  const figures = readJson('figure-registry.json');
  if (figures.total_figures !== 8 || figures.figures.length !== 8) {
    errors.push(`figure-registry.json: expected 8 figures, found ${figures.figures.length}`);
  }

  // 6. Validate Claims & Prohibitions
  const claims = readJson('claim-registry.json');
  if (claims.total_claims !== 15 || claims.claims.length !== 15) {
    errors.push(`claim-registry.json: expected 15 claims, found ${claims.claims.length}`);
  }

  const requiredClaimIds = [
    'CLM-RQ1-A', 'CLM-RQ1-B', 'CLM-RQ1-C', 'CLM-RQ1-D',
    'CLM-RQ2-A', 'CLM-RQ2-B', 'CLM-RQ2-C',
    'CLM-RQ4-A', 'CLM-RQ4-B', 'CLM-RQ4-C', 'CLM-RQ4-D', 'CLM-RQ4-E',
    'CLM-PORT-A', 'CLM-DEFER-A', 'CLM-COMPAT-A'
  ];
  requiredClaimIds.forEach(id => {
    if (!claims.claims.some(c => c.claim_id === id)) {
      errors.push(`claim-registry.json: missing required claim ID '${id}'`);
    }
  });

  const prohibitions = readJson('prohibited-claim-register.json');
  if (prohibitions.total_prohibitions !== 17 || prohibitions.prohibitions.length !== 17) {
    errors.push(`prohibited-claim-register.json: expected 17 prohibitions, found ${prohibitions.prohibitions.length}`);
  }

  // 7. Validate Literature Audit
  const litAudit = readJson('literature-readiness-audit.json');
  if (!Array.isArray(litAudit.literature_coverage_by_area) || litAudit.literature_coverage_by_area.length === 0) {
    errors.push('literature-readiness-audit.json: literature_coverage_by_area must be a non-empty array');
  }
  if (typeof litAudit.verified_doi_count !== 'number' || litAudit.verified_doi_count < 20) {
    errors.push('literature-readiness-audit.json: verified_doi_count must be >= 20');
  }
  if (!litAudit.literature_block_readiness || !litAudit.literature_block_readiness.B01) {
    errors.push('literature-readiness-audit.json: missing literature_block_readiness for B01-B06');
  }

  // 8. Validate Readiness Matrix
  const matrix = readJson('paper-assembly-readiness-matrix.json');
  const validGlobalStatuses = [
    'MANUSCRIPT_EVIDENCE_CORRECTED_AND_READY_FOR_EXTERNAL_REVIEW',
    'MANUSCRIPT_COMPLETE_AND_READY_FOR_OVERLEAF_SYNC',
    'MANUSCRIPT_CONTENT_SCIENTIFICALLY_REVIEWED_READY_FOR_OVERLEAF_INTEGRATION'
  ];
  if (!validGlobalStatuses.includes(matrix.global_status)) {
    errors.push(`paper-assembly-readiness-matrix.json: invalid global_status ${matrix.global_status}`);
  }
  if (matrix.total_blocks !== 30 || matrix.blocks.length !== 30) {
    errors.push(`paper-assembly-readiness-matrix.json: expected 30 blocks, found ${matrix.blocks.length}`);
  }
  const abstractBlock = matrix.blocks.find(b => b.block_id === 'J01');
  if (!abstractBlock || !['WAITING_EVIDENCE', 'SCIENTIFIC_REVIEWED'].includes(abstractBlock.status) || abstractBlock.ready_for_drafting !== false) {
    errors.push('paper-assembly-readiness-matrix.json: Abstract (J01) must be WAITING_EVIDENCE or SCIENTIFIC_REVIEWED and ready_for_drafting false');
  }
  const conclusionBlock = matrix.blocks.find(b => b.block_id === 'I01');
  if (!conclusionBlock || !['WAITING_EVIDENCE', 'SCIENTIFIC_REVIEWED'].includes(conclusionBlock.status) || conclusionBlock.ready_for_drafting !== false) {
    errors.push('paper-assembly-readiness-matrix.json: Conclusion (I01) must be WAITING_EVIDENCE or SCIENTIFIC_REVIEWED and ready_for_drafting false');
  }

  // 9. Validate Claude Prompt Packs (01 through 10)
  const expectedPrompts = [
    '01-rq1-results.md',
    '02-rq1-resource-results.md',
    '03-rq2-results.md',
    '04-rq4-results.md',
    '05-dataset-methodology.md',
    '06-rq1-methodology.md',
    '07-rq2-methodology.md',
    '08-rq4-methodology.md',
    '09-reproducibility.md',
    '10-limitations-threats.md'
  ];

  expectedPrompts.forEach(p => {
    const promptPath = path.join(promptsDir, p);
    if (!fs.existsSync(promptPath)) {
      errors.push(`claude-prompts: missing expected prompt file '${p}'`);
    } else {
      const pText = fs.readFileSync(promptPath, 'utf8');
      if (!pText.includes('You are an academic writing and LaTeX drafting engine only')) {
        errors.push(`claude-prompts/${p}: missing mandatory zero-invention guard`);
      }
      if (!pText.includes('[EVIDENCE REQUIRED]')) {
        errors.push(`claude-prompts/${p}: missing required '[EVIDENCE REQUIRED]' instruction`);
      }
    }
  });

  // 10. Check Prohibited Phrases in Positive Claims & Section Packs
  const packsText = readText('section-evidence-packs.md');
  const claimsText = JSON.stringify(claims.claims.map(c => c.claim_text));

  const strictlyForbiddenPositivePatterns = [
    /\bstate-of-the-art\b/i,
    /\bproven\b/i,
    /\bguarantees\b/i,
    /\battack containment preserved\b/i,
    /\bwithout attack degradation\b/i,
    /\bnon-inferior\b/i,
    /\bequivalent\b(?!\s*to|\s*values)/i,
    /\bcalibrated confidence\b/i,
    /\bJetson Nano performance\b/i,
    /\bVLAN isolation\b/i
  ];

  strictlyForbiddenPositivePatterns.forEach(pat => {
    if (pat.test(claimsText)) {
      errors.push(`claim-registry.json positive claims match prohibited pattern: ${pat}`);
    }
  });

  // 11. Validate Required Frozen RQ2 Summary Schema & Values
  const rq2Summary = master.frozen_evidence_summary.rq2;
  const requiredRq2Fields = [
    'policy_experiment',
    'closure_gate',
    'h2_status',
    'delta_ucr_mean',
    'delta_ucr_sample_sd',
    'delta_ucr_matched_null_p',
    'delta_acr_mean',
    'delta_acr_sample_sd',
    'benign_delta_acs_mean',
    'benign_delta_acs_sample_sd',
    'attack_delta_acs_mean',
    'attack_delta_acs_sample_sd',
    'p0_mean_latency_ns',
    'p0_median_latency_ns',
    'p1_mean_latency_ns',
    'p1_median_latency_ns',
    'p2_mean_latency_ns',
    'p2_median_latency_ns',
    'p2_minus_p1_mean_latency_diff_ns',
    'p2_minus_p1_median_latency_diff_ns'
  ];

  requiredRq2Fields.forEach(field => {
    if (rq2Summary[field] === undefined || rq2Summary[field] === null) {
      errors.push(`evidence-registry.json: frozen_evidence_summary.rq2 is missing required field '${field}'`);
    }
  });

  if (rq2Summary.attack_delta_acs_mean !== 0.0) {
    errors.push(`evidence-registry.json: attack_delta_acs_mean must be 0.0 (found ${rq2Summary.attack_delta_acs_mean})`);
  }
  if (rq2Summary.attack_delta_acs_sample_sd !== 0.0) {
    errors.push(`evidence-registry.json: attack_delta_acs_sample_sd must be 0.0 (found ${rq2Summary.attack_delta_acs_sample_sd})`);
  }
  if (rq2Summary.delta_acr_mean !== 0.0 || rq2Summary.delta_acr_sample_sd !== 0.0) {
    errors.push('evidence-registry.json: delta_acr_mean and delta_acr_sample_sd must be 0.0');
  }

  const p1Mean = rq2Summary.p1_mean_latency_ns;
  const p2Mean = rq2Summary.p2_mean_latency_ns;
  const p1Median = rq2Summary.p1_median_latency_ns;
  const p2Median = rq2Summary.p2_median_latency_ns;
  const meanDiff = rq2Summary.p2_minus_p1_mean_latency_diff_ns;
  const medianDiff = rq2Summary.p2_minus_p1_median_latency_diff_ns;

  if (Math.abs(p1Mean - 641.51076) > 1e-4 || Math.abs(p2Mean - 721.60112) > 1e-4) {
    errors.push(`evidence-registry.json: P1/P2 mean latencies mismatch frozen benchmarks (${p1Mean}, ${p2Mean})`);
  }
  if (Math.abs(meanDiff - 80.09036) > 1e-4) {
    errors.push(`evidence-registry.json: P2-P1 mean latency difference must be 80.09036 ns (found ${meanDiff})`);
  }
  if (p1Median !== 612 || p2Median !== 731 || medianDiff !== 119) {
    errors.push(`evidence-registry.json: P1/P2 median latencies or difference mismatch frozen values (${p1Median}, ${p2Median}, diff ${medianDiff})`);
  }

  // Ensure positive text does not misstate 80 ns as median or 119 ns as mean
  const combinedPositiveText = packsText + ' ' + claimsText + ' ' + JSON.stringify(tables);
  if (/\b(?:~?\s*80(?:\.09)?\s*ns\s+(?:higher\s+)?median|median\s+(?:overhead\s+of\s+~?\s*80|latency\s+~?\s*80|diff\w*\s+~?\s*80))\b/i.test(combinedPositiveText)) {
    errors.push('Found prohibited formulation: 80 ns described as median latency difference instead of mean difference');
  }
  if (/\b(?:119\s*ns\s+(?:higher\s+)?mean|mean\s+(?:overhead\s+of\s+119|latency\s+119|diff\w*\s+119))\b/i.test(combinedPositiveText)) {
    errors.push('Found prohibited formulation: 119 ns described as mean latency difference instead of median difference');
  }

  // 12. Validate Split Terminology (must be source-order contiguous, not temporal split)
  if (/\btemporal\s+split\b/i.test(packsText) || /\btemporal\s+contiguous\b/i.test(packsText)) {
    errors.push('section-evidence-packs.md contains unsupported "temporal split" or "temporal contiguous" phrasing');
  }
  if (!packsText.includes('source-order contiguous')) {
    errors.push('section-evidence-packs.md must include approved "source-order contiguous" split description');
  }

  // Ensure no wrong split numbers (41,200) in section packs or table registry
  if (packsText.includes('41,200') || JSON.stringify(tables).includes('41200')) {
    errors.push('Section packs or tables contain erroneous 41,200 split row count');
  }

  if (errors.length > 0) {
    console.error('Manuscript Evidence Validation FAILED with errors:');
    errors.forEach(e => console.error(`  - ${e}`));
    return false;
  }

  console.log('Manuscript Evidence Validation PASSED: All 8 registries reconciled and consistent with frozen research contracts.');
  return true;
}

if (require.main === module) {
  const passed = validateManuscriptEvidence();
  process.exit(passed ? 0 : 1);
}

module.exports = { validateManuscriptEvidence };
