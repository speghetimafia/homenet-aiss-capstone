'use strict';

const assert = require('node:assert/strict');
const cp = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  validateDocument,
  validateExpectPending,
  validateStructuredRecord,
  validateResourceBenchmarkContract,
  validatePolicyEvaluationContract,
  validateStatusSeparation,
  validateTerminology,
} = require('./validate-phase0-contract.cjs');


const ROOT = path.resolve(__dirname, '..');
const schema = JSON.parse(fs.readFileSync(
  path.join(ROOT, 'schemas/phase0/research-contract.schema.json'),
  'utf8',
));
const validFixture = JSON.parse(fs.readFileSync(
  path.join(ROOT, 'fixtures/phase0/valid/non-final-contract.json'),
  'utf8',
));
const invalidFixture = JSON.parse(fs.readFileSync(
  path.join(ROOT, 'fixtures/phase0/invalid/status-conflation.json'),
  'utf8',
));
const terminologyFixturePath = path.join(ROOT, 'fixtures/phase0/invalid/terminology-overclaim.md');
const terminologyFixture = fs.readFileSync(terminologyFixturePath, 'utf8');

test('accepts a NON-FINAL contract collection with stable identities and unresolved values', () => {
  const result = validateStructuredRecord(validFixture, schema);

  assert.equal(result.ok, true, result.diagnostics.map((item) => item.message).join('\n'));
  assert.equal(validFixture.artifact_status, 'NON-FINAL');
});

test('reports path-specific diagnostics for required identity fields', () => {
  const record = structuredClone(validFixture);
  delete record.records[6].record_id;
  delete record.records[6].record_kind;
  delete record.records[6].gate_ref;

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$.records[6].record_id', '$.records[6].record_kind', '$.records[6].gate_ref'],
  );
});

test('rejects duplicate identifiers and dangling cross-record references deterministically', () => {
  const record = structuredClone(validFixture);
  record.records[6].record_id = record.records[4].record_id;
  record.records[2].references.push('record-does-not-exist');

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$.records[6].record_id', '$.records[2].references[1]'],
  );
});

test('rejects engineering status conflation with research approval or hypothesis support', () => {
  const result = validateStatusSeparation(invalidFixture);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$.research_gate_status', '$.hypothesis_outcome'],
  );
});

test('rejects frozen NON-FINAL methodology selections', () => {
  const record = structuredClone(validFixture);
  record.records[4].claim_status = 'frozen';
  record.records[4].methodology.final_threshold = 0.91;

  const result = validateStructuredRecord(record, schema);

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['$.records[4].claim_status', '$.records[4].methodology.final_threshold'],
  );
});

test('rejects every locked terminology overclaim with a line-level diagnostic', () => {
  const result = validateTerminology(terminologyFixture, 'fixtures/phase0/invalid/terminology-overclaim.md');

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    [3, 4, 5, 6, 7, 8, 9, 10].map((line) => `fixtures/phase0/invalid/terminology-overclaim.md:${line}`),
  );
  assert.match(result.diagnostics[3].message, /trusted-benign normality training/i);
  assert.match(result.diagnostics[4].message, /Engineering Ship/i);
});

test('allows caveats that prohibit a locked terminology overclaim', () => {
  const content = [
    'Detector/model agreement must not be called calibrated confidence unless experimentally validated.',
    'Firewall DROP must not be described as VLAN isolation or VLAN quarantine.',
    'An OUI/manufacturer heuristic is not exact device-specific CVE/CVSS attribution.',
    'Malicious deception observations must not enter trusted-benign normality training unless an explicitly approved exception experiment justifies it.',
    'GSD Ship does not establish research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation.',
  ].join('\n');

  assert.equal(validateTerminology(content).ok, true);
});

test('validates only the requested area and reports document metadata/status gaps', () => {
  const result = validateDocument('foundation', { root: ROOT, schema });

  assert.equal(result.ok, true, result.diagnostics.map((item) => item.message).join('\n'));
});

