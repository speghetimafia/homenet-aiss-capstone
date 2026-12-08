# S8-0 — Fake-only namespace action executor engineering review

**Recorded:** 2026-12-02  
**Observed user/Codex commit:** `b87ef87adffe45d4193ef2dbacf17b7fef0ddd8f`, branch `fix/s8-lab-executor`  
**Reviewed source:** GitHub independent read of `network_actions.py`, `executor/__init__.py`, `test_network_actions.py` at the branch tip; exactly three files changed.  
**Integration:** PR #2 verified mergeable and merged into `main`, merge commit `894028c57472940b1ff5e7235e422f3d87c88d53`.  
**Engineering status:** **`S8_0_FAKE_EXECUTOR_ENGINEERING_ACCEPTED`** within explicitly fake-backend scope.  
**Actual firewall execution:** **NOT IMPLEMENTED, NOT AUTHORIZED, NOT ACCEPTED**.

## Code-supported facts

- `NetworkActionExecutor` defaults to `mode="DRY_RUN"`; returns `PROPOSED` / `NO_SIDE_EFFECT` with no backend call.
- `LAB_EXECUTE` is **only a modeled mode**, and `_environment()` enforces `type(self.backend) is FakeCommandBackend`; production backend injection is intentionally rejected. Every modeled verification receipt labels `FAKE_BACKEND_ONLY`.
- `ActionRequest` must identify `hn-aiss-receiver`, `ha-r0`, source `10.250.42.10`, destination `10.250.42.20`, protocol `icmp-echo-request`, and an exact action ID with integer TTL 1–300 seconds.
- `Authorization` validates request equality, approved flag, aware/unexpired timestamps and expected fake namespace inode; environment identity also must differ from a declared host inode. **These are simulated test assertions and NOT secure authorizations or runtime namespace-fd pinning**.
- `FakeLedger` provides in-process lock and idempotent action history; `FakeCommandBackend` stores fake owned objects in dictionaries; fake expiry tick and recovery are only in-process models.
- For fake failures and partial applies, cleanup rejects foreign owners, preserves cleanup failures, and produces `FAILED` receipts. Rootless tests exercise expiry, reentry, foreign replacement, namespace mismatch and serialized duplicates.
- `src/homenet_aiss/service/action_simulator.py` and public service API were unmodified. Existing `SIMULATED_OFFLINE` receipts retain their original meaning.

## Operator-reported tests (NOT independently executed by assistant)

```bash
PYTHONPATH=src HOMENET_AISS_RESOURCE_ROOT=/home/user/Documents/homenet-aiss \
  /home/user/Documents/homenet-aiss/.venv/bin/python -m pytest -q \
  tests/test_network_actions.py tests/test_action_simulator.py \
  tests/test_service_and_api.py tests/test_web_console.py \
  tests/test_live_ingestion.py tests/test_pcap_replay.py
```

Reported outcome: **115 passed** with **6,057 dependency deprecation warnings**. Tests use only rootless fake backend and do not establish actual kernel-rule semantics or crash recovery. GitHub reported no CI statuses/workflow runs at review.

## Incomplete security properties (S8-1 blockers)

1. **No production kernel driver**: must pin namespace descriptor/inode, identify exact executable/tool/privileges, restrict to receiver INPUT and exact sender/receiver/ICMP echo-request; no host-namespace fallback or foreign-rule modifications.
2. **No independent, crash-safe expiry**: in-process fake tick/ledger cannot survive controller crash. Before apply, a durable intent/owner journal plus separately running, independently verified rollback worker is required. Prefer an independently tested kernel-level finite-lifetime match/set as additional fail-open safety where supported, but it is not a substitute for cleanup verification.
3. **No cross-process atomic ownership**: real implementation must prevent races among invocations and protect against namespace replacement, foreign rules, and concurrent conflicting actions.
4. **No operator-ready emergency runbook**: must contain exact pre-approved owned rule identity, safe manual removal, and verification of full teardown after failed/expired actions.
5. **No observed actual network containment**: before/during/after reachability, counters, host network snapshots and cleanup still absent. No inference-to-enforcement coupling.

## Next task: S8-1 design/implementation with no privileged execution

Implement **separate, disabled-by-default** lab kernel driver and out-of-process recovery design only after inspecting repository architecture. Rootless tests must use fake process/netns/command adapters. Do **not** retrofit `FakeCommandBackend` into a privileged driver, or weaken its exact-type guard, because S8-0 must remain a permanently safe teaching/simulation interface.

Required outputs for next human review:
- Threat model and selected Linux nftables/namespace backend with exact host/netns identity safety guarantees and explicit remaining TOCTOU risks.
- Durable action intent journal, unique owner, TTL semantics, cross-process lock, independently operating rollback worker and state transition recovery.
- Bounded strict action policy and zero host-side fallback.
- Command argument arrays / least privilege; no arbitrary shell execution. No real network commands in automated tests.
- Independent manual emergency plan **before** live actuation. Test expected before/blocked/after reachability on receiver INPUT only.
- New rootless tests covering crash-before-apply, crash-after-apply, watchdog crash, retry, expiry, stale namespace, foreign object, duplicate action, journal corruption, interrupted rollback, and no host effects.
- Provenance: exact SHA, kernel/nft version used for planning, config hashes, and test output. No real enforcement acceptance without separate rule-specific R3 review and operator authorization.

**Safety restriction:** A report that S8-0 tests are green cannot be used to claim `NETWORK_ENFORCEMENT_ACCEPTED`; the command backend does not exist. Original 16 manuscript edits remain protected. S6 canonical 115-vector and S7 live IF/AE are independently blocked by the S5 research gate.
