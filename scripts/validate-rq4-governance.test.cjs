/**
 * scripts/validate-rq4-governance.test.cjs
 * Unit tests for RQ4 governance validation script including context lock and immutability checks.
 */

'use strict';

const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');
const { validateRq4Governance } = require('./validate-rq4-governance.cjs');

test('validateRq4Governance passes on canonical repository state', (t) => {
  const result = validateRq4Governance();
  assert.strictEqual(result.valid, true, `Validation errors: ${result.errors.join('; ')}`);
  assert.strictEqual(result.errors.length, 0);
});

test('validateRq4Governance fails if contract context V/D/R or policy mode is invalid', (t) => {
  const contractPath = path.resolve(__dirname, '../research/contracts/rq4-systems-evaluation-contract.json');
  const original = fs.readFileSync(contractPath, 'utf8');

  try {
    const data = JSON.parse(original);
    data.context_contract.vulnerability_context_v = 0;
    fs.writeFileSync(contractPath, JSON.stringify(data, null, 2));

    const res = validateRq4Governance();
    assert.strictEqual(res.valid, false);
    assert.ok(res.errors.some((e) => e.includes('context V must be 1')));
  } finally {
    fs.writeFileSync(contractPath, original);
  }
});

test('validateRq4Governance fails if immutability guarantee is violated', (t) => {
  const contractPath = path.resolve(__dirname, '../research/contracts/rq4-systems-evaluation-contract.json');
  const original = fs.readFileSync(contractPath, 'utf8');

  try {
    const data = JSON.parse(original);
    data.isolation_guarantees.no_threshold_tuning = false;
    fs.writeFileSync(contractPath, JSON.stringify(data, null, 2));

    const res = validateRq4Governance();
    assert.strictEqual(res.valid, false);
    assert.ok(res.errors.some((e) => e.includes('no_threshold_tuning')));
  } finally {
    fs.writeFileSync(contractPath, original);
  }
});