test('rejects empty evidence and gate-reference sections alongside conflated document statuses', (t) => {
  const root = fs.mkdtempSync(path.join(process.cwd(), 'phase0-document-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  fs.writeFileSync(
    path.join(root, 'contract.md'),
    [
      '# Evidence Links',
      '# Gate References',
      '# Status Separation',
      'engineering_acceptance_status: passed',
      'research_gate_status: approved',
      'hypothesis_outcome: supported',
      'decision_evidence.research_gate: []',
      'decision_evidence.hypothesis: []',
    ].join('\n'),
  );
  const documentSchema = {
    areas: {
      sample: {
        files: [{
          path: 'contract.md',
          sections: ['Evidence Links', 'Gate References'],
          required_nonempty_sections: ['Evidence Links', 'Gate References'],
        }],
      },
    },
  };

  const result = validateDocument('sample', { root, schema: documentSchema });

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    [
      'contract.md',
      'contract.md',
      'contract.md:$.research_gate_status',
      'contract.md:$.hypothesis_outcome',
    ],
  );
  assert.match(result.diagnostics[0].message, /Evidence Links/);
  assert.match(result.diagnostics[1].message, /Gate References/);
});

test('runs every populated area with --all without checking unrelated repository paths', (t) => {
  const root = fs.mkdtempSync(path.join(process.cwd(), 'phase0-all-areas-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const areas = {};
  for (const area of ['literature', 'experiment', 'evaluation', 'safety', 'gates']) {
    const relativePath = `research/${area}/record.md`;
    const absolutePath = path.join(root, relativePath);
    fs.mkdirSync(path.dirname(absolutePath), { recursive: true });
    fs.writeFileSync(absolutePath, '# Evidence Links\n- evidence-record\n# Gate References\n- gate-record\n');
    areas[area] = {
      files: [{
        path: relativePath,
        sections: ['Evidence Links', 'Gate References'],
        required_nonempty_sections: ['Evidence Links', 'Gate References'],
      }],
    };
  }
  const schemaPath = path.join(root, 'schemas/phase0/research-contract.schema.json');
  fs.mkdirSync(path.dirname(schemaPath), { recursive: true });
  fs.writeFileSync(schemaPath, JSON.stringify({ areas }));

  const outcome = cp.spawnSync(
    process.execPath,
    ['scripts/validate-phase0-contract.cjs', '--root', root, '--all'],
    { cwd: ROOT, encoding: 'utf8' },
  );

  assert.equal(outcome.status, 0, outcome.stderr);
  assert.match(outcome.stdout, /validation passed/i);
});

test('routes a Markdown terminology fixture through the CLI', () => {
  const outcome = cp.spawnSync(
    process.execPath,
    ['scripts/validate-phase0-contract.cjs', '--fixture', 'fixtures/phase0/invalid/terminology-overclaim.md'],
    { cwd: ROOT, encoding: 'utf8' },
  );

  assert.equal(outcome.status, 1);
  assert.match(outcome.stderr, /Unsupported uncertainty claim/);
  assert.match(outcome.stderr, /Engineering Ship/);
});

test('accepts --expect-pending for a valid pending gates area', (t) => {
  const root = fs.mkdtempSync(path.join(process.cwd(), 'phase0-pending-gates-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  writePendingGateFixture(root);

  const outcome = cp.spawnSync(
    process.execPath,
    ['scripts/validate-phase0-contract.cjs', '--root', root, '--area', 'gates', '--expect-pending'],
    { cwd: ROOT, encoding: 'utf8' },
  );

  assert.equal(outcome.status, 0, outcome.stderr);
  assert.match(outcome.stdout, /validation passed/i);
});

test('rejects premature research gate approval under --expect-pending', () => {
  const record = pendingGateRecord();
  record.records[0].research_gate_status = 'approved';
  record.records[0].decision_evidence.research_gate = ['human-approval-placeholder'];

  const result = validateExpectPending(record, 'gate-register.json');

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['gate-register.json:$.records[0].research_gate_status'],
  );
});

test('rejects premature hypothesis outcome under --expect-pending', () => {
  const record = pendingGateRecord();
  record.records[0].hypothesis_outcome = 'supported';
  record.records[0].decision_evidence.hypothesis = ['hypothesis-evidence-placeholder'];

  const result = validateExpectPending(record, 'gate-register.json');

  assert.equal(result.ok, false);
  assert.deepEqual(
    result.diagnostics.map((item) => item.path),
    ['gate-register.json:$.records[0].hypothesis_outcome'],
  );
});

test('allows engineering acceptance to remain independent under --expect-pending', () => {
  const record = pendingGateRecord();
  record.records[0].engineering_acceptance_status = 'passed';

  const result = validateExpectPending(record, 'gate-register.json');

  assert.equal(result.ok, true, result.diagnostics.map((item) => item.message).join('\n'));
});

test('gates area uses gate-register.json and does not require source-coverage-audit during Task 1', (t) => {
  const root = fs.mkdtempSync(path.join(process.cwd(), 'phase0-gates-manifest-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  writePendingGateFixture(root);

  const result = validateDocument('gates', {
    root,
    schema: JSON.parse(fs.readFileSync(path.join(root, 'schemas/phase0/research-contract.schema.json'), 'utf8')),
    expectPending: true,
  });

  assert.equal(result.ok, true, result.diagnostics.map((item) => item.message).join('\n'));
  assert.equal(fs.existsSync(path.join(root, 'research/gates/gate-register.md')), false);
  assert.equal(fs.existsSync(path.join(root, 'research/gates/source-coverage-audit.md')), false);
});

test('unknown CLI flags still fail', () => {
  const outcome = cp.spawnSync(
    process.execPath,
    ['scripts/validate-phase0-contract.cjs', '--definitely-unknown'],
    { cwd: ROOT, encoding: 'utf8' },
  );

  assert.equal(outcome.status, 2);
  assert.match(outcome.stderr, /Unknown argument: --definitely-unknown/);
});

test('validates resource benchmark contract fields and approved protocol status', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  assert.equal(contract.record_id, 'rq1-resource-benchmark-contract-00');
  assert.equal(contract.contract_status, 'proposed');
  assert.equal(contract.protocol_status, 'frozen');
  assert.equal(contract.engineering_acceptance_status, 'passed');
  assert.equal(contract.research_gate_status, 'pending');
  assert.equal(contract.hypothesis_outcome, 'not_evaluated');

  const amendment = contract.amendment;
  assert.equal(amendment.amendment_id, 'AMENDMENT-RQ1-RES-PLATFORM-20260816-001');
  assert.equal(amendment.rq1_wording, 'How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?');
  assert.equal(amendment.rq1_wording_changed, false);
  assert.equal(amendment.primary_measurement_platform, 'DEVELOPMENT_HOST_X86_64');
  assert.equal(amendment.formal_resource_mode, 'FORMAL_DEVELOPMENT_HOST_RESOURCE');
  assert.equal(amendment.primary_execution_backend, 'CPU_ONLY_SINGLE_THREAD');
  assert.equal(amendment.if_execution_device, 'CPU');
  assert.equal(amendment.ae_execution_device, 'CPU');
  assert.equal(amendment.cuda_accelerated_x86_resource, 'NOT_PRIMARY');
  assert.equal(amendment.development_host_fingerprint_status, 'OBSERVED_AND_FROZEN');
  assert.equal(amendment.authorized_development_host_fingerprint_sha256, '21abe649a5da84f3a38da649ed53129076038e8c8c314af5ca4bad6a4cad237f');
  assert.equal(amendment.deployment_target, 'NVIDIA Jetson Nano Developer Kit 4GB');
  assert.equal(amendment.portability_evidence_mode, 'ARM64_LINUX_USERSPACE_PORTABILITY');
  assert.equal(amendment.physical_jetson_resource_benchmark, 'DEFERRED_HARDWARE_UNAVAILABLE');
  assert.equal(amendment.physical_jetson_deployment_validation, 'DEFERRED_UNTIL_FINAL_DEMONSTRATION_HARDWARE_AVAILABLE');
  assert.equal(amendment.no_jetson_specific_performance_claims, true);
  assert.equal(amendment.x86_to_jetson_resource_transferability, 'UNKNOWN');
  assert.equal(amendment.final_test_access_prohibited, true);
  assert.equal(amendment.final_test_rows_accessed, 0);

  const spec = contract.records[0];
  assert.equal(spec.record_id, 'CONTRACT-RQ1-RESOURCE-BENCHMARK-001');
  assert.equal(spec.contract_status, 'proposed');
  assert.equal(spec.protocol_status, 'frozen');
  assert.equal(spec.rq1_wording, 'How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?');
  assert.equal(spec.rq1_wording_changed, false);
  assert.equal(spec.primary_measurement_platform, 'DEVELOPMENT_HOST_X86_64');
  assert.equal(spec.formal_resource_mode, 'FORMAL_DEVELOPMENT_HOST_RESOURCE');
  assert.equal(spec.primary_execution_backend, 'CPU_ONLY_SINGLE_THREAD');
  assert.equal(spec.if_execution_device, 'CPU');
  assert.equal(spec.ae_execution_device, 'CPU');
  assert.equal(spec.cuda_accelerated_x86_resource, 'NOT_PRIMARY');
  assert.equal(spec.development_host_fingerprint_status, 'OBSERVED_AND_FROZEN');
  assert.equal(spec.authorized_development_host_fingerprint_sha256, '21abe649a5da84f3a38da649ed53129076038e8c8c314af5ca4bad6a4cad237f');
  assert.equal(spec.workload_id, 'WORKLOAD-RQ1-BENIGN-VAL-111183-V1');



  assert.equal(spec.authorized_workload_manifest_sha256, '278d58d1eed7cbe94dd5d8ecf17210c15befe77ab8c946ac2438dfc1850e8742');
  assert.equal(spec.source_partition, 'BENIGN_VALIDATION');
  assert.equal(spec.total_validation_rows, 111183);
  assert.equal(spec.total_devices, 9);
  assert.equal(spec.feature_count, 115);
  assert.equal(spec.canonical_dtype, '<f4');
  assert.equal(spec.dataset_id, 'DS-NBAIOT-UCI-2018');
  assert.equal(spec.governed_source_zip_sha256, '64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b');
  assert.equal(spec.schema_header_sha256, '5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983');
  assert.equal(spec.split_contract_sha256, '8a2015b044dc1b948ec3df3c128d5f76248539b0556dbc6de8cdab8c730015e7');
  assert.equal(spec.freeze_manifest_sha256, '747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b');
  assert.equal(spec.final_test_access_prohibited, true);
  assert.equal(spec.final_test_rows_accessed, 0);

  const bundle = spec.portable_workload_bundle;
  assert.equal(bundle.bundle_id, 'BUNDLE-RQ1-RESOURCE-WORKLOAD-V1');
  assert.equal(bundle.sha256, '581fb38398f916c0969209f3b9f4ee96cce147b097775c398e5ea58933dae230');
  assert.equal(bundle.size_bytes, 49653321);
  assert.equal(bundle.file_count, 20);
  assert.equal(bundle.inventory_sha256, 'fa8252e2c5b2ed17976386e6849170bdaf060d6ab92f571e5ac512de33cdd1d6');
  assert.equal(bundle.workload_manifest_sha256, '278d58d1eed7cbe94dd5d8ecf17210c15befe77ab8c946ac2438dfc1850e8742');
  assert.equal(bundle.storage_policy, 'EXTERNAL_GITIGNORED');

  // Verify dedicated validator accepts the contract
  const valResult = validateResourceBenchmarkContract(contract);
  assert.equal(valResult.ok, true, valResult.diagnostics.map((d) => d.message).join('\n'));
});

test('detects altered exact RQ1 wording as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  contract.amendment.rq1_wording = 'Paraphrased RQ1 question';
  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail on altered exact RQ1 text');
  assert.ok(valResult.diagnostics.some((d) => d.path.includes('rq1_wording')));
});

test('detects changed primary measurement platform as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  contract.amendment.primary_measurement_platform = 'ARM64_EMULATION_HOST';
  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail on unexpected primary platform');
  assert.ok(valResult.diagnostics.some((d) => d.path.includes('primary_measurement_platform')));
});

test('detects allowing Jetson performance claims as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  contract.amendment.no_jetson_specific_performance_claims = false;
  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail when Jetson performance claims are falsely allowed');
  assert.ok(valResult.diagnostics.some((d) => d.path.includes('no_jetson_specific_performance_claims')));
});

test('detects final-test access prohibition violation as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  contract.records[0].final_test_access_prohibited = false;
  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail when final test access is permitted');
  assert.ok(valResult.diagnostics.some((d) => d.path.includes('final_test_access_prohibited')));
});

