#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const { ExitError, runMain } = require('./lib/cli-exit.cjs');

const MAX_INPUT_BYTES = 1024 * 1024;
const STATUS_EVIDENCE_KEYS = Object.freeze({
  research_gate_status: 'research_gate',
  hypothesis_outcome: 'hypothesis',
});
const ENGINEERING_COMPLETION_PATTERN = /\b(?:GSD[ -]Ship|engineering acceptance|validator success|implementation completion)\b/i;
const RESEARCH_VALIDATION_CLAIM_PATTERN = /\b(?:research[- ]gate (?:approval|pass(?:age)?|passed)|hypothesis support(?:ed)?|supported hypothesis|scientific validation|publication evidence|paper claim validation)\b/i;

function diagnostic(pathname, message) {
  return { path: pathname, message };
}

function result(diagnostics) {
  return { ok: diagnostics.length === 0, diagnostics };
}

function recordEntries(record) {
  const entries = [{ record, path: '$' }];
  if (Array.isArray(record.records)) {
    record.records.forEach((item, index) => entries.push({ item, record: item, path: `$.records[${index}]` }));
  }
  return entries;
}

function valueAt(object, dottedPath) {
  return dottedPath.split('.').reduce((value, key) => (value == null ? undefined : value[key]), object);
}

function hasNonNullFinalValue(value, pathname, diagnostics) {
  if (Array.isArray(value)) {
    value.forEach((item, index) => hasNonNullFinalValue(item, `${pathname}[${index}]`, diagnostics));
    return;
  }
  if (!value || typeof value !== 'object') return;
  for (const [key, item] of Object.entries(value)) {
    const itemPath = `${pathname}.${key}`;
    if (/^(final_|selected_)/.test(key) && item !== null && item !== false) {
      diagnostics.push(diagnostic(itemPath, 'NON-FINAL records cannot carry selected final methodological values.'));
    }
    hasNonNullFinalValue(item, itemPath, diagnostics);
  }
}

function validateStatusSeparation(record) {
  const diagnostics = [];
  for (const entry of recordEntries(record)) {
    const current = entry.record;
    const evidence = current && typeof current.decision_evidence === 'object' && !Array.isArray(current.decision_evidence)
      ? current.decision_evidence
      : {};
    if (current?.research_gate_status === 'approved' && (!Array.isArray(evidence.research_gate) || evidence.research_gate.length === 0)) {
      diagnostics.push(diagnostic(`${entry.path}.research_gate_status`, 'Research approval requires separate research_gate decision evidence.'));
    }
    if (current?.hypothesis_outcome && current.hypothesis_outcome !== 'not_evaluated' && (!Array.isArray(evidence.hypothesis) || evidence.hypothesis.length === 0)) {
      diagnostics.push(diagnostic(`${entry.path}.hypothesis_outcome`, 'A hypothesis outcome requires separate hypothesis decision evidence.'));
    }
  }
  return result(diagnostics);
}

function validateExpectPending(record, filename = '<record>') {
  const diagnostics = [];
  for (const entry of recordEntries(record)) {
    const current = entry.record;
    if (!current || typeof current !== 'object' || Array.isArray(current)) continue;
    const prefix = filename ? `${filename}:${entry.path}` : entry.path;
    if (current.research_gate_status !== undefined && current.research_gate_status !== 'pending') {
      diagnostics.push(diagnostic(`${prefix}.research_gate_status`, 'Expected-pending validation requires research_gate_status to remain pending.'));
    }
    if (current.hypothesis_outcome !== undefined && current.hypothesis_outcome !== 'not_evaluated') {
      diagnostics.push(diagnostic(`${prefix}.hypothesis_outcome`, 'Expected-pending validation requires hypotheses to remain not_evaluated.'));
    }
    if (current.claim_status === 'frozen') {
      diagnostics.push(diagnostic(`${prefix}.claim_status`, 'Expected-pending validation rejects frozen claims before human approval.'));
    }
    if (current.contract_status === 'frozen') {
      diagnostics.push(diagnostic(`${prefix}.contract_status`, 'Expected-pending validation rejects frozen contracts before human approval.'));
    }
    if (current.gate_status !== undefined && !['pending', 'proposed'].includes(current.gate_status)) {
      diagnostics.push(diagnostic(`${prefix}.gate_status`, 'Expected-pending validation requires gate_status to remain pending or proposed.'));
    }
  }
  return result(diagnostics);
}

