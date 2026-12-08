#!/usr/bin/env python3
"""
scripts/audits/generate_capstone_completion_lock.py
Generates the Corrected Capstone Requirements Traceability & Completion Lock audit.

Key Governance Rules:
  - requirements_matrix contains ONLY actual source requirements from Proposal and PRD.
  - Audit findings (survey not required, Jetson physical hardware consequence) and conflict reconciliations are stored separately.
  - All metrics, statuses, and counts are strictly recomputed dynamically.
  - Scientific overclaims are removed (SM-01 explicitly acknowledges NOT_MET_AS_WRITTEN at primary q=.01; RQ2 risk fusion distinguishes Proposal formula from governed context).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent.parent

# Granular, unbundled source requirements
REQUIREMENTS_MATRIX: List[Dict[str, Any]] = [
    # -------------------------------------------------------------------------
    # PROPOSAL OBJECTIVE 1 SPLIT
    # -------------------------------------------------------------------------
    {
        "req_id": "PROP-OBJ-1A",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Design and implement a per-device behaviour modelling module that constructs baseline traffic profiles for at least five heterogeneous IoT device classes.",
        "original_req_type": "BEHAVIOUR_MODELLING",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/data/preprocessing.py",
            "src/homenet_aiss/data/split_manager.py",
            "research/workloads/rq1-resource/bundle-inventory.json"
        ],
        "current_validation_files": [
            "tests/test_preprocessing.py",
            "tests/test_split_manager.py",
            "research/results/rq1-integrated-finding.md"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "9 device classes fully profiled and verified (exceeding >=5 requirement).",
        "demo_impact": "Baseline profiles available for all testbed device classes.",
        "next_engineering_phase": "B5 / B6",
        "acceptance_criteria": "Device profiles loadable and validated across source-order splits.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PROP-OBJ-1B",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Employ unsupervised learning with parallel Isolation Forest and shallow Autoencoder neural network architectures.",
        "original_req_type": "MODEL_ARCHITECTURE",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/models/isolation_forest.py",
            "src/homenet_aiss/models/autoencoder.py",
            "src/homenet_aiss/models/base.py"
        ],
        "current_validation_files": [
            "tests/test_isolation_forest.py",
            "tests/test_autoencoder.py",
            "research/results/rq1-resource-characterization.md"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Both architectures trained, calibrated, and evaluated across all 9 devices.",
        "demo_impact": "Models loadable into inference runtime.",
        "next_engineering_phase": "B6 (Live feature/detection adapter)",
        "acceptance_criteria": "Both IF and AE produce normalized anomaly scores in [0, 1].",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PROP-OBJ-1C",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Demonstrate that the module detects injected anomalies with a detection rate of at least 85% and a false-positive rate below 10% on a controlled testbed.",
        "original_req_type": "DETECTION_PERFORMANCE_TARGET",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/evaluation/thresholding.py",
            "src/homenet_aiss/evaluation/metrics.py"
        ],
        "current_validation_files": [
            "research/results/rq1-integrated-finding.md",
            "research/results/rq1-detection-resource-pareto.csv",
            "research/gates/rq1-gate-closure.json"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "NOT_MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Frozen RQ1 evidence at primary q=.01 shows AE TPR ≈ 72.07%, IF TPR ≈ 20.28% (with FPR < 1.0%). Original >=85% target was not met as written under conservative primary threshold; H1 is NOT_SUPPORTED. Documented honestly in paper.",
        "demo_impact": "Testbed anomaly stimulus must be calibrated to ensure reliable trigger during live demo.",
        "next_engineering_phase": "B6 / B10",
        "acceptance_criteria": "Detection outcomes reported with exact frozen RQ1 figures; testbed demo calibrated with verified trigger.",
        "primary_classification": "RESEARCH_REQUIRED"
    },
    {
        "req_id": "PROP-OBJ-1D",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Demonstrate anomaly detection on a physical/controlled live testbed network.",
        "original_req_type": "LIVE_TESTBED_VALIDATION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "NOT_IMPLEMENTED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "NOT_APPLICABLE",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None (offline evaluation completed on raw/preprocessed captures).",
        "demo_impact": "Essential for final capstone demonstration.",
        "next_engineering_phase": "B5 / B6 / B10",
        "acceptance_criteria": "Controlled live anomaly injection triggers real-time detection on 2-4 testbed devices.",
        "primary_classification": "DEMO_REQUIRED"
    },

    # -------------------------------------------------------------------------
    # PROPOSAL OBJECTIVE 2 SPLIT
    # -------------------------------------------------------------------------
    {
        "req_id": "PROP-OBJ-2A",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Develop a multi-factor risk-fusion engine that quantitatively combines anomaly deviation scores, vulnerability context, and device-importance weights.",
        "original_req_type": "RISK_FUSION_ENGINE",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/policies/context.py",
            "src/homenet_aiss/policies/evaluator.py"
        ],
        "current_validation_files": [
            "tests/test_rq2_policy_primitives.py",
            "tests/test_rq2_policy_metrics.py",
            "research/gates/rq2-gate-closure.json"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "SCIENTIFICALLY_SUPERSEDED",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "SCIENTIFICALLY_SUPERSEDED",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Original Proposal multi-factor weighted fusion (R = alpha*A + beta*V + gamma*D) is SCIENTIFICALLY_SUPERSEDED. Governed RQ2 contextual policy (binary V, D; R = V + D; A as primary IF anomaly; C = detector agreement) is IMPLEMENTED_AND_VERIFIED under controlled contexts.",
        "demo_impact": "Decision engine computes composite contextual state for live flows.",
        "next_engineering_phase": "B5 / B9",
        "acceptance_criteria": "Contextual risk engine evaluates V, D, and A without uncalibrated ad-hoc heuristics.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PROP-OBJ-2B",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Incorporate device-specific CVE severity ratings directly retrieved from vulnerability sources.",
        "original_req_type": "VULNERABILITY_DATA_INTEGRATION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "NOT_IMPLEMENTED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "NOT_APPLICABLE",
        "original_success_metric_status": "SCIENTIFICALLY_SUPERSEDED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Exact dynamic CVE/CPE retrieval was replaced by controlled contextual scenario variable V in research; demo will use static/manual vendor/class vulnerability heuristic mapping.",
        "demo_impact": "Demo device table contains operator-assigned vulnerability scores V in [0, 1].",
        "next_engineering_phase": "B5 (Live ingestion + device identity)",
        "acceptance_criteria": "Device registry maps discovered device classes to static vulnerability ratings V.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PROP-OBJ-2C",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Validate the scoring formulation against at least three documented real-world IoT attack scenarios.",
        "original_req_type": "SCENARIO_VALIDATION",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/ledger/rq2_runner.py",
            "src/homenet_aiss/ledger/rq2_evidence_ledger.py"
        ],
        "current_validation_files": [
            "tests/test_rq2_runner_formal_mode.py",
            "research/analysis/rq2-attack-cluster-inventory-20260817.json",
            "research/gates/rq2-gate-closure.json"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Validated across 8 distinct attack categories (Mirai, BASHLITE, scan, udp, syn, ack, junk, combo), exceeding >=3 requirement.",
        "demo_impact": "Demo will simulate scan and SYN attack scenarios.",
        "next_engineering_phase": "B10 (Controlled rehearsal)",
        "acceptance_criteria": "Scenarios demonstrate progressive risk escalation in decision engine.",
        "primary_classification": "RESEARCH_REQUIRED"
    },

    # -------------------------------------------------------------------------
    # PROPOSAL OBJECTIVE 3 SPLIT
    # -------------------------------------------------------------------------
    {
        "req_id": "PROP-OBJ-3A",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Implement a confidence-aware decision engine that maps computed risk scores and detection confidence levels to a four-tier response set (monitor, rate-limit, isolate, redirect).",
        "original_req_type": "DECISION_POLICY_ENGINE",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/policies/actions.py",
            "src/homenet_aiss/policies/evaluator.py",
            "src/homenet_aiss/evaluation/consensus.py"
        ],
        "current_validation_files": [
            "tests/test_consensus_ensembles.py",
            "tests/test_rq2_policy_primitives.py",
            "research/gates/rq2-gate-closure.json"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "SCIENTIFICALLY_SUPERSEDED",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_WITH_REFINED_TERMINOLOGY",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Refined subjective 'confidence' to objective detector consensus (|IF - AE| concordant flag). PolicyAction defines MONITOR, RATE_LIMIT, BLOCK_CONTAIN; REDIRECT is reserved. Governed RQ2 evaluated MONITOR, RATE_LIMIT, BLOCK_CONTAIN only (REDIRECT_RQ2_EXPERIMENTAL_STATUS: NOT_EVALUATED_AS_PRIMARY_RQ2_ACTION). REDIRECT_LIVE_DEMO_STATUS: PENDING_B8_B9.",
        "demo_impact": "Decision service dispatches MONITOR/RATE_LIMIT/BLOCK_CONTAIN; REDIRECT pending B8/B9.",
        "next_engineering_phase": "B7 / B9",
        "acceptance_criteria": "Decision matrix evaluates tier deterministically.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PROP-OBJ-3B",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Demonstrate that confidence/consensus thresholding reduces unnecessary isolation events by a measurable margin compared to a threshold-only baseline.",
        "original_req_type": "DECISION_EVALUATION_TARGET",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/evaluation/policy_metrics.py",
            "src/homenet_aiss/ledger/rq2_runner.py"
        ],
        "current_validation_files": [
            "tests/test_rq2_policy_metrics.py",
            "research/gates/rq2-gate-closure.json"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "RQ2 observed a consistent reduction in unnecessary containment under controlled policy contexts (Delta UCR = -0.00321694 +- 0.00003822) with Delta ACR = 0 +- 0 in governed runs. H2 is SUPPORTED.",
        "demo_impact": "Demo will illustrate discordant anomaly event held in MONITOR to avoid unnecessary containment.",
        "next_engineering_phase": "B9 / B10",
        "acceptance_criteria": "False-containment avoidance demonstrated on testbed.",
        "primary_classification": "RESEARCH_REQUIRED"
    },

    # -------------------------------------------------------------------------
    # PROPOSAL OBJECTIVE 4 SPLIT
    # -------------------------------------------------------------------------
    {
        "req_id": "PROP-OBJ-4A",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Construct a deception layer comprising at least two configurable IoT honeypot profiles (Telnet camera, HTTP smart plug).",
        "original_req_type": "DECEPTION_INFRASTRUCTURE",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Required for capstone prototype demo.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "Cowrie Telnet/SSH and Flask HTTP mock running in isolated container.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PROP-OBJ-4B",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Implement attacker interaction logging (commands, payloads, session behaviour) in full within the honeypot.",
        "original_req_type": "DECEPTION_LOGGING",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Demonstrates session logging in UI / disk.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "Honeypot session emitted to JSONL log.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PROP-OBJ-4C",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Construct a feedback pipeline that channels attacker interaction logs into a labelled retraining corpus.",
        "original_req_type": "FEEDBACK_CORPUS_PIPELINE",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Evidence storage only; autonomous unsupervised retraining deferred.",
        "demo_impact": "Stores attack session artifacts for operator review.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "Interaction data saved to /data/honeypot/ corpus.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PROP-OBJ-4D",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Retrain anomaly detection models in situ at configurable intervals (weekly or >=500 samples).",
        "original_req_type": "AUTONOMOUS_RETRAINING",
        "scientific_req": True,
        "capstone_demo_req": False,
        "current_implementation_files": [
            "research/adaptation/adaptation-contract.json"
        ],
        "current_validation_files": [
            "research/adaptation/rq3-disposition.json",
            "research/gates/safety-rq3-readiness.json"
        ],
        "current_status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "original_requirement_fulfillment": "DEFERRED",
        "refined_governed_design_status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "original_success_metric_status": "DEFERRED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": False,
        "deferral_permitted": "yes",
        "deferral_rationale": "Autonomous retraining on uncurated honeypot traffic poses severe poisoning risks and was scientifically deferred under RQ3 governance.",
        "research_claim_impact": "Omitted from core publication claims; documented as future work.",
        "demo_impact": "Demo will provide optional manual retraining trigger script; automated continuous retraining disabled.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "Documented in report as deferred with safety justification.",
        "primary_classification": "DEFERRED_WITH_JUSTIFICATION"
    },
    {
        "req_id": "PROP-OBJ-4E",
        "source_file": "HomeNet_AiSS_Capstone_Proposal_final (8).pdf",
        "source_section": "Section 5 (Objectives)",
        "source_page_or_heading": "Page 11",
        "source_quote_or_exact_paraphrase": "Demonstrate that model performance on previously unseen attack variants improves after one retraining cycle.",
        "original_req_type": "RETRAINING_EVALUATION_TARGET",
        "scientific_req": True,
        "capstone_demo_req": False,
        "current_implementation_files": [],
        "current_validation_files": [
            "research/adaptation/rq3-disposition.json"
        ],
        "current_status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "original_requirement_fulfillment": "DEFERRED",
        "refined_governed_design_status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "original_success_metric_status": "DEFERRED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": False,
        "deferral_permitted": "yes",
        "deferral_rationale": "RQ3 adaptation claim deferred under scientific governance.",
        "research_claim_impact": "No paper claim made for autonomous retraining generalization.",
        "demo_impact": "None.",
        "next_engineering_phase": "None",
        "acceptance_criteria": "Formal record of RQ3 deferral in report.",
        "primary_classification": "DEFERRED_WITH_JUSTIFICATION"
    },

    # -------------------------------------------------------------------------
    # PRD FUNCTIONAL REQUIREMENTS (FR1 - FR18)
    # -------------------------------------------------------------------------
    {
        "req_id": "PRD-FR-01",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR1",
        "source_quote_or_exact_paraphrase": "The system SHALL capture raw per-packet and per-flow network traffic passively at the home router without active injection into the data path.",
        "original_req_type": "PASSIVE_CAPTURE",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "NOT_IMPLEMENTED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "NOT_APPLICABLE",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Blocker for live sniffer.",
        "next_engineering_phase": "B5 (Live ingestion + device identity)",
        "acceptance_criteria": "scapy.AsyncSniffer captures packets passively on target interface.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-02",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR2",
        "source_quote_or_exact_paraphrase": "The system SHALL extract a structured feature vector per flow including byte counts, inter-arrival times, flow duration, protocol distribution, and destination entropy.",
        "original_req_type": "LIVE_FLOW_FEATURE_EXTRACTION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "NOT_IMPLEMENTED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "NOT_APPLICABLE",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Blocker for Phase B6 (Flow builder and live adapter).",
        "next_engineering_phase": "B6 (Live feature/detection adapter)",
        "acceptance_criteria": "FlowBuilder state machine aggregates packets and extracts flow statistics.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-03",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR3",
        "source_quote_or_exact_paraphrase": "The system SHALL infer device identity from MAC address prefix using a manufacturer lookup table and associate flows with device classes.",
        "original_req_type": "DEVICE_IDENTITY",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/service/event_store.py"
        ],
        "current_validation_files": [
            "tests/test_service_and_api.py"
        ],
        "current_status": "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "original_requirement_fulfillment": "PARTIALLY_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "OUI lookup resolves MAC prefix; manual operator override supported.",
        "next_engineering_phase": "B5 (Live ingestion + device identity)",
        "acceptance_criteria": "Passive MAC sniffer resolves manufacturer and assigns device class.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-04",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR4",
        "source_quote_or_exact_paraphrase": "The system SHALL train per-device baseline models using Isolation Forest and Autoencoder architectures on benign traffic for a minimum of five IoT device classes.",
        "original_req_type": "MODEL_TRAINING",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/models/isolation_forest.py",
            "src/homenet_aiss/models/autoencoder.py"
        ],
        "current_validation_files": [
            "tests/test_isolation_forest.py",
            "tests/test_autoencoder.py",
            "research/results/rq1-integrated-finding.md"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "9 device classes verified.",
        "demo_impact": "Pre-trained models loaded.",
        "next_engineering_phase": "B6",
        "acceptance_criteria": "Trained baseline models loadable for all 9 devices.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-FR-05",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR5",
        "source_quote_or_exact_paraphrase": "The system SHALL score each incoming flow against its device-class baseline in real time and produce a combined anomaly score in [0, 1].",
        "original_req_type": "REAL_TIME_SCORING",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/evaluation/row_evaluator.py",
            "src/homenet_aiss/evaluation/detector_adapter.py"
        ],
        "current_validation_files": [
            "tests/test_rq2_row_evaluator.py",
            "tests/test_rq2_detector_adapter.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Evaluated in RQ1, RQ2, and RQ4.",
        "demo_impact": "Inference engine scores live flows.",
        "next_engineering_phase": "B6",
        "acceptance_criteria": "Inference outputs normalized anomaly scores.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-FR-06",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR6",
        "source_quote_or_exact_paraphrase": "The system SHALL flag flows exceeding a configurable anomaly threshold and pass them to the risk fusion module.",
        "original_req_type": "THRESHOLD_FILTER",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/evaluation/thresholding.py",
            "src/homenet_aiss/service/decision_service.py"
        ],
        "current_validation_files": [
            "tests/test_thresholding.py",
            "tests/test_service_and_api.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Thresholding rules frozen in contract.",
        "demo_impact": "Flagged flows trigger decision engine.",
        "next_engineering_phase": "B6 / B9",
        "acceptance_criteria": "Threshold exceedance dispatches anomaly events.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-FR-07",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR7",
        "source_quote_or_exact_paraphrase": "The system SHALL retrieve CVE/CVSS severity scores associated with source and destination devices and incorporate them into the composite risk score.",
        "original_req_type": "CVE_INTEGRATION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "NOT_IMPLEMENTED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "VENDOR_OR_CLASS_HEURISTIC_DEMO_ONLY",
        "original_success_metric_status": "SCIENTIFICALLY_SUPERSEDED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "EXACT_DEVICE_CVE_CVSS: NOT_IMPLEMENTED. CONTROLLED_RQ2_CONTEXT_V: IMPLEMENTED_AND_VERIFIED_FOR_EXPERIMENT (context.py binary V for governed scenarios). VENDOR_OR_CLASS_HEURISTIC: DEMO_CONTEXT_ONLY (static operator table, not live CVE/CVSS retrieval).",
        "demo_impact": "Demo may use static vendor/class V mapping; exact CVE/CVSS retrieval is out of scope.",
        "next_engineering_phase": "B5",
        "acceptance_criteria": "Vulnerability ratings loaded from local mapping table.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-08",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR8",
        "source_quote_or_exact_paraphrase": "The system SHALL compute composite risk score R = alpha*A + beta*V + gamma*D with parameters alpha, beta, gamma summing to 1.",
        "original_req_type": "RISK_FORMULATION",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/policies/context.py",
            "src/homenet_aiss/policies/evaluator.py"
        ],
        "current_validation_files": [
            "tests/test_rq2_policy_primitives.py",
            "tests/test_rq2_policy_metrics.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "SCIENTIFICALLY_SUPERSEDED",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Original PRD formula R = alpha*A + beta*V + gamma*D is NOT_IMPLEMENTED_AS_WRITTEN. Governed RQ2 uses binary V, D; A as primary IF anomaly; R = V + D; C = detector agreement — validated without claiming the original weighted formula was experimentally validated.",
        "demo_impact": "Risk engine emits composite state.",
        "next_engineering_phase": "B5 / B9",
        "acceptance_criteria": "Evaluator computes contextual risk.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-FR-09",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR9",
        "source_quote_or_exact_paraphrase": "The system SHALL compute a confidence estimate per detection event based on Isolation Forest / Autoencoder output agreement.",
        "original_req_type": "DETECTOR_CONSENSUS",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/evaluation/consensus.py"
        ],
        "current_validation_files": [
            "tests/test_consensus_ensembles.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "SCIENTIFICALLY_SUPERSEDED",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_WITH_REFINED_TERMINOLOGY",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Refined to DETECTOR_CONSENSUS.",
        "demo_impact": "Dashboard shows consensus state.",
        "next_engineering_phase": "B9",
        "acceptance_criteria": "Agreement metric gates containment decisions.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-FR-10",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR10",
        "source_quote_or_exact_paraphrase": "The system SHALL map each (R, confidence) pair to exactly one of four response tiers: Monitor, Rate-Limit, Isolate, Redirect.",
        "original_req_type": "TIER_MAPPING",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/policies/actions.py",
            "src/homenet_aiss/policies/evaluator.py"
        ],
        "current_validation_files": [
            "tests/test_rq2_policy_primitives.py",
            "tests/test_service_and_api.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "PARTIALLY_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "NOT_MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "PolicyAction implements MONITOR, RATE_LIMIT, BLOCK_CONTAIN; REDIRECT is reserved. Governed RQ2 evaluated three tiers only (REDIRECT_RQ2_EXPERIMENTAL_STATUS: NOT_EVALUATED_AS_PRIMARY_RQ2_ACTION). REDIRECT_LIVE_DEMO_STATUS: PENDING_B8_B9. Do not claim all four tiers were validated in RQ2.",
        "demo_impact": "MONITOR/RATE_LIMIT/BLOCK_CONTAIN dispatched; REDIRECT pending B8/B9 honeypot actuation.",
        "next_engineering_phase": "B7",
        "acceptance_criteria": "Deterministic tier assignment.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-FR-11",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR11",
        "source_quote_or_exact_paraphrase": "The system SHALL execute VLAN reassignment and rate-limiting via OpenWrt-compatible router APIs or SDN controller commands.",
        "original_req_type": "ACTION_EXECUTION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "NOT_IMPLEMENTED",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "MET_WITH_REFINED_TERMINOLOGY",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "VLAN isolation is NOT implemented; Linux iptables/nftables DROP and tc rate-limiting are used for network containment.",
        "demo_impact": "Blocker for live actuation.",
        "next_engineering_phase": "B7 (Safe action executor)",
        "acceptance_criteria": "Executor applies tc rate limit and iptables block with verified rollback.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-12",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR12",
        "source_quote_or_exact_paraphrase": "The system SHALL log all executed actions with timestamp, triggering evidence, and confidence score.",
        "original_req_type": "ACTION_LOGGING",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/service/event_store.py"
        ],
        "current_validation_files": [
            "tests/test_service_and_api.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Audit logging verified.",
        "demo_impact": "History available in web console.",
        "next_engineering_phase": "B9",
        "acceptance_criteria": "All actions logged to SQLite.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-FR-13",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR13",
        "source_quote_or_exact_paraphrase": "The system SHALL operate a minimum of two honeypot profiles (Telnet camera, HTTP smart plug) on an isolated compute node.",
        "original_req_type": "HONEYPOT_PROFILES",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Required for demo deception flow.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "Cowrie and Flask mock running in Docker.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-14",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR14",
        "source_quote_or_exact_paraphrase": "The system SHALL log full attacker session data (commands, payloads, session behavior) within the honeypot environment.",
        "original_req_type": "SESSION_LOGGING",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Shows captured session logs.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "JSONL logs written to /data/honeypot/.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-15",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR15",
        "source_quote_or_exact_paraphrase": "The deception layer SHALL be fully isolated from the production network — no egress path to live devices from honeypot context.",
        "original_req_type": "HONEYPOT_ISOLATION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Safety requirement.",
        "demo_impact": "Prevents honeypot lateral movement.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "Honeypot network drops all egress to LAN.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-16",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR16",
        "source_quote_or_exact_paraphrase": "The system SHALL aggregate confirmed true positives and honeypot interaction logs into a labelled retraining corpus.",
        "original_req_type": "CORPUS_AGGREGATION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Shows interaction corpus building.",
        "next_engineering_phase": "B8 (Honeypot + redirect)",
        "acceptance_criteria": "Interaction artifacts saved to disk.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-FR-17",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR17",
        "source_quote_or_exact_paraphrase": "The system SHALL retrain anomaly detection models at configurable intervals or upon accumulation of >=500 labelled samples.",
        "original_req_type": "AUTONOMOUS_RETRAINING",
        "scientific_req": True,
        "capstone_demo_req": False,
        "current_implementation_files": [
            "research/adaptation/adaptation-contract.json"
        ],
        "current_validation_files": [
            "research/adaptation/rq3-disposition.json",
            "research/gates/safety-rq3-readiness.json"
        ],
        "current_status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "original_requirement_fulfillment": "DEFERRED",
        "refined_governed_design_status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "original_success_metric_status": "DEFERRED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": False,
        "deferral_permitted": "yes",
        "deferral_rationale": "Scientifically deferred under RQ3 research governance.",
        "research_claim_impact": "Omitted from paper claims.",
        "demo_impact": "Manual simulated trigger only.",
        "next_engineering_phase": "B8",
        "acceptance_criteria": "Retraining disabled in live mode.",
        "primary_classification": "DEFERRED_WITH_JUSTIFICATION"
    },
    {
        "req_id": "PRD-FR-18",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 6 (Functional Requirements)",
        "source_page_or_heading": "FR18",
        "source_quote_or_exact_paraphrase": "The system SHALL replace active baseline models with retrained versions without service interruption.",
        "original_req_type": "HOT_RELOAD",
        "scientific_req": False,
        "capstone_demo_req": False,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": False,
        "deferral_permitted": "yes",
        "deferral_rationale": "Service restart is acceptable for minimum 15-minute live demo; zero-downtime hot-reload is an optional productization feature.",
        "research_claim_impact": "None.",
        "demo_impact": "Non-blocking for live demo.",
        "next_engineering_phase": "B6",
        "acceptance_criteria": "Model reloads on restart.",
        "primary_classification": "OPTIONAL_PRODUCTIZATION"
    },

    # -------------------------------------------------------------------------
    # PRD NON-FUNCTIONAL REQUIREMENTS (NFR)
    # -------------------------------------------------------------------------
    {
        "req_id": "PRD-NFR-PERF",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 7 (Non-Functional Requirements)",
        "source_page_or_heading": "Performance",
        "source_quote_or_exact_paraphrase": "Real-time flow scoring latency must not introduce perceptible network degradation; feature extraction and anomaly scoring must complete within inter-packet gap.",
        "original_req_type": "SYSTEM_PERFORMANCE",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "scripts/research/analyze_rq4_primary.py"
        ],
        "current_validation_files": [
            "research/results/rq4/analysis/attempt_004-analysis.json",
            "research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json"
        ],
        "current_status": "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "original_requirement_fulfillment": "PARTIALLY_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "original_success_metric_status": "MET_WITH_REFINED_TERMINOLOGY",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "RQ4 observed ~16.9-17.6 ms median S4 pipeline service cost under synthetic feature replay on x86_64 CPU-only single worker; live end-to-end latency (including packet sniffer and OS actuation) will be validated on testbed in B10.",
        "demo_impact": "Demo load (<10 rec/s) is well within the 50 rec/s unsaturated zone.",
        "next_engineering_phase": "B6 / B10",
        "acceptance_criteria": "End-to-end pipeline latency <30 ms on testbed.",
        "primary_classification": "RESEARCH_REQUIRED"
    },
    {
        "req_id": "PRD-NFR-SCALE",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 7 (Non-Functional Requirements)",
        "source_page_or_heading": "Scalability",
        "source_quote_or_exact_paraphrase": "Must handle heterogeneous device inventories of typical home networks (5-30+ devices) with linear scaling.",
        "original_req_type": "SCALABILITY",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "research/workloads/rq1-resource/bundle-inventory.json"
        ],
        "current_validation_files": [
            "research/results/rq4/analysis/attempt_004-device-load-summary.csv"
        ],
        "current_status": "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "original_requirement_fulfillment": "PARTIALLY_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_NOT_LIVE_VALIDATED",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Nine governed device classes were evaluated via RQ4 record-rate load characterization with bounded worker-process RSS. Device-count linear scaling to 30+ simultaneously active physical devices was not tested.",
        "demo_impact": "Supports testbed device registration; 30+ concurrent active device scaling not validated.",
        "next_engineering_phase": "B5",
        "acceptance_criteria": "Nine device classes characterized; 30+ simultaneous active device linear scaling remains untested.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    },
    {
        "req_id": "PRD-NFR-REL",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 7 (Non-Functional Requirements)",
        "source_page_or_heading": "Reliability",
        "source_quote_or_exact_paraphrase": "System must continue passive monitoring even if the action/deception layer is unavailable.",
        "original_req_type": "RELIABILITY_GRACEFUL_DEGRADATION",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/service/decision_service.py"
        ],
        "current_validation_files": [
            "tests/test_service_and_api.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "None.",
        "demo_impact": "Ensures demo stability.",
        "next_engineering_phase": "B7",
        "acceptance_criteria": "Action failure logs error without halting sniffing.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-NFR-SEC",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 7 (Non-Functional Requirements)",
        "source_page_or_heading": "Security",
        "source_quote_or_exact_paraphrase": "Honeypot environment must be network-isolated; no path from attacker-controlled process to production devices; tamper-evident logs.",
        "original_req_type": "DECEPTION_CONTAINMENT_SECURITY",
        "scientific_req": False,
        "capstone_demo_req": True,
        "current_implementation_files": [],
        "current_validation_files": [],
        "current_status": "DESIGN_ONLY",
        "original_requirement_fulfillment": "NOT_IMPLEMENTED_AS_WRITTEN",
        "refined_governed_design_status": "DESIGN_ONLY",
        "original_success_metric_status": "NOT_TESTED",
        "required_before_final_paper": False,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Critical safety requirement.",
        "demo_impact": "Must be verified before live traffic redirection.",
        "next_engineering_phase": "B8",
        "acceptance_criteria": "Honeypot cannot route or ping LAN subnets.",
        "primary_classification": "DEMO_REQUIRED"
    },
    {
        "req_id": "PRD-NFR-EXPL",
        "source_file": "HomeNet-AiSS_PRD.md",
        "source_section": "Section 7 (Non-Functional Requirements)",
        "source_page_or_heading": "Explainability",
        "source_quote_or_exact_paraphrase": "All automated response decisions must be logged with triggering evidence, risk score, and confidence level; dashboard surfaces per-device risk and timelines.",
        "original_req_type": "EXPLAINABILITY_DASHBOARD",
        "scientific_req": True,
        "capstone_demo_req": True,
        "current_implementation_files": [
            "src/homenet_aiss/service/event_store.py",
            "src/homenet_aiss/service/static/index.html",
            "src/homenet_aiss/service/static/app.js"
        ],
        "current_validation_files": [
            "tests/test_web_console.py",
            "tests/test_service_and_api.py"
        ],
        "current_status": "IMPLEMENTED_AND_VERIFIED",
        "original_requirement_fulfillment": "MET_AS_WRITTEN",
        "refined_governed_design_status": "IMPLEMENTED_AND_VERIFIED",
        "original_success_metric_status": "MET_AS_WRITTEN",
        "required_before_final_paper": True,
        "required_before_final_live_demo": True,
        "deferral_permitted": "no",
        "deferral_rationale": None,
        "research_claim_impact": "Explainable audit trail verified.",
        "demo_impact": "Web console visualizes live alerts and sub-scores.",
        "next_engineering_phase": "B9",
        "acceptance_criteria": "Dashboard displays live/near-live device telemetry and audit log.",
        "primary_classification": "ORIGINAL_COMMITMENT_REQUIRED_FOR_CAPSTONE"
    }
]

# Separate audit findings and conflict reconciliations
AUDIT_FINDINGS = [
    {
        "finding_id": "FINDING-SURVEY-AUDIT",
        "topic": "Human-Subject Survey / Questionnaire Requirement",
        "status": "SURVEY_NOT_REQUIRED_BY_SOURCES",
        "evidence": "Comprehensive regex scan across Proposal PDF, PRD, Architecture, and Research Roadmap revealed zero occurrences of survey, questionnaire, Likert scale, or System Usability Scale (SUS) requirements.",
        "governance_decision": "No human-subject survey is required for capstone completion. HomeNet-AiSS is an autonomous quantitative systems framework evaluated on network telemetry."
    },
    {
        "finding_id": "FINDING-JETSON-HARDWARE",
        "topic": "Physical NVIDIA Jetson Nano Hardware Deployment",
        "status": "DEFERRED_HARDWARE_UNAVAILABLE_ARM64_PORTABLE",
        "evidence": "Physical Jetson Nano 4GB board is physically unavailable in the lab. ARM64 Linux userspace portability is formally validated under QEMU Docker emulation (test_arm64_portability.py passed). Primary systems characterization completed on x86_64 (RQ4).",
        "governance_decision": "Prohibited claim register strictly forbids Jetson hardware performance claims. Live capstone demo will execute on the development host."
    },
    {
        "finding_id": "FINDING-RQ3-DEFERRED",
        "topic": "Deception-Assisted Autonomous Retraining",
        "status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        "evidence": "Autonomous retraining on uncurated honeypot traffic introduces severe risks of model poisoning and concept corruption (rq3-disposition.json).",
        "governance_decision": "Honeypot session logging is retained for demo prototype; autonomous retraining is omitted from paper claims."
    }
]

CONFLICT_RECONCILIATIONS = [
    {
        "conflict_id": "CONF-01-CONFIDENCE-VS-CONSENSUS",
        "proposal_term": "Calibrated Confidence",
        "governed_reality": "Detector Consensus / Model Agreement (|IF - AE| concordant flag)",
        "reconciliation": "Refined across all contracts and paper sections to prevent uncalibrated probabilistic claims."
    },
    {
        "conflict_id": "CONF-02-VLAN-VS-FIREWALL-BLOCK",
        "proposal_term": "VLAN Isolation / Quarantine Reassignment",
        "governed_reality": "Firewall Host/Port Drop (iptables/nftables) & TC Rate Limiting",
        "reconciliation": "Prohibited claim register forbids calling packet filtering 'VLAN isolation'; IEEE 802.1Q dynamic VLANs marked as future enterprise extension."
    },
    {
        "conflict_id": "CONF-03-CVE-EXACT-VS-HEURISTIC",
        "proposal_term": "Exact Device-Specific CVE Severity",
        "governed_reality": "Device-Class / Manufacturer Vulnerability Weight Heuristic V in [0, 1]",
        "reconciliation": "Documented as vendor/class risk weight; dynamic live CPE lookup replaced with deterministic cached table."
    },
    {
        "conflict_id": "CONF-04-DECEPTION-RETRAINING-VS-RQ3-DEFERRED",
        "proposal_term": "Closed-Loop Autonomous Retraining on Attacker Traffic",
        "governed_reality": "RQ3 Scientifically Deferred; Honeypot Session Logging Retained for Demo",
        "reconciliation": "Honeypot container captures session JSONL for demonstration; paper explicitly notes autonomous retraining is deferred to avoid model poisoning."
    },
    {
        "conflict_id": "CONF-05-JETSON-VS-X86-PORTABILITY",
        "proposal_term": "NVIDIA Jetson Nano Physical Benchmark",
        "governed_reality": "ARM64 Software Portability Validated (QEMU/Docker); x86_64 Systems Envelope (RQ4)",
        "reconciliation": "Physical Jetson marked DEFERRED_HARDWARE_UNAVAILABLE; systems characterization frozen on verified x86_64 host."
    },
    {
        "conflict_id": "CONF-06-CICFLOWMETER-VS-SCAPY-FLOWBUILDER",
        "proposal_term": "CICFlowMeter / tshark Ingestion",
        "governed_reality": "Python scapy AsyncSniffer + Custom NumPy FlowBuilder",
        "reconciliation": "Architecture fixed eliminated Java/JVM dependencies for lightweight edge execution."
    }
]


def generate_traceability_matrix_artifacts():
    out_json_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.json"
    out_md_path = REPO_ROOT / "research/audits/capstone-requirements-completion-lock.md"
    plan_md_path = REPO_ROOT / ".planning/CAPSTONE_COMPLETION_PLAN.md"
    graph_md_path = REPO_ROOT / ".planning/LIVE_DEMO_DEPENDENCY_GRAPH.md"
    state_md_path = REPO_ROOT / ".planning/STATE.md"

    # Compute Summary Stats dynamically from REQUIREMENTS_MATRIX
    total_reqs = len(REQUIREMENTS_MATRIX)
    status_counts: Dict[str, int] = {}
    class_counts: Dict[str, int] = {}
    metric_status_counts: Dict[str, int] = {}
    fulfillment_counts: Dict[str, int] = {}
    refined_status_counts: Dict[str, int] = {}
    mandatory_demo_count = 0
    mandatory_paper_count = 0
    scientific_count = 0
    capstone_demo_count = 0

    for r in REQUIREMENTS_MATRIX:
        st = r["current_status"]
        cl = r["primary_classification"]
        ms = r["original_success_metric_status"]
        of = r["original_requirement_fulfillment"]
        rs = r["refined_governed_design_status"]

        status_counts[st] = status_counts.get(st, 0) + 1
        class_counts[cl] = class_counts.get(cl, 0) + 1
        metric_status_counts[ms] = metric_status_counts.get(ms, 0) + 1
        fulfillment_counts[of] = fulfillment_counts.get(of, 0) + 1
        refined_status_counts[rs] = refined_status_counts.get(rs, 0) + 1

        if r["required_before_final_live_demo"]:
            mandatory_demo_count += 1
        if r["required_before_final_paper"]:
            mandatory_paper_count += 1
        if r["scientific_req"]:
            scientific_count += 1
        if r["capstone_demo_req"]:
            capstone_demo_count += 1

    audit_payload = {
        "audit_meta": {
            "audit_id": "AUDIT-CAPSTONE-COMPLETION-LOCK-20260820-002",
            "audit_version": "2.0-CORRECTED",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "target_milestone": "v1.0 Capstone Final Submission & Live Demo",
            "git_head": "37f01c875b48f49dffa6ee3666e873fdf775dda5",
            "b4_governance_status": "B4_FINAL_AWAITING_HUMAN_ACCEPTANCE",
            "b5_authorization_status": "B5_UNAUTHORIZED",
            "survey_requirement_status": "SURVEY_NOT_REQUIRED_BY_SOURCES",
            "hardware_jetson_status": "DEFERRED_HARDWARE_UNAVAILABLE_ARM64_PORTABLE",
            "rq3_adaptation_status": "DEFERRED_BY_RESEARCH_GOVERNANCE",
        },
        "summary_statistics": {
            "total_source_requirements_audited": total_reqs,
            "status_breakdown": status_counts,
            "classification_breakdown": class_counts,
            "success_metric_status_breakdown": metric_status_counts,
            "original_fulfillment_breakdown": fulfillment_counts,
            "refined_governed_status_breakdown": refined_status_counts,
            "mandatory_before_live_demo": mandatory_demo_count,
            "mandatory_before_final_paper": mandatory_paper_count,
            "scientific_requirement_count": scientific_count,
            "capstone_demo_requirement_count": capstone_demo_count,
        },
        "requirements_matrix": REQUIREMENTS_MATRIX,
        "audit_findings": AUDIT_FINDINGS,
        "high_risk_reconciled_conflicts": CONFLICT_RECONCILIATIONS
    }

    # Write JSON Artifact
    out_json_path.write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")
    print(f"Generated {out_json_path}")

    # Generate Markdown Audit Report
    md_lines = []
    md_lines.append("# Capstone Requirements Traceability & Completion Lock (Corrective Audit)")
    md_lines.append("")
    md_lines.append("**Audit ID:** `AUDIT-CAPSTONE-COMPLETION-LOCK-20260820-002`")
    md_lines.append(f"**Date (UTC):** `{audit_payload['audit_meta']['timestamp_utc'][:10]}`")
    md_lines.append("**Governing Baseline Commit:** `37f01c875b48f49dffa6ee3666e873fdf775dda5`")
    md_lines.append("**Status:** `B4_FINAL_AWAITING_HUMAN_ACCEPTANCE` | `B5_UNAUTHORIZED`")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## 1. Executive Summary & Dynamically Reconciled Statistics")
    md_lines.append("")
    md_lines.append(f"- **Total Source Requirements Audited:** `{total_reqs}` (Actual Proposal & PRD requirements only)")
    md_lines.append(f"- **Implemented & Verified (Code + Evidence):** `{status_counts.get('IMPLEMENTED_AND_VERIFIED', 0)}`")
    md_lines.append(f"- **Implemented (Needs Live Testbed Adapter):** `{status_counts.get('IMPLEMENTED_NOT_LIVE_VALIDATED', 0)}`")
    md_lines.append(f"- **Design-Only (Live Data Plane / Actuation / Honeypot):** `{status_counts.get('DESIGN_ONLY', 0)}`")
    md_lines.append(f"- **Not Implemented (Live Sniffer / Live Flow Extractor / Live Actuation):** `{status_counts.get('NOT_IMPLEMENTED', 0)}`")
    md_lines.append(f"- **Deferred by Research Governance (RQ3 Autonomous Retraining):** `{status_counts.get('DEFERRED_BY_RESEARCH_GOVERNANCE', 0)}`")
    md_lines.append("")
    md_lines.append(f"- **Mandatory Before Live Demo:** `{mandatory_demo_count}` (required_before_final_live_demo)")
    md_lines.append(f"- **Mandatory Before Final Paper:** `{mandatory_paper_count}` (required_before_final_paper)")
    md_lines.append(f"- **Scientific Scope Count:** `{scientific_count}` (scientific_req)")
    md_lines.append(f"- **Capstone Demo Scope Count:** `{capstone_demo_count}` (capstone_demo_req)")
    md_lines.append("")
    md_lines.append("### Original Fulfillment Breakdown")
    for of, cnt in fulfillment_counts.items():
        md_lines.append(f"- `{of}`: `{cnt}`")
    md_lines.append("")
    md_lines.append("### Refined Governed Design Status Breakdown")
    for rs, cnt in refined_status_counts.items():
        md_lines.append(f"- `{rs}`: `{cnt}`")
    md_lines.append("")
    md_lines.append("### Success Metric Reconciliation Breakdown")
    for ms, cnt in metric_status_counts.items():
        md_lines.append(f"- `{ms}`: `{cnt}`")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## 2. Reconciled High-Risk Contradictions & Methodological Truth")
    md_lines.append("")
    md_lines.append("| Conflict ID | Original Proposal / PRD Commitment | Actual Governed Truth in Code & Research | Methodological Reconciliation |")
    md_lines.append("|---|---|---|---|")
    for c in audit_payload["high_risk_reconciled_conflicts"]:
        md_lines.append(f"| `{c['conflict_id']}` | **{c['proposal_term']}** | {c['governed_reality']} | {c['reconciliation']} |")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## 3. Complete Requirements Traceability Matrix")
    md_lines.append("")
    md_lines.append("| ID | Source | Commitment Summary | Status | Classification | Metric Status | Demo Req? | Paper Req? | Next Phase |")
    md_lines.append("|---|---|---|---|---|---|---|---|---|")
    for r in REQUIREMENTS_MATRIX:
        md_lines.append(
            f"| `{r['req_id']}` | {r['source_file']} ({r['source_section']}) | {r['source_quote_or_exact_paraphrase'][:60]}... | "
            f"`{r['current_status']}` | `{r['primary_classification']}` | `{r['original_success_metric_status']}` | "
            f"{'YES' if r['capstone_demo_req'] else 'NO'} | {'YES' if r['scientific_req'] else 'NO'} | "
            f"**{r['next_engineering_phase']}** |"
        )
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")
    md_lines.append("## 4. Key Corrective Audit Disclosures")
    md_lines.append("")
    md_lines.append("### 4.1 SM-01 & PROP-OBJ-1C Detection Performance Truth")
    md_lines.append("- **Frozen Primary RQ1 Evidence ($q=0.01$):**")
    md_lines.append("  - Autoencoder: $TPR \\approx 72.07\\%$, $FPR \\approx 0.97\\%$, Macro-$F_1 \\approx 0.8164$")
    md_lines.append("  - Isolation Forest: $TPR \\approx 20.28\\%$, $FPR \\approx 0.88\\%$, Macro-$F_1 \\approx 0.2832$")
    md_lines.append("  - Disjunctive Ensemble (OR): $TPR \\approx 72.07\\%$, $FPR \\approx 1.62\\%$")
    md_lines.append("  - Conjunctive Ensemble (AND): $TPR \\approx 20.28\\%$, $FPR \\approx 0.23\\%$")
    md_lines.append("  - **Governed H1 Disposition:** `H1_NOT_SUPPORTED`.")
    md_lines.append(r"- **Reconciliation:** The original success metric ($\ge 85\%$ TPR with $<10\%$ FPR) is marked `NOT_MET_AS_WRITTEN_AT_PRIMARY_OPERATING_POINT`. Research claims do NOT cherry-pick secondary $q=0.05$ sensitivities to claim the original metric was met.")
    md_lines.append("")
    md_lines.append("### 4.2 RQ2 Risk-Fusion, Response-Action Boundary & Significance Truth")
    md_lines.append("- **Governed RQ2 Implementation:** Evaluated controlled contextual policies where $A$ is the primary IF anomaly state, $V$ and $D$ are binary contextual variables, joint risk state is $R = V + D$, and $C$ is detector agreement (|IF - AE| concordant flag).")
    md_lines.append("- **Proposal Formula:** $R = \\alpha A + \\beta V + \\gamma D$ is documented as `ORIGINAL_COMMITMENT` with `original_requirement_fulfillment = NOT_IMPLEMENTED_AS_WRITTEN`; governed contextual policy is `refined_governed_design_status = IMPLEMENTED_AND_VERIFIED`.")
    md_lines.append("- **Response Actions:** Code defines MONITOR, RATE_LIMIT, BLOCK_CONTAIN; REDIRECT is reserved. Governed RQ2 evaluated MONITOR, RATE_LIMIT, BLOCK_CONTAIN only (`REDIRECT_RQ2_EXPERIMENTAL_STATUS: NOT_EVALUATED_AS_PRIMARY_RQ2_ACTION`). `REDIRECT_LIVE_DEMO_STATUS: PENDING_B8_B9`. BLOCK_CONTAIN denotes host firewall DROP, not VLAN isolation.")
    md_lines.append("- **Statistical Wording:** RQ2 observed a consistent reduction in unnecessary containment under governed controlled contexts (mean $\\Delta UCR = -0.00321694 \\pm 0.00003822$, $\\Delta ACR = 0 \\pm 0$). Claims of statistical significance, non-inferiority, or equivalence are excluded.")
    md_lines.append("")
    md_lines.append("### 4.3 115-Feature Extractor Status")
    md_lines.append("- **Status:** `LIVE_115_FEATURE_EXTRACTION = NOT_IMPLEMENTED`")
    md_lines.append("- **Boundary:** Offline preprocessors and scalers exist, but real-time packet-to-115-feature extraction from live network traffic is not implemented. This is the primary technical objective of Phase B6.")
    md_lines.append("")
    md_lines.append("### 4.4 Actuation Safety Guardrails")
    md_lines.append("- Phase B7 implementation will enforce: `DRY_RUN` default, explicit interface allowlists, explicit target IP/MAC allowlists, management subnet protection, rule idempotency, automatic expiry timers, and verified rollback commands.")
    md_lines.append("")
    out_md_path.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Generated {out_md_path}")

    # Generate Capstone Completion Plan
    plan_lines = []
    plan_lines.append("# HomeNet-AiSS: Capstone Completion & Engineering Plan")
    plan_lines.append("")
    plan_lines.append("This document governs the remaining engineering phases required to deliver the final live-device capstone demonstration and prepare the final academic report.")
    plan_lines.append("")
    plan_lines.append("## Phased Implementation Roadmap")
    plan_lines.append("")
    plan_lines.append("### Phase B4: Capstone Requirements Completion Lock [COMPLETED - CORRECTED]")
    plan_lines.append("- Comprehensive audit of Proposal, PRD, Architecture, and Roadmap against codebase.")
    plan_lines.append("- Reconciled conflicts (Consensus vs Confidence, Firewall vs VLAN, x86_64 vs Jetson, RQ3 boundary).")
    plan_lines.append("- Produced completion lock matrix and dependency plan.")
    plan_lines.append("")
    plan_lines.append("### Phase B5: Live Ingestion & Device Identity [UNAUTHORIZED - READY]")
    plan_lines.append("- Scope strictly limited to: passive packet capture (`scapy.AsyncSniffer`), packet metadata/timestamps, interface lifecycle, passive device identity (ARP/DHCP sniffing + OUI lookup), manual device mapping overrides, and capture logging.")
    plan_lines.append("- Does NOT attempt 115-feature extraction.")
    plan_lines.append("- Tests: `tests/test_live_ingestion.py`.")
    plan_lines.append("")
    plan_lines.append("### Phase B6: Live Feature Extraction & Detection Adapter")
    plan_lines.append("- Implement `src/homenet_aiss/ingestion/flow_builder.py` (5-tuple aggregation, state tracking).")
    plan_lines.append("- Implement `src/homenet_aiss/ingestion/feature_adapter.py` bridging real-time flows to model input scaler.")
    plan_lines.append("- Tests: `tests/test_flow_builder.py`.")
    plan_lines.append("")
    plan_lines.append("### Phase B7: Safe Network Action Executor")
    plan_lines.append("- Implement `src/homenet_aiss/executor/network_actions.py` (`tc` rate-limiting, `iptables`/`nftables` block/redirect, rollback commands).")
    plan_lines.append("- Implement safety guardrails (management subnet allowlist, auto-expire dry-run timers).")
    plan_lines.append("- Tests: `tests/test_network_actions.py`.")
    plan_lines.append("")
    plan_lines.append("### Phase B8: Deception Honeypot & Session Logging")
    plan_lines.append("- Configure containerized Cowrie (SSH/Telnet) + Flask HTTP device mock in `docker/honeypot/`.")
    plan_lines.append("- Setup isolated Docker bridge (`honeypot-net`) with strict LAN egress DROP rules.")
    plan_lines.append("- Implement session logger emitting JSONL to `data/honeypot/`.")
    plan_lines.append("- Tests: `tests/test_honeypot_isolation.py`.")
    plan_lines.append("")
    plan_lines.append("### Phase B9: Live Service & Dashboard Integration")
    plan_lines.append("- Wire live sniffer, decision engine, action executor, and web console via FastAPI WebSocket / REST.")
    plan_lines.append("- Update web UI with live/simulated mode toggle, active device cards, consensus badges, and rollback buttons.")
    plan_lines.append("- Tests: `tests/test_live_service_integration.py`.")
    plan_lines.append("")
    plan_lines.append("### Phase B10: Full Controlled-Device Rehearsal")
    plan_lines.append("- Conduct end-to-end rehearsal on 2-4 testbed devices.")
    plan_lines.append("- Capture demo evidence log (`HN-AISS-DEMO-<YYYYMMDD>-001`).")
    plan_lines.append("")
    plan_lines.append("### Phase B11: Final Demo Evidence Lock")
    plan_lines.append("- Package demo runbook, configuration manifests, sample PCAPs, and screencasts.")
    plan_lines.append("")
    plan_lines.append("### Phase B12: Manuscript Assembly & Capstone Final Submission")
    plan_lines.append("- Assemble final LaTeX paper and capstone project report.")
    plan_lines.append("- Sync all empirical evidence from frozen RQ1, RQ2, and RQ4 registries.")
    plan_lines.append("")
    plan_md_path.write_text("\n".join(plan_lines), encoding="utf-8")
    print(f"Generated {plan_md_path}")

    # Generate Dependency Graph
    graph_lines = []
    graph_lines.append("# Live Demo Engineering Dependency Graph")
    graph_lines.append("")
    graph_lines.append("```mermaid")
    graph_lines.append("graph TD")
    graph_lines.append("    B4[Phase B4: Completion Lock] --> B5[Phase B5: Ingestion & Device Discovery]")
    graph_lines.append("    B5 --> B6[Phase B6: Flow Builder & Detection Adapter]")
    graph_lines.append("    B4 --> B7[Phase B7: Network Action Executor]")
    graph_lines.append("    B4 --> B8[Phase B8: Deception Honeypot]")
    graph_lines.append("    B6 --> B9[Phase B9: Live Service & Dashboard Integration]")
    graph_lines.append("    B7 --> B9")
    graph_lines.append("    B8 --> B9")
    graph_lines.append("    B9 --> B10[Phase B10: Controlled Testbed Rehearsal]")
    graph_lines.append("    B10 --> B11[Phase B11: Demo Evidence Lock]")
    graph_lines.append("    B11 --> B12[Phase B12: Paper & Final Submission]")
    graph_lines.append("```")
    graph_lines.append("")
    graph_md_path.write_text("\n".join(graph_lines), encoding="utf-8")
    print(f"Generated {graph_md_path}")

    # Generate STATE.md with exact matching counts
    state_lines = []
    state_lines.append("---")
    state_lines.append("gsd_state_version: 1.0")
    state_lines.append("milestone: v1.0")
    state_lines.append("milestone_name: milestone")
    state_lines.append("current_phase: B4")
    state_lines.append("current_phase_name: capstone-requirements-completion-lock")
    state_lines.append("status: ready-for-human-completion-review")
    state_lines.append("stopped_at: Capstone Requirements Completion Lock Finalized (Audit Finalized - Awaiting Human Acceptance to Authorize Phase B5)")
    state_lines.append(f"last_updated: \"{audit_payload['audit_meta']['timestamp_utc']}\"")
    state_lines.append(f"last_activity: {audit_payload['audit_meta']['timestamp_utc'][:10]}")
    state_lines.append(f"last_activity_desc: Final Capstone Completion Lock audit. Recomputed dynamic counts ({total_reqs} source requirements: {status_counts.get('IMPLEMENTED_AND_VERIFIED', 0)} verified, {status_counts.get('IMPLEMENTED_NOT_LIVE_VALIDATED', 0)} not live-validated, {status_counts.get('DESIGN_ONLY', 0)} design-only, {status_counts.get('NOT_IMPLEMENTED', 0)} not implemented, {status_counts.get('DEFERRED_BY_RESEARCH_GOVERNANCE', 0)} deferred). Mandatory demo={mandatory_demo_count}, paper={mandatory_paper_count}; scientific scope={scientific_count}, demo scope={capstone_demo_count}.")
    state_lines.append("progress:")
    state_lines.append("  total_phases: 12")
    state_lines.append("  completed_phases: 4")
    state_lines.append("  deferred_phases: 2")
    state_lines.append("  pending_phases: 6")
    state_lines.append("---")
    state_lines.append("")
    state_lines.append("# Project State: HomeNet-AiSS")
    state_lines.append("")
    state_lines.append("## Project Reference")
    state_lines.append("")
    state_lines.append("See: .planning/PROJECT.md (updated 2026-08-14)")
    state_lines.append("")
    state_lines.append("**Core value:** Produce defensible, reproducible evidence for whether a contextual detector-consensus-aware response policy reduces unnecessary IoT containment while preserving attack-containment effectiveness on edge-constrained home-network infrastructure.")
    state_lines.append("**Current focus:** Capstone Completion & Live Testbed Demonstration Roadmap (Phase B4 Corrective Lock)")
    state_lines.append("")
    state_lines.append("## Current Position")
    state_lines.append("")
    state_lines.append("Phase: B4 (capstone-requirements-completion-lock) — FINALIZED")
    state_lines.append("Status: B4_FINAL_AWAITING_HUMAN_ACCEPTANCE — B5_UNAUTHORIZED")
    state_lines.append(f"Last activity: {audit_payload['audit_meta']['timestamp_utc'][:10]} — Reconciled source requirements ({total_reqs} total: mandatory demo={mandatory_demo_count}, mandatory paper={mandatory_paper_count}; scientific scope={scientific_count}, demo scope={capstone_demo_count}).")
    state_lines.append("")
    state_lines.append("Progress: ░░░░░░░░░░ [██████████] 100% of approved offline research scope; live demo roadmap mapped.")
    state_lines.append("")
    state_lines.append("## Execution State Summary")
    state_lines.append("")
    state_lines.append("- [Phase 00]: Complete & Closed.")
    state_lines.append("- [RQ1]: RQ1 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H1 is NOT_SUPPORTED.")
    state_lines.append("- [Portability]: ARM64 Linux Userspace Portability is COMPLETE with APPROVED_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT. Physical Jetson resource benchmark is DEFERRED_HARDWARE_UNAVAILABLE.")
    state_lines.append("- [RQ2]: RQ2 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H2 is SUPPORTED.")
    state_lines.append("- [RQ3]: RQ3 remains DEFERRED.")
    state_lines.append("- [Capstones B1-B3]: B1, B2, B3 ACCEPTED under SIMULATED_OFFLINE action mode.")
    state_lines.append("- [RQ4 Extension]: Primary Attempt 004 accepted, systems envelope characterized, findings frozen under research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json. Gate is RQ4_CLOSED_WITH_FROZEN_FINDINGS.")
    state_lines.append(f"- [Capstone Completion Lock (Phase B4 Final)]:")
    state_lines.append(f"  - {total_reqs} source requirements mapped across Proposal Objectives and PRD FRs/NFRs.")
    state_lines.append(f"  - Status counts: {status_counts.get('IMPLEMENTED_AND_VERIFIED', 0)} Implemented & Verified, {status_counts.get('IMPLEMENTED_NOT_LIVE_VALIDATED', 0)} Implemented Not Live-Validated, {status_counts.get('DESIGN_ONLY', 0)} Design-Only, {status_counts.get('NOT_IMPLEMENTED', 0)} Not Implemented, {status_counts.get('DEFERRED_BY_RESEARCH_GOVERNANCE', 0)} Deferred.")
    state_lines.append(f"  - Mandatory before demo: {mandatory_demo_count} | Mandatory before paper: {mandatory_paper_count} | Scientific scope: {scientific_count} | Demo scope: {capstone_demo_count}.")
    state_lines.append("  - Overclaim corrections: SM-01 NOT_MET_AS_WRITTEN at primary q=.01; exact CVE/CVSS NOT_IMPLEMENTED; original weighted risk formula NOT_IMPLEMENTED_AS_WRITTEN; PRD-NFR-SCALE device-count scaling NOT_TESTED; RQ2 REDIRECT not evaluated as primary action; live 115-feature extraction NOT_IMPLEMENTED.")
    state_lines.append("  - Survey requirement: SURVEY_NOT_REQUIRED_BY_SOURCES recorded as audit finding.")
    state_lines.append("  - Phase B5 status: B5_UNAUTHORIZED (Awaiting human acceptance).")
    state_lines.append("")
    state_lines.append("## Pending Todos")
    state_lines.append("")
    state_lines.append("- Human review and acceptance of Phase B4 corrective audit.")
    state_lines.append("- Human authorization to initiate Phase B5 (Live Ingestion & Device Discovery).")
    state_lines.append("")
    state_lines.append("## Blockers/Concerns")
    state_lines.append("")
    state_lines.append("- [Physical Jetson] Physical hardware validation remains DEFERRED_HARDWARE_UNAVAILABLE. Live demo will execute on verified x86 host.")
    state_lines.append("- [115-Feature Extractor] Live demo requires real-time FlowBuilder adapter in Phase B6 to bridge live packets to model input dimensions.")
    state_lines.append("")
    state_lines.append("## Deferred Items")
    state_lines.append("")
    state_lines.append("| Category | Item | Status | Deferred At |")
    state_lines.append("|---|---|---|---|")
    state_lines.append("| Hardware validation | Physical NVIDIA Jetson Nano hardware resource benchmarking | DEFERRED_HARDWARE_UNAVAILABLE | 2026-08-17 |")
    state_lines.append("| Research | RQ3 (Self-learning / adaptation) | DEFERRED | 2026-08-15 |")
    state_lines.append("| Productization | Dashboard/cloud/SIEM/mobile/IAM, Kubernetes, and production VLAN orchestration | v2 | 2026-08-14 |")
    state_lines.append("| Research extension | Broad transfer claims, production-grade CVE attribution, and large-scale residential deployment | v2 | 2026-08-14 |")
    state_md_path.write_text("\n".join(state_lines), encoding="utf-8")
    print(f"Generated {state_md_path}")

    print("\n--- RECONCILED DYNAMIC SUMMARY COUNTS ---")
    print(f"Total Source Requirements Audited: {total_reqs}")
    print(f"Status Breakdown: {status_counts}")
    print(f"Classification Breakdown: {class_counts}")
    print(f"Success Metric Breakdown: {metric_status_counts}")
    print(f"Mandatory Before Live Demo: {mandatory_demo_count}")
    print(f"Mandatory Before Final Paper: {mandatory_paper_count}")
    print(f"Scientific Requirement Count: {scientific_count}")
    print(f"Capstone Demo Requirement Count: {capstone_demo_count}")

if __name__ == "__main__":
    generate_traceability_matrix_artifacts()