test('detects resource benchmark contract workload SHA corruption as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  // Corrupt authorized workload manifest SHA
  contract.records[0].authorized_workload_manifest_sha256 = 'CORRUPTED_WORKLOAD_MANIFEST_SHA';

  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail on corrupted workload manifest SHA');
  assert.equal(valResult.diagnostics.length > 0, true);
  const paths = valResult.diagnostics.map((d) => d.path);
  assert.ok(paths.some((p) => p.includes('authorized_workload_manifest_sha256')));
});

test('detects resource benchmark contract bundle SHA corruption as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  // Corrupt bundle SHA
  contract.records[0].portable_workload_bundle.sha256 = 'CORRUPTED_BUNDLE_SHA';

  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail on corrupted bundle SHA');
  assert.equal(valResult.diagnostics.length > 0, true);
  const paths = valResult.diagnostics.map((d) => d.path);
  assert.ok(paths.some((p) => p.includes('portable_workload_bundle.sha256')));
});

test('detects resource benchmark contract total validation rows corruption as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  // Corrupt validation row count
  contract.records[0].total_validation_rows = 99999;

  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail on corrupted total validation rows');
  assert.equal(valResult.diagnostics.length > 0, true);
  const paths = valResult.diagnostics.map((d) => d.path);
  assert.ok(paths.some((p) => p.includes('total_validation_rows')));
});