function validateStructuredRecord(record, schema) {
  const diagnostics = [];
  const identityRequired = schema?.$defs?.identity?.required || [];
  const statuses = schema?.$defs?.statusSeparation || {};
  const artifactStatuses = schema?.artifact_status || [];
  const entries = recordEntries(record);
  const identifiers = new Map();

  for (const entry of entries) {
    const current = entry.record;
    if (!current || typeof current !== 'object' || Array.isArray(current)) {
      diagnostics.push(diagnostic(entry.path, 'Record must be an object.'));
      continue;
    }
    for (const field of identityRequired) {
      if (current[field] === undefined || current[field] === null || current[field] === '') {
        diagnostics.push(diagnostic(`${entry.path}.${field}`, 'Required field is missing.'));
      }
    }
    if (current.record_id) {
      if (identifiers.has(current.record_id)) {
        diagnostics.push(diagnostic(`${entry.path}.record_id`, `Duplicate record_id also used at ${identifiers.get(current.record_id)}.`));
      } else {
        identifiers.set(current.record_id, entry.path);
      }
    }
    if (current.artifact_status && !artifactStatuses.includes(current.artifact_status)) {
      diagnostics.push(diagnostic(`${entry.path}.artifact_status`, 'artifact_status is not in the controlled vocabulary.'));
    }
    for (const [field, vocabulary] of Object.entries(statuses)) {
      if (current[field] !== undefined && !vocabulary.includes(current[field])) {
        diagnostics.push(diagnostic(`${entry.path}.${field}`, `${field} is not in its controlled vocabulary.`));
      }
    }
    if (current.decision_evidence !== undefined && (typeof current.decision_evidence !== 'object' || Array.isArray(current.decision_evidence))) {
      diagnostics.push(diagnostic(`${entry.path}.decision_evidence`, 'decision_evidence must be an object with independent evidence arrays.'));
    }
    if (current.artifact_status === 'NON-FINAL') {
      if (current.claim_status === 'frozen') {
        diagnostics.push(diagnostic(`${entry.path}.claim_status`, 'NON-FINAL records cannot freeze claims.'));
      }
      if (current.contract_status === 'frozen') {
        diagnostics.push(diagnostic(`${entry.path}.contract_status`, 'NON-FINAL records cannot freeze contracts.'));
      }
      hasNonNullFinalValue(current.methodology, `${entry.path}.methodology`, diagnostics);
    }

    for (const [key] of Object.entries(current)) {
      if (/(secret|credential|password|access_token|raw_dataset|pcap|final_test_label)/i.test(key)) {
        diagnostics.push(diagnostic(`${entry.path}.${key}`, 'Synthetic Phase 0 fixtures must not contain secrets, raw datasets, PCAPs, or final-test labels.'));
      }
    }
  }

  for (const entry of entries) {
    const current = entry.record;
    if (!current || typeof current !== 'object') continue;
    if (current.gate_ref && !identifiers.has(current.gate_ref)) {
      diagnostics.push(diagnostic(`${entry.path}.gate_ref`, `Unknown gate reference: ${current.gate_ref}.`));
    }
    if (Array.isArray(current.references)) {
      current.references.forEach((reference, index) => {
        if (!identifiers.has(reference)) {
          diagnostics.push(diagnostic(`${entry.path}.references[${index}]`, `Unknown cross-record reference: ${reference}.`));
        }
      });
    }
  }

  diagnostics.push(...validateStatusSeparation(record).diagnostics);
  return result(diagnostics);
}

function loadAreaManifest(schema) {
  if (!schema || typeof schema !== 'object' || !schema.areas || typeof schema.areas !== 'object') {
    return {};
  }
  return schema.areas;
}

