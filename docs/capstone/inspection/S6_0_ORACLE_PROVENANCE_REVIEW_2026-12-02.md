# S6-0 — N-BaIoT packet-to-115 source provenance and oracle review

**Date recorded:** 2026-12-02
**Engineering milestone:** `S6_0_ORACLE_RESEARCH_REVIEWED`
**Canonical live inference gate:** `S6_CANONICAL_ADAPTER_ACCEPTED = NO`; `B6_B2_LIVE_INFERENCE_ACCEPTED = NOT_AUTHORIZED`; `S7_LIVE_PIPELINE_ACCEPTED = NO`.

## Evidence provenance and scope

The owner supplied a 89-line read-only Codex Task A report (no local commit, no code changes, no artifacts produced). Local laptop branch at review: `fix/b5-capture-lifecycle` `cdbb1d4a6c33d9fac6519f20bd3377c5f4b1f0a8`, 16 protected manuscript modifications. Assistant independently re-opened primary GitHub sources at pinned commits and confirmed the key H/radius/std/order claims; no source generator was executed and no vector-parity experiments were run. This document records review of Task A, **not** a new science or B6-B2 authorization decision.

## Verified observations

- Frozen UCI N-BaIoT schema requires **115** ordered `float64` columns: `MI_dir` 15, `H` 15, `HH` 35, `HH_jit` 15, `HpHp` 35.
- Public Kitsune `AfterImage/netStat.py` at foundation commit `1d1a97dac53f9f9e5412d4a550cdcf0c118cfd42` comments out the `H` update path; `netStat.py` at `f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0` does too. Both concatenate `MIstat, HHstat, HHstat_jit, HpHpstat` into **100 native features**. Neither establishes the specific N-BaIoT dataset generator.
- Historical Cython `AfterImage/AfterImage.pyx` at `1d1a97d` computes radius using `sqrt(var_src + var_dst)`, whereas pinned `AfterImage.py` at `28a654b5813936380d264c0934136efda672174a` uses `sqrt(var_src**2 + var_dst**2)`.
- Both Cython 2018 and Python 2020 `allstats_1D` return **variance** as the third statistic while the header labels that position `std`; exact original N-BaIoT 10 `HH/HpHp_*_std` semantics remain unverified.
- Both pinned versions' 2D `get_stats2()` return `[radius, magnitude, covariance, pcc]`, whereas frozen UCI schema orders `magnitude` before `radius`. A numeric vector must be mapped explicitly by verified source semantics, not blindly trusted by positional length.
- The pinned `netStat` shares `HT_H` between H and HH updates; simply uncommenting H may produce a double state update without independent ordering proof.
- `PacketParser.parse()` records current processing timestamp, while the PCAP replay path preserves packet `packet.time` capture event timestamp; time-decayed statistics and jitter require capture-event semantics. Frame length, non-IP handling and protocol key conversion also require explicit independent validation.
- `research/compatibility/b6a-115-feature-compatibility-matrix.json` 115 rows count **90 verified against reference / 15 inferred / 10 unresolved**, but `b6a-115-feature-compatibility-lock.md` narrative lists **70/35/10**; the latter is not reconstructible even from its own grouping. This contradiction must be reconciled in a separately versioned human-reviewed amendment, not silently edited.

## Primary source pointers

- <https://github.com/ymirsky/Kitsune-py/blob/1d1a97dac53f9f9e5412d4a550cdcf0c118cfd42/AfterImage/netStat.py>
- <https://github.com/ymirsky/Kitsune-py/blob/1d1a97dac53f9f9e5412d4a550cdcf0c118cfd42/AfterImage/AfterImage.pyx>
- <https://github.com/ymirsky/Kitsune-py/blob/f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0/netStat.py>
- <https://github.com/ymirsky/Kitsune-py/blob/28a654b5813936380d264c0934136efda672174a/AfterImage.py>
- <https://archive.ics.uci.edu/ml/machine-learning-databases/00442/N_BaIoT_dataset_description_v1.txt>
- <https://arxiv.org/pdf/1805.03409>

**Caveat:** UCI description and paper establish feature families, but not a provenance-bound original PCAP → per-packet 115-vector execution trace. External source identity is unverified; no inference is made from chronological proximity of public commits.

## Exact original Codex report outcome

The 89-line source report records `S6-0 decision: NO-GO for a canonical packet-to-115 adapter and frozen-model scoring`. It suggests two distinct scientific paths:

1. Canonical 2018-generator provenance path: locate an independently authenticated executable or matched PCAP + warm-up state + 115-vector trace; then predeclare comparisons.
2. **Reference-only study:** use a pinned, unmodified Kitsune version's native **100** outputs as a separate oracle, with immutable PCAP matrix and tested parser/time/order behavior. H restoration, radii and mapping variants must be separately versioned. **No frozen model scores** from such vectors without an explicit valid model compatibility decision.

The report proposes `rtol=1e-12`, `atol=1e-12` as *initial candidate* tolerances (from B6-B1 primitive parity); packet-vector tolerances require human predeclaration before evaluation. Coverage proposed: ICMP, ARP, TCP, UDP, IPv6, non-IP, length, reordered/repeated timestamps, multiple devices, warm-up, state-capacity and malformed inputs.

## Decisions / what remains authorized

- `S6_0_ORACLE_RESEARCH_REVIEWED`: **complete as a read-only source investigation**, not a full S6 gate.
- `S6_CANONICAL_ADAPTER_ACCEPTED`: **NO GO** on presently available evidence.
- `S7_LIVE_PIPELINE_ACCEPTED`: **NOT AUTHORIZED** without S6 full parity and device-model binding. A source-labelled demonstration scaffold without model scores is allowable engineering work.
- `S8_0_SAFE_EXECUTOR_DESIGN_AND_ROOTLESS_TESTS`: **INDEPENDENT NEXT ENGINEERING TASK**; build a disabled-by-default safe namespace-only action executor with no host or lab firewall modifications during development. Actual kernel-rule execution and autonomous policy coupling require their own R3 safety gate.

**No model artifact, frozen metric, threshold, research result, dataset, governance gate or manuscript content was changed.** Historical S1–S4 evidence unaffected. Next Codex task: S8-0 executor implementation/test on safely isolated worktree, before any R3 lab actuation.