test('detects corrupted authorized development host fingerprint SHA as a negative validator test', () => {
  const contract = JSON.parse(fs.readFileSync(
    path.join(ROOT, 'research/contracts/rq1-resource-benchmark-contract.json'),
    'utf8',
  ));

  // Corrupt authorized development host fingerprint SHA
  contract.records[0].authorized_development_host_fingerprint_sha256 = 'CORRUPTED_FINGERPRINT_SHA';

  const valResult = validateResourceBenchmarkContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false, 'Validator must fail on corrupted authorized fingerprint SHA');
  assert.equal(valResult.diagnostics.length > 0, true);
  const paths = valResult.diagnostics.map((d) => d.path);
  assert.ok(paths.some((p) => p.includes('authorized_development_host_fingerprint_sha256')));
});




function pendingGateRecord() {
  return {
    record_id: 'phase0-gate-register-00',
    record_kind: 'gate_register',
    schema_version: '1.0.0',
    record_version: 1,
    artifact_status: 'NON-FINAL',
    claim_status: 'provisional',
    contract_status: 'proposed',
    engineering_acceptance_status: 'pending',
    research_gate_status: 'pending',
    hypothesis_outcome: 'not_evaluated',
    gate_status: 'pending',
    decision_evidence: {
      engineering_acceptance: [],
      research_gate: [],
      hypothesis: [],
    },
    gate_ref: 'phase0-gate-register-00',
    records: [
      {
        record_id: 'LIT-GATE-00',
        record_kind: 'literature_gate_register_entry',
        schema_version: '1.0.0',
        record_version: 1,
        artifact_status: 'NON-FINAL',
        claim_status: 'provisional',
        contract_status: 'proposed',
        engineering_acceptance_status: 'pending',
        research_gate_status: 'pending',
        hypothesis_outcome: 'not_evaluated',
        gate_status: 'pending',
        decision_evidence: {
          engineering_acceptance: [],
          research_gate: [],
          hypothesis: [],
        },
        gate_ref: 'phase0-gate-register-00',
      },
    ],
  };
}

