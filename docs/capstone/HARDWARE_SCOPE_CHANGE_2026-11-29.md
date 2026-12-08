# HomeNet-AiSS — Hardware and deployment scope decision

**Decision date:** 2026-11-29  
**Decision source:** Project owner's explicit instruction in the capstone conversation  
**Status:** ACTIVE ENGINEERING SCOPE CHANGE; NOT A SCIENTIFIC RESEARCH-GATE APPROVAL

## Observed vs reported

- **Owner report:** The available NVIDIA Jetson Nano is faulty and will not be used for this capstone's further implementation, demonstration or validation.
- **Not independently established:** The exact hardware fault, repairability, board revision or boot diagnostics. Do not invent a hardware root cause.
- **Verified repository baseline:** DRY_RUN_CORE_ACCEPTED on Linux x86_64 at commit c1b7e7946edbace20c99705935edbeec8de37486, with recorded regression, browser and wheel evidence.

## Decision

**Required target host:** the existing Linux x86_64 laptop only. First prefer owned Linux network namespaces and veth/virtual isolated bridge under a deliberate lab topology, with no default Internet uplink. All observation, replay, detector inference, decision, dashboard and optional independently authorized testbed components remain on the same laptop. An external laptop, IoT stick or Nano is optional and **not part of the acceptance prerequisites**.

**No Nano work:** no board bring-up, JetPack install, Nano deployment, Nano resource benchmarking or claims about physical ARM GPU performance as part of the active engineering sprint.

## Conflict with earlier sources — explicitly recorded

- Original proposal, architecture_fixed.md, HomeNet_AiSS_Research_Roadmap_Context.md, and the historical .planning/ROADMAP.md Phase 6 target a Jetson/edge board. **Those are historical source commitments.**
- The user's present hardware decision changes which experiments are feasible, not what the original proposal said. Do not silently edit away the original intent.
- A laptop-hosted, network-isolated capstone can support end-to-end **x86 controlled-testbed** claims, but not claims that the system has been physically validated on the Jetson Nano or that it meets ARM edge resource constraints.
- If RQ4/H5 or manuscript contributions are subsequently revised from edge-platform feasibility to laptop-only controlled-testbed feasibility, require a separate explicit research methodology amendment with rationale, affected hypotheses, experiment matrix, controls, limitations and claim impacts. Until then, existing RQ1/RQ2/RQ4 findings remain frozen and a hardware-scope limitation is disclosed.
- ARM64 portability results from prior emulation remain exactly what they were; do not reclassify as physical Nano evidence.

## Unchanged controls

B6-B2 requires independent feature-semantic/oracle authorization. Synthetic OOD generation requires its own review. Actual network enforcement requires an isolated action/rollback safety gate. RQ3 stays deferred. Do not use ATTACK_FINAL_TEST to select demo scenarios, retrain benign models on hostile evidence, treat IF/AE agreement as calibrated confidence, or equate firewall DROP with VLAN isolation.

## Engineering accept/reject

This decision authorizes **documentation and planning changes**. It does not authorize running privileged network commands, building the B6-B2 adapter, synthetic OOD inference, attack generation or real containment. Host inspection and then lab changes will be scoped and reviewed one step at a time.

**Execution detail:** docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md.  
**Checkpoint status:** docs/capstone/STATUS_REPORT_2026-11-29.md.