function resolveWithinRoot(root, inputPath) {
  const absoluteRoot = path.resolve(root);
  const resolved = path.resolve(absoluteRoot, inputPath);
  if (resolved !== absoluteRoot && !resolved.startsWith(`${absoluteRoot}${path.sep}`)) {
    throw new ExitError(2, `Path is outside --root: ${inputPath}`);
  }
  return resolved;
}

function readBoundedFile(filePath) {
  const info = fs.statSync(filePath);
  if (!info.isFile()) throw new ExitError(2, `Path is not a file: ${filePath}`);
  if (info.size > MAX_INPUT_BYTES) throw new ExitError(2, `Input exceeds ${MAX_INPUT_BYTES} byte limit: ${filePath}`);
  return fs.readFileSync(filePath, 'utf8');
}

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function hasNonemptySection(content, section) {
  const lines = String(content).split(/\r?\n/);
  const heading = new RegExp(`^#{1,6}\\s+${escapeRegExp(section)}\\s*$`);
  const start = lines.findIndex((line) => heading.test(line));
  if (start === -1) return false;
  for (let index = start + 1; index < lines.length; index += 1) {
    if (/^#{1,6}\s+/.test(lines[index])) return false;
    if (lines[index].trim()) return true;
  }
  return false;
}

function validateTerminology(content, filename = '<document>') {
  const diagnostics = [];
  const lines = String(content).split(/\r?\n/);
  const isCaveat = (line) => /\b(must not|do not|does not (?:mean|establish|prove|imply|validate)|not a|not exact|prohibited|caveat|avoid|unless experimentally validated|unless (?:an? )?explicitly approved (?:exception )?experiment)\b/i.test(line);
  lines.forEach((line, index) => {
    if (isCaveat(line)) return;
    const pathname = `${filename}:${index + 1}`;
    if (/\bcalibrated confidence\b/i.test(line)) {
      diagnostics.push(diagnostic(pathname, 'Unsupported uncertainty claim: use detector consensus, model agreement, or reliability proxy unless experimentally validated.'));
    }
    if (/\b(VLAN isolation|VLAN quarantine)\b/i.test(line) && /\b(DROP|iptables|nftables|BLOCK|CONTAIN)\b/i.test(line)) {
      diagnostics.push(diagnostic(pathname, 'Unsupported network-action claim: firewall DROP is BLOCK/CONTAIN, not VLAN isolation.'));
    }
    if (/\b(OUI|manufacturer)\b/i.test(line) && /\b(CVE|CVSS)\b/i.test(line)) {
      diagnostics.push(diagnostic(pathname, 'Unsupported vulnerability-precision claim: OUI/manufacturer heuristics are not exact device CVE/CVSS data.'));
    }
    if (/\b(?:confirmed[- ]malicious|malicious|deception|honeypot)\b/i.test(line)
      && /\b(?:trusted[- ]benign|benign normality|normality[- ]training|normality model)\b/i.test(line)) {
      diagnostics.push(diagnostic(pathname, 'Unsupported training-data claim: confirmed-malicious or deception observations cannot become trusted-benign normality training without an explicitly approved exception experiment.'));
    }
    if (ENGINEERING_COMPLETION_PATTERN.test(line) && RESEARCH_VALIDATION_CLAIM_PATTERN.test(line)) {
      diagnostics.push(diagnostic(pathname, 'Engineering Ship, acceptance, validator success, and implementation completion cannot establish research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation.'));
    }
  });
  return result(diagnostics);
}

function extractDocumentStatus(content) {
  const status = {};
  for (const field of ['engineering_acceptance_status', 'research_gate_status', 'hypothesis_outcome']) {
    const match = content.match(new RegExp(`^\\s*${field}\\s*:\\s*([A-Za-z_]+)\\s*$`, 'm'));
    if (match) status[field] = match[1];
  }
  for (const [field, evidenceKey] of Object.entries(STATUS_EVIDENCE_KEYS)) {
    if (!status[field]) continue;
    const match = content.match(new RegExp(`^\\s*decision_evidence\\.${evidenceKey}\\s*:\\s*\\[([^\\]]*)\\]\\s*$`, 'm'));
    status.decision_evidence ||= {};
    status.decision_evidence[evidenceKey] = match && match[1].trim() ? match[1].split(',').map((item) => item.trim()) : [];
  }
  return status;
}

function validateResourceBenchmarkContract(record, filename = 'research/contracts/rq1-resource-benchmark-contract.json') {
  const diagnostics = [];
  const prefix = filename ? `${filename}:` : '';

  if (!record || typeof record !== 'object') {
    return result([diagnostic(`${prefix}$`, 'Resource benchmark contract must be an object.')]);
  }

  if (record.record_id !== 'rq1-resource-benchmark-contract-00') {
    diagnostics.push(diagnostic(`${prefix}$.record_id`, `Expected record_id rq1-resource-benchmark-contract-00, got ${record.record_id}`));
  }
  if (record.artifact_status !== 'NON-FINAL') {
    diagnostics.push(diagnostic(`${prefix}$.artifact_status`, `Expected artifact_status NON-FINAL, got ${record.artifact_status}`));
  }
  if (record.contract_status !== 'proposed') {
    diagnostics.push(diagnostic(`${prefix}$.contract_status`, `Expected contract_status proposed, got ${record.contract_status}`));
  }
  if (record.protocol_status !== 'frozen') {
    diagnostics.push(diagnostic(`${prefix}$.protocol_status`, `Expected protocol_status frozen, got ${record.protocol_status}`));
  }
  if (record.engineering_acceptance_status !== 'passed') {
    diagnostics.push(diagnostic(`${prefix}$.engineering_acceptance_status`, `Expected engineering_acceptance_status passed, got ${record.engineering_acceptance_status}`));
  }
  if (record.research_gate_status !== 'pending') {
    diagnostics.push(diagnostic(`${prefix}$.research_gate_status`, `Expected research_gate_status pending, got ${record.research_gate_status}`));
  }
  if (record.hypothesis_outcome !== 'not_evaluated') {
    diagnostics.push(diagnostic(`${prefix}$.hypothesis_outcome`, `Expected hypothesis_outcome not_evaluated, got ${record.hypothesis_outcome}`));
  }

  const spec = record.records && record.records[0] ? record.records[0] : null;
  if (!spec) {
    diagnostics.push(diagnostic(`${prefix}$.records[0]`, 'Missing primary resource benchmark specification record.'));
    return result(diagnostics);
  }

  const expectedFields = {
    record_id: 'CONTRACT-RQ1-RESOURCE-BENCHMARK-001',
    protocol_status: 'frozen',
    engineering_acceptance_status: 'passed',
    research_gate_status: 'pending',
    hypothesis_outcome: 'not_evaluated',
    rq1_wording: 'How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?',
    rq1_wording_changed: false,
    primary_measurement_platform: 'DEVELOPMENT_HOST_X86_64',
    formal_resource_mode: 'FORMAL_DEVELOPMENT_HOST_RESOURCE',
    primary_execution_backend: 'CPU_ONLY_SINGLE_THREAD',
    if_execution_device: 'CPU',
    ae_execution_device: 'CPU',
    cuda_accelerated_x86_resource: 'NOT_PRIMARY',
    development_host_fingerprint_status: 'OBSERVED_AND_FROZEN',
    authorized_development_host_fingerprint_sha256: '21abe649a5da84f3a38da649ed53129076038e8c8c314af5ca4bad6a4cad237f',
    deployment_target: 'NVIDIA Jetson Nano Developer Kit 4GB',
    portability_evidence_mode: 'ARM64_LINUX_USERSPACE_PORTABILITY',
    physical_jetson_resource_benchmark: 'DEFERRED_HARDWARE_UNAVAILABLE',
    physical_jetson_deployment_validation: 'DEFERRED_UNTIL_FINAL_DEMONSTRATION_HARDWARE_AVAILABLE',
    no_jetson_specific_performance_claims: true,
    x86_to_jetson_resource_transferability: 'UNKNOWN',
    workload_id: 'WORKLOAD-RQ1-BENIGN-VAL-111183-V1',
    authorized_workload_manifest_sha256: '278d58d1eed7cbe94dd5d8ecf17210c15befe77ab8c946ac2438dfc1850e8742',
    source_partition: 'BENIGN_VALIDATION',
    total_validation_rows: 111183,
    total_devices: 9,
    feature_count: 115,
    canonical_dtype: '<f4',
    dataset_id: 'DS-NBAIOT-UCI-2018',
    governed_source_zip_sha256: '64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b',
    schema_header_sha256: '5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983',
    split_contract_sha256: '8a2015b044dc1b948ec3df3c128d5f76248539b0556dbc6de8cdab8c730015e7',
    freeze_manifest_sha256: '747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b',
    final_test_access_prohibited: true,
    final_test_rows_accessed: 0,
  };

  for (const [key, expectedVal] of Object.entries(expectedFields)) {
    if (spec[key] !== expectedVal) {
      diagnostics.push(diagnostic(`${prefix}$.records[0].${key}`, `Expected ${key} to be ${JSON.stringify(expectedVal)}, got ${JSON.stringify(spec[key])}`));
    }
  }

  const amendment = record.amendment || {};
  const expectedAmendment = {
    amendment_id: 'AMENDMENT-RQ1-RES-PLATFORM-20260816-001',
    rq1_wording: 'How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?',
    rq1_wording_changed: false,
    primary_measurement_platform: 'DEVELOPMENT_HOST_X86_64',
    formal_resource_mode: 'FORMAL_DEVELOPMENT_HOST_RESOURCE',
    primary_execution_backend: 'CPU_ONLY_SINGLE_THREAD',
    if_execution_device: 'CPU',
    ae_execution_device: 'CPU',
    cuda_accelerated_x86_resource: 'NOT_PRIMARY',
    development_host_fingerprint_status: 'OBSERVED_AND_FROZEN',
    authorized_development_host_fingerprint_sha256: '21abe649a5da84f3a38da649ed53129076038e8c8c314af5ca4bad6a4cad237f',
    deployment_target: 'NVIDIA Jetson Nano Developer Kit 4GB',
    portability_evidence_mode: 'ARM64_LINUX_USERSPACE_PORTABILITY',
    physical_jetson_resource_benchmark: 'DEFERRED_HARDWARE_UNAVAILABLE',
    physical_jetson_deployment_validation: 'DEFERRED_UNTIL_FINAL_DEMONSTRATION_HARDWARE_AVAILABLE',
    no_jetson_specific_performance_claims: true,
    x86_to_jetson_resource_transferability: 'UNKNOWN',
    final_test_access_prohibited: true,
    final_test_rows_accessed: 0,
  };

  for (const [key, expectedVal] of Object.entries(expectedAmendment)) {
    if (amendment[key] !== expectedVal) {
      diagnostics.push(diagnostic(`${prefix}$.amendment.${key}`, `Expected amendment.${key} to be ${JSON.stringify(expectedVal)}, got ${JSON.stringify(amendment[key])}`));
    }
  }

  const bundle = spec.portable_workload_bundle || {};
  const expectedBundle = {
    bundle_id: 'BUNDLE-RQ1-RESOURCE-WORKLOAD-V1',
    filename: 'rq1-resource-workload-v1.tar.gz',
    sha256: '581fb38398f916c0969209f3b9f4ee96cce147b097775c398e5ea58933dae230',
    size_bytes: 49653321,
    file_count: 20,
    inventory_path: 'research/workloads/rq1-resource/bundle-inventory.json',
    inventory_sha256: 'fa8252e2c5b2ed17976386e6849170bdaf060d6ab92f571e5ac512de33cdd1d6',
    workload_manifest_sha256: '278d58d1eed7cbe94dd5d8ecf17210c15befe77ab8c946ac2438dfc1850e8742',
    storage_policy: 'EXTERNAL_GITIGNORED',
  };

  for (const [key, expectedVal] of Object.entries(expectedBundle)) {
    if (bundle[key] !== expectedVal) {
      diagnostics.push(diagnostic(`${prefix}$.records[0].portable_workload_bundle.${key}`, `Expected portable_workload_bundle.${key} to be ${JSON.stringify(expectedVal)}, got ${JSON.stringify(bundle[key])}`));
    }
  }

  return result(diagnostics);
}

function validatePolicyEvaluationContract(record, filename = 'research/contracts/rq2-policy-evaluation-contract.json') {
  const diagnostics = [];
  const prefix = filename ? `${filename}:` : '';

  if (!record || typeof record !== 'object') {
    return result([diagnostic(`${prefix}$`, 'Policy evaluation contract must be an object.')]);
  }

  if (record.record_id !== 'rq2-policy-evaluation-contract-00') {
    diagnostics.push(diagnostic(`${prefix}$.record_id`, `Expected record_id rq2-policy-evaluation-contract-00, got ${record.record_id}`));
  }
  if (record.contract_status !== 'frozen') {
    diagnostics.push(diagnostic(`${prefix}$.contract_status`, `Expected contract_status frozen, got ${record.contract_status}`));
  }
  if (record.protocol_status !== 'frozen') {
    diagnostics.push(diagnostic(`${prefix}$.protocol_status`, `Expected protocol_status frozen, got ${record.protocol_status}`));
  }
  if (record.engineering_acceptance_status !== 'passed') {
    diagnostics.push(diagnostic(`${prefix}$.engineering_acceptance_status`, `Expected engineering_acceptance_status passed, got ${record.engineering_acceptance_status}`));
  }
  if (record.research_gate_status !== 'pending') {
    diagnostics.push(diagnostic(`${prefix}$.research_gate_status`, `Expected research_gate_status pending, got ${record.research_gate_status}`));
  }
  if (record.hypothesis_outcome !== 'not_evaluated') {
    diagnostics.push(diagnostic(`${prefix}$.hypothesis_outcome`, `Expected hypothesis_outcome not_evaluated, got ${record.hypothesis_outcome}`));
  }

  const spec = record.rq2_specification || {};
  if (spec.rq2_question_exact !== 'Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?') {
    diagnostics.push(diagnostic(`${prefix}$.rq2_specification.rq2_question_exact`, 'Exact RQ2 wording mismatch.'));
  }
  if (spec.hypothesis_h2_exact !== 'Consensus-gated response demotion will reduce unnecessary BLOCK_CONTAIN actions relative to the matched contextual policy; the magnitude of that reduction and the associated changes in attack containment and action severity will be quantified under the governed controlled-context evaluation.') {
    diagnostics.push(diagnostic(`${prefix}$.rq2_specification.hypothesis_h2_exact`, 'Exact H2 wording mismatch.'));
  }
  if (spec.policy_superiority_from_delta_ucr_alone !== 'PROHIBITED') {
    diagnostics.push(diagnostic(`${prefix}$.rq2_specification.policy_superiority_from_delta_ucr_alone`, 'Policy superiority from Delta_UCR alone must be PROHIBITED.'));
  }
  if (!spec.structural_monotonicity || spec.structural_monotonicity.truth_table_proven !== true) {
    diagnostics.push(diagnostic(`${prefix}$.rq2_specification.structural_monotonicity`, 'Structural monotonicity truth table must be proven.'));
  }

  const seeds = record.detector_signals?.ae_seed_policy?.retained_seeds;
  if (!Array.isArray(seeds) || seeds.length !== 5 || !seeds.includes(42) || !seeds.includes(1337) || !seeds.includes(2026) || !seeds.includes(7) || !seeds.includes(99)) {
    diagnostics.push(diagnostic(`${prefix}$.detector_signals.ae_seed_policy.retained_seeds`, 'Must retain all 5 AE seeds [42, 1337, 2026, 7, 99].'));
  }

  const ctx = record.scenario_and_context_protocol?.context_regimes || {};
  if (!ctx.CTX_LOW || !ctx.CTX_HIGH || ctx.CTX_LOW.within_unit_weight !== 0.5 || ctx.CTX_HIGH.within_unit_weight !== 0.5) {
    diagnostics.push(diagnostic(`${prefix}$.scenario_and_context_protocol.context_regimes`, 'Controlled context must define CTX_LOW and CTX_HIGH with equal 0.5 weights.'));
  }

  const resampling = record.resampling_and_inference_protocol || {};
  if (resampling.amendment_id !== 'AMEND-RQ2-STAT-20260817-002') {
    diagnostics.push(diagnostic(`${prefix}$.resampling_and_inference_protocol.amendment_id`, 'Expected amendment AMEND-RQ2-STAT-20260817-002.'));
  }
  if (resampling.benign_resampling?.block_length_L !== 100) {
    diagnostics.push(diagnostic(`${prefix}$.resampling_and_inference_protocol.benign_resampling.block_length_L`, 'Expected block length L=100.'));
  }
  if (resampling.confidence_interval?.replicates_B !== 2000) {
    diagnostics.push(diagnostic(`${prefix}$.resampling_and_inference_protocol.confidence_interval.replicates_B`, 'Expected B=2000 replicates.'));
  }
  if (resampling.rng_policy?.master_seed !== 20260817) {
    diagnostics.push(diagnostic(`${prefix}$.resampling_and_inference_protocol.rng_policy.master_seed`, 'Expected master RNG seed 20260817.'));
  }
  if (resampling.acr_safety_claim_boundary?.no_noninferiority_claim_authorized !== true) {
    diagnostics.push(diagnostic(`${prefix}$.resampling_and_inference_protocol.acr_safety_claim_boundary.no_noninferiority_claim_authorized`, 'Non-inferiority claim must be unauthorized.'));
  }

  return result(diagnostics);
}


function validateDocument(area, options = {}) {
  const root = path.resolve(options.root || process.cwd());
  const schema = options.schema || JSON.parse(readBoundedFile(resolveWithinRoot(root, 'schemas/phase0/research-contract.schema.json')));
  const manifest = loadAreaManifest(schema);
  const specification = manifest[area];
  if (!specification) return result([diagnostic('$.area', `Unknown validation area: ${area}.`)]);
  const diagnostics = [];
  for (const fileSpec of specification.files || []) {
    const absolutePath = resolveWithinRoot(root, fileSpec.path);
    if (!fs.existsSync(absolutePath)) {
      diagnostics.push(diagnostic(fileSpec.path, 'Required area artifact is missing.'));
      continue;
    }
    const content = readBoundedFile(absolutePath);
    for (const section of fileSpec.sections || []) {
      if (!new RegExp(`^#{1,6}\\s+${section.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\$&')}\\s*$`, 'm').test(content)) {
        diagnostics.push(diagnostic(fileSpec.path, `Missing required section: ${section}.`));
      }
    }
    for (const section of fileSpec.required_nonempty_sections || []) {
      if (!hasNonemptySection(content, section)) {
        diagnostics.push(diagnostic(fileSpec.path, `Required section has no content: ${section}.`));
      }
    }
    if (fileSpec.fields && fileSpec.fields.length > 0) {
      if (fileSpec.path.endsWith('.json')) {
        const parsed = JSON.parse(content);
        for (const field of fileSpec.fields) {
          if (valueAt(parsed, field) === undefined) diagnostics.push(diagnostic(fileSpec.path, `Missing required field: ${field}.`));
        }
        if (options.expectPending) {
          diagnostics.push(...validateExpectPending(parsed, fileSpec.path).diagnostics);
        }
        if (fileSpec.path.includes('rq1-resource-benchmark-contract.json') || parsed.record_kind === 'resource_benchmark_contract') {
          diagnostics.push(...validateResourceBenchmarkContract(parsed, fileSpec.path).diagnostics);
        }
        if (fileSpec.path.includes('rq2-policy-evaluation-contract.json') || parsed.record_kind === 'policy_evaluation_contract') {
          diagnostics.push(...validatePolicyEvaluationContract(parsed, fileSpec.path).diagnostics);
        }
      } else {
        for (const field of fileSpec.fields) {
          if (!new RegExp(`^\\s*${field.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\$&')}\\s*:`, 'm').test(content)) {
            diagnostics.push(diagnostic(fileSpec.path, `Missing required field: ${field}.`));
          }
        }
      }
    }
    diagnostics.push(...validateTerminology(content, fileSpec.path).diagnostics);
    const status = extractDocumentStatus(content);
    diagnostics.push(...validateStatusSeparation(status).diagnostics.map((item) => ({
      ...item,
      path: `${fileSpec.path}:${item.path}`,
    })));
  }
  return result(diagnostics);
}

function printDiagnostics(diagnostics) {
  for (const item of diagnostics) process.stderr.write(`${item.path}: ${item.message}\n`);
}

function parseArgs(argv) {
  const parsed = { root: process.cwd() };
  for (let index = 0; index < argv.length; index += 1) {
    const argument = argv[index];
    if (argument === '--all' || argument === '--self-test' || argument === '--expect-pending') parsed[argument.slice(2)] = true;
    else if (argument === '--fixture' || argument === '--area' || argument === '--root') {
      const value = argv[index + 1];
      if (!value) throw new ExitError(2, `${argument} requires a value.`);
      parsed[argument.slice(2)] = value;
      index += 1;
    } else {
      throw new ExitError(2, `Unknown argument: ${argument}`);
    }
  }
  return parsed;
}

function main(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);
  const root = path.resolve(args.root);
  const schema = JSON.parse(readBoundedFile(resolveWithinRoot(root, 'schemas/phase0/research-contract.schema.json')));
  const diagnostics = [];
  if (args.fixture) {
    const fixturePath = resolveWithinRoot(root, args.fixture);
    const fixtureContent = readBoundedFile(fixturePath);
    if (path.extname(fixturePath).toLowerCase() === '.json') {
      diagnostics.push(...validateStructuredRecord(JSON.parse(fixtureContent), schema).diagnostics);
    } else if (['.md', '.mdx', '.txt'].includes(path.extname(fixturePath).toLowerCase())) {
      diagnostics.push(...validateTerminology(fixtureContent, args.fixture).diagnostics);
    } else {
      throw new ExitError(2, `Unsupported fixture type: ${args.fixture}`);
    }
  }
  if (args.area) diagnostics.push(...validateDocument(args.area, { root, schema, expectPending: args['expect-pending'] }).diagnostics);
  if (args.all) {
    for (const area of Object.keys(loadAreaManifest(schema))) {
      diagnostics.push(...validateDocument(area, { root, schema, expectPending: args['expect-pending'] }).diagnostics);
    }
  }
  if (args['self-test']) {
    const validPath = 'fixtures/phase0/valid/non-final-contract.json';
    const invalidPath = 'fixtures/phase0/invalid/status-conflation.json';
    const validRecord = JSON.parse(readBoundedFile(resolveWithinRoot(root, validPath)));
    const invalidRecord = JSON.parse(readBoundedFile(resolveWithinRoot(root, invalidPath)));
    const validResult = validateStructuredRecord(validRecord, schema);
    const invalidResult = validateStructuredRecord(invalidRecord, schema);
    const terminologyPath = 'fixtures/phase0/invalid/terminology-overclaim.md';
    const terminologyResult = validateTerminology(readBoundedFile(resolveWithinRoot(root, terminologyPath)), terminologyPath);
    if (!validResult.ok) diagnostics.push(...validResult.diagnostics);
    if (invalidResult.ok) diagnostics.push(diagnostic(invalidPath, 'Self-test expected the status-conflation fixture to fail.'));
    if (terminologyResult.ok) diagnostics.push(diagnostic(terminologyPath, 'Self-test expected the terminology-overclaim fixture to fail.'));
  }
  if (!args.fixture && !args.area && !args.all && !args['self-test']) {
    throw new ExitError(2, 'Provide --fixture, --area, --all, or --self-test.');
  }
  if (diagnostics.length > 0) {
    printDiagnostics(diagnostics);
    return 1;
  }
  process.stdout.write('Phase 0 contract validation passed.\n');
  return 0;
}

if (require.main === module) runMain(main);

module.exports = {
  validateStructuredRecord,
  validateResourceBenchmarkContract,
  validatePolicyEvaluationContract,
  validateDocument,
  validateTerminology,
  validateStatusSeparation,
  validateExpectPending,
  loadAreaManifest,
  hasNonemptySection,
  main,
};