function writePendingGateFixture(root) {
  const schemaPath = path.join(root, 'schemas/phase0/research-contract.schema.json');
  fs.mkdirSync(path.dirname(schemaPath), { recursive: true });
  fs.writeFileSync(schemaPath, JSON.stringify({
    areas: {
      gates: {
        files: [
          {
            path: 'research/gates/gate-register.json',
            fields: ['record_id', 'record_kind', 'schema_version', 'record_version', 'artifact_status', 'decision_evidence', 'gate_ref', 'contract_status', 'research_gate_status', 'gate_status'],
          },
          {
            path: 'research/gates/phase0-approval.md',
            sections: ['Evidence Links', 'Gate References', 'Status Separation', 'Hash Freeze Semantics', 'D-16 Change Control'],
            required_nonempty_sections: ['Evidence Links', 'Gate References', 'Status Separation', 'Hash Freeze Semantics', 'D-16 Change Control'],
          },
        ],
      },
    },
  }));
  const gateDir = path.join(root, 'research/gates');
  fs.mkdirSync(gateDir, { recursive: true });
  fs.writeFileSync(
    path.join(gateDir, 'gate-register.json'),
    `${JSON.stringify(pendingGateRecord(), null, 2)}\n`,
  );
  fs.writeFileSync(
    path.join(gateDir, 'phase0-approval.md'),
    [
      '# Phase 0 Approval Packet',
      '',
      '## Evidence Links',
      '- LIT-GATE-00 evidence snapshot.',
      '',
      '## Gate References',
      '- LIT-GATE-00 remains pending.',
      '',
      '## Status Separation',
      'engineering_acceptance_status: passed',
      'research_gate_status: pending',
      'hypothesis_outcome: not_evaluated',
      '',
      '## Hash Freeze Semantics',
      '- Approval applies to exact SHA-256 artifact versions.',
      '',
      '## D-16 Change Control',
      '- Post-approval scientific-contract changes require version, rationale, impact assessment, and re-review.',
      '',
    ].join('\n'),
  );
}

