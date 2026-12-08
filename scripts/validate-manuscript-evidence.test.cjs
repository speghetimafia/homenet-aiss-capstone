const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { validateManuscriptEvidence } = require('./validate-manuscript-evidence.cjs');

test('validates clean manuscript evidence registry successfully', () => {
  const result = validateManuscriptEvidence();
  assert.equal(result, true, 'Manuscript evidence validation must pass on clean reconciled artifacts');
});

test('detects correct policy latency values and differences', () => {
  const repoRoot = path.resolve(__dirname, '..');
  const master = JSON.parse(fs.readFileSync(path.join(repoRoot, 'research', 'manuscript-evidence', 'evidence-registry.json'), 'utf8'));
  const rq2 = master.frozen_evidence_summary.rq2;

  assert.equal(rq2.p1_mean_latency_ns, 641.51076, 'P1 mean latency must be 641.51076 ns');
  assert.equal(rq2.p2_mean_latency_ns, 721.60112, 'P2 mean latency must be 721.60112 ns');
  assert.ok(Math.abs(rq2.p2_minus_p1_mean_latency_diff_ns - 80.09036) < 1e-4, 'P2 - P1 mean diff must be 80.09036 ns');

  assert.equal(rq2.p1_median_latency_ns, 612, 'P1 median latency must be 612 ns');
  assert.equal(rq2.p2_median_latency_ns, 731, 'P2 median latency must be 731 ns');
  assert.equal(rq2.p2_minus_p1_median_latency_diff_ns, 119, 'P2 - P1 median diff must be 119 ns');
});

test('verifies per-device source-order contiguous split terminology', () => {
  const repoRoot = path.resolve(__dirname, '..');
  const packs = fs.readFileSync(path.join(repoRoot, 'research', 'manuscript-evidence', 'section-evidence-packs.md'), 'utf8');
  assert.ok(packs.includes('source-order contiguous'), 'Evidence pack must include source-order contiguous terminology');
  assert.ok(!packs.includes('temporal split'), 'Evidence pack must not contain unsupported "temporal split" phrasing');
});

test('verifies all required frozen RQ2 summary fields exist with exact values', () => {
  const repoRoot = path.resolve(__dirname, '..');
  const master = JSON.parse(fs.readFileSync(path.join(repoRoot, 'research', 'manuscript-evidence', 'evidence-registry.json'), 'utf8'));
  const rq2 = master.frozen_evidence_summary.rq2;

  const requiredFields = [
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

  requiredFields.forEach(f => {
    assert.ok(rq2[f] !== undefined && rq2[f] !== null, `rq2 must include field '${f}'`);
  });

  assert.equal(rq2.attack_delta_acs_mean, 0.0, 'attack_delta_acs_mean must be 0.0');
  assert.equal(rq2.attack_delta_acs_sample_sd, 0.0, 'attack_delta_acs_sample_sd must be 0.0');
  assert.equal(rq2.delta_acr_mean, 0.0, 'delta_acr_mean must be 0.0');
  assert.equal(rq2.delta_acr_sample_sd, 0.0, 'delta_acr_sample_sd must be 0.0');
});

test('verifies frozen RQ4 summary values and accounting', () => {
  const repoRoot = path.resolve(__dirname, '..');
  const master = JSON.parse(fs.readFileSync(path.join(repoRoot, 'research', 'manuscript-evidence', 'evidence-registry.json'), 'utf8'));
  const rq4 = master.frozen_evidence_summary.rq4;

  assert.equal(rq4.gate_status, 'RQ4_CLOSED_WITH_FROZEN_FINDINGS');
  assert.equal(rq4.h5_status, 'H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD');
  assert.equal(rq4.accounting.submitted, 247995);
  assert.equal(rq4.accounting.accepted_processed, 228774);
  assert.equal(rq4.accounting.dropped, 19221);
  assert.equal(rq4.accounting.residual, 0);
});

test('verifies Claude prompt packs exist with mandatory zero-invention guard', () => {
  const repoRoot = path.resolve(__dirname, '..');
  const promptsDir = path.join(repoRoot, 'research', 'manuscript-evidence', 'claude-prompts');
  const expected = [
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

  expected.forEach(p => {
    const text = fs.readFileSync(path.join(promptsDir, p), 'utf8');
    assert.ok(text.includes('You are an academic writing and LaTeX drafting engine only'), `${p} must include zero-invention system instruction`);
    assert.ok(text.includes('[EVIDENCE REQUIRED]'), `${p} must include [EVIDENCE REQUIRED] instruction`);
  });
});
