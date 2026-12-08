#!/usr/bin/env node
/**
 * scripts/validate-rq4-governance.cjs
 * Validates RQ4 isolated research extension invariants, contract structure,
 * reconciliation with authoritative frozen evidence registry, context locks, and terminology safeguards.
 */

'use strict';

const fs = require('fs');
const path = require('path');

function validateRq4Governance(options = {}) {
  const rootDir = options.rootDir || path.resolve(__dirname, '..');
  const errors = [];

  // 1. Load Authoritative Manuscript Evidence Registry
  const evidencePath = path.join(rootDir, 'research/manuscript-evidence/evidence-registry.json');
  let evidence = null;
  if (!fs.existsSync(evidencePath)) {
    errors.push(`Missing master evidence registry: ${evidencePath}`);
  } else {
    try {
      evidence = JSON.parse(fs.readFileSync(evidencePath, 'utf8'));
    } catch (err) {
      errors.push(`Failed to parse evidence registry: ${err.message}`);
    }
  }

  // 2. Verify Scope Completion Decision & Prior Research Invariants
  const decisionPath = path.join(rootDir, 'research/gates/research-scope-completion-decision.json');
  if (!fs.existsSync(decisionPath)) {
    errors.push(`Missing research scope completion decision: ${decisionPath}`);
  } else {
    try {
      const decision = JSON.parse(fs.readFileSync(decisionPath, 'utf8'));
      if (decision.accepted_research_states?.rq1?.status !== 'CLOSED') {
        errors.push(`RQ1 status must remain 'CLOSED', got '${decision.accepted_research_states?.rq1?.status}'`);
      }
      if (decision.accepted_research_states?.rq2?.status !== 'CLOSED') {
        errors.push(`RQ2 status must remain 'CLOSED', got '${decision.accepted_research_states?.rq2?.status}'`);
      }
      if (decision.declared_deferrals?.rq3_adaptation_and_deception?.status !== 'DEFERRED') {
        errors.push(`RQ3 must remain 'DEFERRED', got '${decision.declared_deferrals?.rq3_adaptation_and_deception?.status}'`);
      }
    } catch (err) {
      errors.push(`Failed to parse research scope completion decision: ${err.message}`);
    }
  }

  // 3. Verify RQ4 Positioning Document Content & Frozen Evidence Consistency
  const posPath = path.join(rootDir, 'research/position/rq4-extension-position.md');
  if (!fs.existsSync(posPath)) {
    errors.push(`Missing RQ4 positioning document: ${posPath}`);
  } else {
    const posContent = fs.readFileSync(posPath, 'utf8');

    if (!posContent.includes('RQ4_ISOLATED_EXTENSION')) {
      errors.push("RQ4 positioning document missing 'RQ4_ISOLATED_EXTENSION' governance declaration");
    }
    if (!posContent.includes('PLATFORM_C: X86_ONLY_AVAILABLE')) {
      errors.push("RQ4 positioning document must declare 'PLATFORM_C: X86_ONLY_AVAILABLE'");
    }

    // Reconcile frozen resource numbers
    if (!posContent.includes('65.3127') || !posContent.includes('703.6431') || !posContent.includes('63.3378')) {
      errors.push("RQ4 positioning document must accurately reference batch-1 throughputs (65.3127, 703.6431, 63.3378)");
    }
    if (!posContent.includes('1222.4') || !posContent.includes('MB')) {
      errors.push("RQ4 positioning document must accurately reference whole-process RSS (1222.4 ± 10.2 MB)");
    }
    if (!posContent.includes('80.09036')) {
      errors.push("RQ4 positioning document must accurately reference P2-P1 mean latency difference (80.09036 ns)");
    }

    // Check prohibited words outside the prohibited-claims table
    const lines = posContent.split('\n');
    let insideProhibitedTable = false;
    lines.forEach((line, idx) => {
      if (line.includes('Permitted vs. Prohibited Claims')) insideProhibitedTable = true;
      if (insideProhibitedTable && line.startsWith('## ')) insideProhibitedTable = false;

      if (!insideProhibitedTable) {
        if (line.toLowerCase().includes('robust scaling') || line.includes('RobustScaler')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'robust scaling' found in positioning note`);
        }
        if (line.toLowerCase().includes('maintaining attack containment')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'maintaining attack containment' found in positioning note`);
        }
        if (line.toLowerCase().includes('preserved attack containment')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'preserved attack containment' found in positioning note`);
        }
        if (line.includes('proved effective')) {
          errors.push(`Line ${idx + 1}: Prohibited term 'proved effective' found in positioning note`);
        }
        if (line.toLowerCase().includes('statistically non-inferior') && line.includes('RQ1')) {
          errors.push(`Line ${idx + 1}: Inaccurate framing 'statistically non-inferior' found for RQ1`);
        }
      }
    });
  }

  // 4. Verify RQ4 Contract Content & Invariants
  const contractPath = path.join(rootDir, 'research/contracts/rq4-systems-evaluation-contract.json');
  if (!fs.existsSync(contractPath)) {
    errors.push(`Missing RQ4 contract: ${contractPath}`);
  } else {
    try {
      const contract = JSON.parse(fs.readFileSync(contractPath, 'utf8'));

      const validStatuses = ['DRAFT_AWAITING_HUMAN_REVIEW', 'FROZEN_FOR_PRIMARY_EXECUTION'];
      if (!validStatuses.includes(contract.artifact_status)) {
        errors.push(`RQ4 contract status must be one of ${JSON.stringify(validStatuses)}, got '${contract.artifact_status}'`);
      }
      if (contract.governance_scope !== 'RQ4_ISOLATED_EXTENSION') {
        errors.push(`RQ4 governance_scope must be 'RQ4_ISOLATED_EXTENSION', got '${contract.governance_scope}'`);
      }
      if (contract.isolation_guarantees?.rq1_immutable !== true) {
        errors.push("RQ4 contract isolation_guarantees.rq1_immutable must be true");
      }
      if (contract.isolation_guarantees?.rq2_immutable !== true) {
        errors.push("RQ4 contract isolation_guarantees.rq2_immutable must be true");
      }
      if (contract.isolation_guarantees?.rq3_status !== 'DEFERRED') {
        errors.push("RQ4 contract isolation_guarantees.rq3_status must be 'DEFERRED'");
      }
      if (contract.platform_specification?.platform_classification !== 'PLATFORM_C_X86_ONLY_AVAILABLE') {
        errors.push("RQ4 contract platform_classification must be 'PLATFORM_C_X86_ONLY_AVAILABLE'");
      }
      if (contract.platform_specification?.physical_jetson_status !== 'DEFERRED_HARDWARE_UNAVAILABLE') {
        errors.push("RQ4 contract physical_jetson_status must be 'DEFERRED_HARDWARE_UNAVAILABLE'");
      }

      // Check preprocessing is train-fitted median + StandardScaler
      const coreStages = contract.system_boundaries?.stages || [];
      const prepStage = coreStages.find((s) => s.toLowerCase().includes('preprocessing') || s.toLowerCase().includes('standardscaler')) || '';
      if (prepStage.toLowerCase().includes('robust scaling') || prepStage.includes('RobustScaler')) {
        errors.push("RQ4 contract preprocessing must not contain 'robust scaling'; must be StandardScaler");
      }
      if (!coreStages.includes('StandardScaler')) {
        errors.push("RQ4 contract stages must explicitly specify 'StandardScaler'");
      }

      // When frozen, verify exact primary load points, immutability, and context locks
      if (contract.artifact_status === 'FROZEN_FOR_PRIMARY_EXECUTION') {
        if (contract.record_version !== 3) {
          errors.push(`Amended frozen RQ4 contract record_version must be 3, got ${contract.record_version}`);
        }

        // Immutability guarantees
        const iso = contract.isolation_guarantees || {};
        if (iso.no_detector_retraining !== true) errors.push("Frozen contract missing isolation_guarantees.no_detector_retraining: true");
        if (iso.no_preprocessor_refit !== true) errors.push("Frozen contract missing isolation_guarantees.no_preprocessor_refit: true");
        if (iso.no_threshold_tuning !== true) errors.push("Frozen contract missing isolation_guarantees.no_threshold_tuning: true");
        if (iso.no_policy_tuning !== true) errors.push("Frozen contract missing isolation_guarantees.no_policy_tuning: true");
        if (iso.no_ae_seed_selection_from_primary_results !== true) errors.push("Frozen contract missing isolation_guarantees.no_ae_seed_selection_from_primary_results: true");
        if (iso.no_primary_load_adaptation !== true) errors.push("Frozen contract missing isolation_guarantees.no_primary_load_adaptation: true");
        if (iso.no_final_test_access !== true) errors.push("Frozen contract missing isolation_guarantees.no_final_test_access: true");
        if (iso.no_attack_final_test_access !== true) errors.push("Frozen contract missing isolation_guarantees.no_attack_final_test_access: true");

        // Context lock
        const ctx = contract.context_contract || {};
        if (ctx.vulnerability_context_v !== 1) errors.push(`Frozen contract context V must be 1, got ${ctx.vulnerability_context_v}`);
        if (ctx.device_importance_d !== 1) errors.push(`Frozen contract context D must be 1, got ${ctx.device_importance_d}`);
        if (ctx.composite_risk_r !== 2) errors.push(`Frozen contract context R must be 2, got ${ctx.composite_risk_r}`);
        if (ctx.composite_risk_r !== (ctx.vulnerability_context_v + ctx.device_importance_d)) {
          errors.push("Frozen contract context R must equal V + D");
        }
        if (ctx.policy_evaluation_mode !== 'ALL_P0_P1_P2') {
          errors.push(`Frozen contract policy_evaluation_mode must be 'ALL_P0_P1_P2', got '${ctx.policy_evaluation_mode}'`);
        }

        const loadPoints = contract.workload_contract?.load_points || [];
        if (loadPoints.length !== 8) {
          errors.push(`Frozen RQ4 contract must specify exactly 8 load points, got ${loadPoints.length}`);
        }
        const expectedRates = [1.0, 20.0, 40.0, 50.0, 60.0, 80.0, 100.0, 200.0];
        const actualRates = loadPoints.map((lp) => lp.target_rate_rec_per_sec);
        if (JSON.stringify(actualRates) !== JSON.stringify(expectedRates)) {
          errors.push(`Frozen RQ4 contract load rates must be ${JSON.stringify(expectedRates)}, got ${JSON.stringify(actualRates)}`);
        }

        // Verify device scope
        if (contract.device_scope?.governed_device_count !== 9 || (contract.device_scope?.devices || []).length !== 9) {
          errors.push("Frozen RQ4 contract must specify exactly 9 governed devices");
        }
        if (contract.device_scope?.ae_seed !== 42) {
          errors.push("Frozen RQ4 contract must specify ae_seed: 42");
        }

        // Verify execution parameters
        if (contract.execution_contract?.measurement_duration_seconds !== 10.0) {
          errors.push("Frozen RQ4 contract measurement_duration_seconds must be 10.0");
        }
        if (contract.execution_contract?.repetitions_per_condition !== 5) {
          errors.push("Frozen RQ4 contract repetitions_per_condition must be 5");
        }
        if (contract.execution_contract?.queue_contract?.queue_capacity !== 1000) {
          errors.push("Frozen RQ4 contract queue capacity must be 1000");
        }
        if (contract.workload_contract?.partition !== 'BENIGN_VALIDATION') {
          errors.push("Frozen RQ4 contract partition must be 'BENIGN_VALIDATION'");
        }
        if (contract.workload_contract?.no_adaptive_load_tuning !== true) {
          errors.push("Frozen RQ4 contract must declare no_adaptive_load_tuning: true");
        }
      }

      // Check required configurations S1-S4
      const configIds = (contract.configurations || []).map((c) => c.config_id);
      ['S1', 'S2', 'S3', 'S4'].forEach((reqId) => {
        if (!configIds.includes(reqId)) {
          errors.push(`RQ4 contract missing required configuration '${reqId}'`);
        }
      });

      // Check workload requirements
      if (!contract.workload_contract?.feature_count || contract.workload_contract.feature_count !== 115) {
        errors.push("RQ4 contract workload must specify feature_count: 115");
      }

      // Check prohibited claims registered
      if (!contract.prohibited_claims || !contract.prohibited_claims.includes('jetson_nano_specific_claim')) {
        errors.push("RQ4 contract must explicitly include 'jetson_nano_specific_claim' in prohibited_claims");
      }
    } catch (err) {
      errors.push(`Failed to parse RQ4 contract JSON: ${err.message}`);
    }
  }

  // 5. Verify RQ4 Readiness Gate
  const gatePath = path.join(rootDir, 'research/gates/rq4-extension-readiness.json');
  if (!fs.existsSync(gatePath)) {
    errors.push(`Missing RQ4 readiness gate: ${gatePath}`);
  } else {
    try {
      const gate = JSON.parse(fs.readFileSync(gatePath, 'utf8'));
      const allowedStatuses = [
        'READY_FOR_HUMAN_REVIEW',
        'PILOT_BENCHMARK_AUTHORIZED',
        'PILOT_CORRECTIVE_RERUN_REQUIRED',
        'PILOT_COMPLETE_AWAITING_CONTRACT_FREEZE_REVIEW',
        'PILOT_VALIDATED_AWAITING_CONTRACT_FREEZE',
        'RQ4_CONTRACT_FROZEN_AWAITING_PRIMARY_EXECUTION',
        'RQ4_CONTRACT_AMENDED_FROZEN_AWAITING_PRIMARY_AUTHORIZATION',
        'RQ4_PRIMARY_PREFLIGHT_PASSED_AWAITING_EXECUTION_AUTHORIZATION',
        'RQ4_PRIMARY_EXECUTION_INPUTS_LOCKED_AWAITING_HUMAN_AUTHORIZATION',
        'RQ4_PRIMARY_EXECUTION_AUTHORIZED',
        'RQ4_PRIMARY_EXECUTION_COMPLETE_AWAITING_AUDIT',
        'RQ4_PRIMARY_ATTEMPT_001_INVALID_AWAITING_CORRECTIVE_ATTEMPT',
        'RQ4_CORRECTIVE_ATTEMPT_READY_AWAITING_HUMAN_AUTHORIZATION',
        'RQ4_CORRECTIVE_ATTEMPT_002_EXECUTION_AUTHORIZED',
        'RQ4_CORRECTIVE_ATTEMPT_002_COMPLETE_AWAITING_AUDIT',
        'RQ4_CORRECTIVE_ATTEMPT_002_INTERRUPTED_AWAITING_AUDIT',
        'RQ4_ATTEMPT_002_AUDITED_INTERRUPTED_ATTEMPT_003_AWAITING_AUTHORIZATION',
        'RQ4_ATTEMPT_003_EXECUTION_AUTHORIZED',
        'RQ4_ATTEMPT_003_STARTUP_ABORTED_ATTEMPT_004_AWAITING_AUTHORIZATION',
        'RQ4_ATTEMPT_004_READY_AWAITING_HUMAN_AUTHORIZATION',
        'RQ4_ATTEMPT_004_EXECUTION_AUTHORIZED',
        'RQ4_ATTEMPT_004_COMPLETE_AWAITING_INDEPENDENT_AUDIT',
        'RQ4_ATTEMPT_004_AUDIT_ACCEPTED_ANALYSIS_COMPLETE_AWAITING_FINDING_REVIEW',
        'RQ4_ATTEMPT_004_AUDIT_ACCEPTED_ANALYSIS_COMPLETE',
        'RQ4_FINDINGS_REPRODUCED_AWAITING_HUMAN_FREEZE',
        'RQ4_FINDINGS_FROZEN',
        'RQ4_CLOSED_WITH_FROZEN_FINDINGS',
      ];
      if (!allowedStatuses.includes(gate.gate_status)) {
        errors.push(`RQ4 gate_status must be one of ${JSON.stringify(allowedStatuses)}, got '${gate.gate_status}'`);
      }
      const authorizedStatuses = [
        'RQ4_PRIMARY_EXECUTION_AUTHORIZED',
        'RQ4_CORRECTIVE_ATTEMPT_002_EXECUTION_AUTHORIZED',
        'RQ4_ATTEMPT_003_EXECUTION_AUTHORIZED',
        'RQ4_ATTEMPT_004_EXECUTION_AUTHORIZED',
      ];
      if (!authorizedStatuses.includes(gate.gate_status)) {
        if (gate.authorization_state?.primary_benchmark_authorized !== false) {
          errors.push("RQ4 primary benchmark must NOT be authorized in readiness gate outside explicit authorized execution state");
        }
      }
      if (gate.gate_status.includes('FROZEN') || gate.gate_status.includes('PREFLIGHT') || gate.gate_status.includes('LOCKED') || gate.gate_status.includes('AUTHORIZED') || gate.gate_status.includes('COMPLETE') || gate.gate_status.includes('INVALID') || gate.gate_status.includes('CORRECTIVE') || gate.gate_status.includes('INTERRUPTED') || gate.gate_status.includes('AUDITED') || gate.gate_status.includes('READY') || gate.gate_status.includes('ABORTED')) {
        if (gate.authorization_state?.draft_contract_frozen !== true) {
          errors.push("RQ4 draft_contract_frozen must be true when contract is frozen, locked, or authorized");
        }
      }

      // Candidate runner SHA verification
      if (gate.candidate_primary_runner_git_sha) {
        const cSha = gate.candidate_primary_runner_git_sha;
        if (gate.gate_status.includes('READY') && cSha.includes('PENDING')) {
          errors.push(`Gate in status ${gate.gate_status} must not have candidate_primary_runner_git_sha 'PENDING'`);
        }
        if (!/^[0-9a-f]{40}$/.test(cSha) && !cSha.includes('PENDING')) {
          errors.push(`candidate_primary_runner_git_sha must be a 40-character lowercase hex string, got '${cSha}'`);
        }
      }

      // Verify preflight report and non-null AE hashes
      const preflightDir = path.join(rootDir, 'research/preflight/rq4-primary/preflight_002');
      const artifactManifestPath = path.join(preflightDir, 'device_artifact_manifest.json');
      if (fs.existsSync(artifactManifestPath)) {
        const artData = JSON.parse(fs.readFileSync(artifactManifestPath, 'utf8'));
        Object.entries(artData).forEach(([dev, art]) => {
          if (!art.governed_ae_model_sha256) {
            errors.push(`Device ${dev} missing non-null governed_ae_model_sha256 in artifact manifest`);
          }
          if (!art.governed_preprocessor_sha256) {
            errors.push(`Device ${dev} missing non-null governed_preprocessor_sha256 in artifact manifest`);
          }
          if (!art.governed_if_model_sha256) {
            errors.push(`Device ${dev} missing non-null governed_if_model_sha256 in artifact manifest`);
          }
        });
      }
    } catch (err) {
      errors.push(`Failed to parse RQ4 gate JSON: ${err.message}`);
    }
  }

  // 6. Verify Manuscript Evidence Registry consistency with RQ4 lifecycle
  if (evidence) {
    let isClosed = false;
    if (fs.existsSync(gatePath)) {
      try {
        const gate = JSON.parse(fs.readFileSync(gatePath, 'utf8'));
        isClosed = gate.gate_status === 'RQ4_CLOSED_WITH_FROZEN_FINDINGS' || gate.gate_status === 'RQ4_FINDINGS_FROZEN';
      } catch (e) {
        // ignore JSON parse error here as it is handled above
      }
    }
    if (!isClosed && evidence.frozen_evidence_summary?.rq4 !== undefined) {
      errors.push("Manuscript evidence registry must not contain 'rq4' before primary benchmark execution");
    }
  }

  return {
    valid: errors.length === 0,
    errors,
  };
}

if (require.main === module) {
  const result = validateRq4Governance();
  if (!result.valid) {
    console.error('RQ4 Governance Validation FAILED:');
    result.errors.forEach((e) => console.error(` - ${e}`));
    process.exit(1);
  } else {
    console.log('RQ4 Governance Validation PASSED: Isolated extension, immutability, reconciled frozen evidence, context lock, execution engine, and locked execution inputs verified.');
  }
}

module.exports = { validateRq4Governance };