test('validates RQ2 policy evaluation contract fields and frozen status', () => {
  const contractPath = path.join(ROOT, 'research/contracts/rq2-policy-evaluation-contract.json');
  const contract = JSON.parse(fs.readFileSync(contractPath, 'utf8'));
  const valResult = validatePolicyEvaluationContract(contract);
  assert.equal(valResult.ok, true, valResult.diagnostics.map((d) => `${d.path}: ${d.message}`).join('\n'));
});

test('detects altered exact RQ2 wording in policy contract as a negative validator test', () => {
  const contractPath = path.join(ROOT, 'research/contracts/rq2-policy-evaluation-contract.json');
  const contract = JSON.parse(fs.readFileSync(contractPath, 'utf8'));
  contract.rq2_specification.rq2_question_exact = 'Altered RQ2 wording';
  const valResult = validatePolicyEvaluationContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false);
  assert.equal(valResult.diagnostics.some((d) => d.message.includes('Exact RQ2 wording mismatch')), true);
});

test('detects altered H2 wording in policy contract as a negative validator test', () => {
  const contractPath = path.join(ROOT, 'research/contracts/rq2-policy-evaluation-contract.json');
  const contract = JSON.parse(fs.readFileSync(contractPath, 'utf8'));
  contract.rq2_specification.hypothesis_h2_exact = 'Altered H2 wording';
  const valResult = validatePolicyEvaluationContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false);
  assert.equal(valResult.diagnostics.some((d) => d.message.includes('Exact H2 wording mismatch')), true);
});

test('detects missing AE seeds in policy contract as a negative validator test', () => {
  const contractPath = path.join(ROOT, 'research/contracts/rq2-policy-evaluation-contract.json');
  const contract = JSON.parse(fs.readFileSync(contractPath, 'utf8'));
  contract.detector_signals.ae_seed_policy.retained_seeds = [42];
  const valResult = validatePolicyEvaluationContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false);
  assert.equal(valResult.diagnostics.some((d) => d.message.includes('Must retain all 5 AE seeds')), true);
});

test('detects altered controlled context weights as a negative validator test', () => {
  const contractPath = path.join(ROOT, 'research/contracts/rq2-policy-evaluation-contract.json');
  const contract = JSON.parse(fs.readFileSync(contractPath, 'utf8'));
  contract.scenario_and_context_protocol.context_regimes.CTX_LOW.within_unit_weight = 0.8;
  const valResult = validatePolicyEvaluationContract(contract, 'test-contract.json');
  assert.equal(valResult.ok, false);
  assert.equal(valResult.diagnostics.some((d) => d.message.includes('equal 0.5 weights')), true);
});
