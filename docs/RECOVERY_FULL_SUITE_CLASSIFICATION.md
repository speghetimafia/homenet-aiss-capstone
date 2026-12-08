# Full-suite classification at recovery baseline

Command: `PYTHONPATH=src .venv/bin/pytest -q` from commit
`d0e2ab97949d4ac9974c74209bdb69049d325255`.

Result: **329 passed, 33 failed**, exit 1. No failures were skipped or weakened.
The failures are deterministic missing-input failures in research-only tests;
the supported Danmini seed-42 offline demo has its own passing acceptance suite.

## A. ARM64 portability fixture unavailable (3)

Exact evidence: `AssertionError: portability_fixture_100.npz is_file() == False`
or `ArtifactIntegrityError: PREFLIGHT_FAIL: Portability Fixture missing at
research/workloads/arm64-portability/portability_fixture_100.npz`.

* `tests/test_arm64_portability.py::test_portability_fixture_determinism_and_sha`
* `tests/test_arm64_portability.py::test_formal_preflight_audit_success_and_schema`
* `tests/test_arm64_portability.py::test_container_validator_requires_valid_handoff_in_formal_mode`

Dependency: the ignored `portability_fixture_100.npz` (and, after that check,
the recorded host handoff for the formal branch).

## B. Complete frozen Track-A artifact set unavailable (4)

Exact evidence: `ArtifactIntegrityError: Frozen AE checkpoint missing for seed
1337` at `.../raw/Danmini_Doorbell/ae_AE-115-64-32-64-115_seed_1337.pt`.

* `tests/test_rq2_detector_adapter.py::test_real_artifact_loading_danmini_all_5_seeds`
* `tests/test_rq2_end_to_end_verification.py::test_all_artifact_sets_and_five_seeds_loadable`
* `tests/test_rq2_row_evaluator.py::test_development_preflight_benign_validation_slice`
* `tests/test_rq2_runner_dev_mode.py::test_all_five_seeds_and_context_signal_reuse`

The related final-evaluation check fails at the same manifest walk with
`ArtifactIntegrityError: AE checkpoint mismatch ... seed 1337`:

* `tests/test_final_evaluation_runner.py::test_freeze_manifest_loads_and_verifies_all_phase1b_artifacts`

Dependency: all nine governed devices, each with preprocessor, IF and five AE
checkpoint files. This checkout provisions only the three Danmini seed-42 demo
files listed in `RECOVERY_ARTIFACT_REQUIREMENTS.md`.

## C. RQ1 workload bundle unavailable (18)

Exact evidence: `WorkloadIntegrityError: Missing workload fixture file for
Danmini_Doorbell`, usually for
`research/workloads/rq1-resource/workload_raw_Danmini_Doorbell.npz`;
the tamper-content test consequently reports the same missing-file error
instead of reaching its intended mutation assertion.

* `tests/test_resource_benchmark.py::test_workload_generator_validate_workload_dual_semantic_and_file_verification`
* `tests/test_resource_benchmark.py::test_workload_generator_detects_corrupted_file_bytes`
* `tests/test_resource_benchmark.py::test_workload_generator_detects_tampered_array_content`
* `tests/test_resource_benchmark.py::test_runner_permits_smoke_mode_on_development_host`
* `tests/test_resource_benchmark.py::test_runner_blocks_formal_jetson_mode_on_development_host`
* `tests/test_resource_benchmark.py::test_runner_blocks_existing_formal_attempt_directory`
* `tests/test_resource_benchmark.py::test_runner_workload_validation_mode`
* `tests/test_resource_benchmark.py::test_development_smoke_benchmark_execution`
* `tests/test_resource_benchmark.py::test_unauthorized_formal_rejection_when_fingerprint_not_authorized`
* `tests/test_resource_benchmark.py::test_formal_guards_pass_with_live_authorized_fingerprint`
* `tests/test_resource_benchmark.py::test_formal_guards_fail_on_fingerprint_sha_mismatch`
* `tests/test_resource_benchmark.py::test_formal_guards_fail_on_cpu_model_or_core_mismatches`
* `tests/test_resource_benchmark.py::test_formal_guards_fail_on_package_version_mismatch`
* `tests/test_resource_benchmark.py::test_formal_guards_fail_on_venv_prefix_mismatch`
* `tests/test_resource_benchmark.py::test_formal_guards_fail_on_thread_pool_violation`
* `tests/test_resource_benchmark.py::test_formal_development_host_guards_reject_wrong_architecture`
* `tests/test_resource_benchmark.py::test_formal_development_host_guards_reject_dirty_git`
* `tests/test_resource_benchmark.py::test_formal_development_host_benchmark_execution_retains_5_ae_seeds_and_outputs`

The independent semantic-hash test fails one layer later with
`FileNotFoundError: Preprocessor artifact not found` for
`.../raw/Ecobee_Thermostat/preprocessor.joblib`:

* `tests/test_resource_benchmark.py::test_explicit_little_endian_semantic_hash_two_generation_reproducibility`

Dependencies: all 18 raw/preprocessed NPZ files named by
`research/workloads/rq1-resource/workload-manifest.json`, plus all governed
device preprocessors/models for the benchmark paths.

## D. RQ4 all-device/preflight bundle unavailable (6)

Exact evidence: `ArtifactIntegrityError: Required artifact file missing` for
`.../raw/Ecobee_Thermostat/preprocessor.joblib`:

* `tests/test_rq4_primary_runner.py::test_evaluator_reuse_and_device_load_events`
* `tests/test_rq4_primary_runner.py::test_runtime_readiness_precheck_function`

Exact evidence for the remaining four is
`FileNotFoundError: Missing workload file` or `Workload file missing` for
`research/workloads/rq1-resource/workload_raw_Danmini_Doorbell.npz`:

* `tests/test_rq4_primary_runner.py::test_preflight_verification_report_generation`
* `tests/test_rq4_primary_runner.py::test_verify_execution_inputs_pass`

The all-device inventory/parity checks fail with the same missing Danmini
workload input:

* `tests/test_rq4_primary_runner.py::test_9_devices_enumeration_and_workload_counts`
* `tests/test_rq4_primary_runner.py::test_s4_decision_parity_across_all_9_devices`

Dependency:
the complete nine-device artifact set, all RQ1 workload files, and the
committed `research/preflight/rq4-primary/preflight_002` bundle.

## Interpretation

These are unavailable evidence inputs, not acceptable reasons to alter research
tests or claim a full-repository release. Restore them from approved archives,
then rerun the exact suite. The offline release gate is therefore split into
installation readiness and supported-demo functionality, while research bundle
readiness remains blocked.
