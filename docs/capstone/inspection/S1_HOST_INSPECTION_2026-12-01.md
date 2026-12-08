# S1 — Host and repository baseline inspection

**Observed by:** Project owner, pasted terminal output
**Recorded:** 2026-12-01
**Gate:** S1 LAPTOP_AND_OFFLINE_PREFLIGHT = **PARTIAL / NOT ACCEPTED**
**Mode:** Read-only R0. No code, host network, model artifact, experiment or firewall modifications are implied.
**Repository remote at review:** `main` = `484f456219fad96915741ba47f749063b9e0cdfb` at time of this documentation update's parent; **local laptop HEAD not established**.

## Observations from the operator's pasted output (sanitized)

| Check | Observed | Interpretation / caveat |
|---|---|---|
| OS | Archcraft, Linux `7.3.6-arch1-1`, `x86_64` | Laptop is Linux x86_64; specific lab prerequisites not yet confirmed |
| User privileges | `id -u` -> `1000` | Executing as non-root; privileged network operations need separate operator approval |
| Network tooling | `command -v ip` -> `/usr/bin/ip` | `iproute2` command available |
| Loopback | `lo` up | Normal host loopback |
| Wired NIC | `eno1` down / no carrier | Present; do not modify it |
| Virtual networks | `virbr0` and `docker0` show DOWN/no-carrier state | Existing virtual infrastructure; do not assume unused or remove/reconfigure it |
| Primary uplink | `wlan0` UP, default IPv4 route through WLAN | Physical network is active, must remain excluded from lab |
| VPN/tunnel | `CloudflareWARP` interface present, UP | Policy routing/IPv6/forwarding still unknown; must investigate read-only |
| Named network namespaces | `ip netns list` produced no entries | No **named** namespaces listed; does not rule out unnamed namespaces |
| Git worktree | Exactly 16 tracked modified manuscript-related files shown | Pre-existing uncommitted manuscript changes; preserve untouched |
| Git HEAD | `git log -1` value was not present in pasted output | Must inspect with `git rev-parse HEAD`; do not assume local HEAD matches remote |

Raw local MAC addresses, interface identifiers tied to physical hardware, gateway address and local private IP are **intentionally not committed** to the public repository. The interface names and redacted route roles are sufficient for this checkpoint.

## Hypotheses and unknowns

- **H-S1-01 (unverified):** Linux routing policy and active WARP configuration may alter how traffic reaches the physical uplink. A single `ip route show default` cannot prove lab isolation.
- **H-S1-02 (unverified):** Existing Docker/libvirt virtual bridges may have forwarding/firewall rules or addresses independent of link carrier state.
- **H-S1-03 (unverified):** The user's current checkout may lag behind origin/main documentation commits. Dirty manuscript files must not be overwritten.
- **Unknown:** IPv4/IPv6 policy rules and all routing tables, host forwarding sysctls, exact local Git SHA, namespace permissions, free disk/RAM, trusted artifact/model preflight, accepted offline launcher replay.
- **Prohibited inference:** No laboratory isolation, controlled live capture, full-vector extraction or actual network enforcement has been verified.

## Next bounded inspection — S1 inspection 2 (R0 only)

Run from the repository in a non-root terminal; output may include private route IPs and policy-routing configuration, so redact those before sharing publicly. **Do not run `sudo`, `ip link add`, `ip netns add`, `iptables`, `nft` or modify WARP/Docker/libvirt.**

```bash
cd /home/user/Documents/homenet-aiss || exit 1
echo '========== LOCAL GIT HEAD =========='
git rev-parse --verify HEAD
git branch --show-current

echo '========== IPv4 POLICY RULES =========='
ip -4 rule show
echo '========== IPv6 POLICY RULES =========='
ip -6 rule show

echo '========== IPv4 ALL ROUTE TABLES =========='
ip -4 route show table all
echo '========== IPv6 ALL ROUTE TABLES =========='
ip -6 route show table all

echo '========== FORWARDING SETTINGS =========='
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
```

**Why these commands:** confirm the exact checked-out commit; enumerate policy-routing tables that default-route output omits; determine whether Linux forwarding is enabled. The healthy pre-lab result is *interpretable host state*, not necessarily `ip_forward=0`: VPNs/virtualization may validly change host routing. We are only mapping it now, not changing it. If any command errors, preserve stderr and stop before dependent conclusions. No rollback is required for read-only commands.

**Gate decision:** remain S1 PARTIAL until this evidence is reviewed and further runtime/offline preflight checks pass. No S2 namespace creation yet.

---

## S1 inspection 2 — Git revision, policy routing and kernel forwarding (2026-12-01)

**Source:** Operator-pasted output from the exact read-only block above; 359 lines (large WARP route tables). This is a derived, privacy-sanitized summary rather than raw log preservation in this public repository.

**S1 gate verdict:** **PARTIAL / NOT ACCEPTED**. Inspection 2 is complete; offline preflight, resource validation and lab isolation are not established.

### Facts directly observed

| Field | Observation | Consequence |
|---|---|---|
| Local repository revision | `c1b7e7946edbace20c99705935edbeec8de37486`, branch `main` | Local checkout is behind the documentation-only remote `main` at `2a02cc319ddd39a0a09929407cc191f3e885f7ea` at the time of this checkpoint. No update or merge was attempted. |
| IPv4 policy rule | Priority 32765: `not fwmark 0x100cf lookup 65743`; then main at 32766, default at 32767 | Unmarked route lookup may use WARP table 65743 before the main table. A matching mark excludes that policy rule; outcome still depends on remaining routes/rules. |
| IPv6 policy rule | Same WARP rule at priority 32765, then main at 32766 | IPv6 policy routing also requires isolation review. No IPv6 default rule at 32767 was shown. |
| WARP table 65743 | Very large sets of IPv4 and IPv6 prefixes direct to `CloudflareWARP` | Tunnel/policy routing is nontrivial. No packet flow or connectivity was tested. |
| IPv4 main table | Physical WLAN default route; Docker `docker0` and libvirt `virbr0` private connected routes (reported linkdown) | WLAN is the active physical uplink; do not attach the lab to these existing interfaces. |
| IPv6 main table | WLAN link-local and several private ULA/RA routes; WARP tunnel route prefixes in table 65743 | Private IPv6 routing also exists. The route list alone does not prove any forward/escape path from a proposed namespace. |
| IPv4 forwarding | `net.ipv4.ip_forward = 1` | **Safety-relevant:** host is able to forward IPv4 when route, firewall and connectivity permit. No isolated bridge/veth should be placed in the host namespace until design and enforcement are reviewed. |
| IPv6 forwarding | `net.ipv6.conf.all.forwarding = 0` | General IPv6 forwarding disabled at the observed setting; not by itself proof of laboratory isolation. |

### Interpretation and hypotheses

- **Observed:** WARP intercepts broad route ranges through table 65743; a policy mark exempts matching traffic. **Unknown:** effective route for particular flows, source/mask interactions, per-interface firewall policies and forwarding conditions.
- **Observed:** IPv4 forwarding enabled. **Not established:** packet forwarding from hypothetical future lab namespaces into Wi-Fi/WARP. Never infer isolation simply because Docker/libvirt links show DOWN.
- **Observed:** local HEAD is the accepted offline sprint `c1b7e794`. The two newer commits at checkpoint are documentation only, but **dirty manuscript changes are still treated as protected** based on inspection 1; current worktree changes were not rechecked during inspection 2.
- **Design implication for S2 (not authorized yet):** Prefer a fully disconnected pair of veth endpoints **entirely inside two new namespaces**, with no host endpoint or bridge/NAT/physical uplink, subject to a separately reviewed topology and reversible privileged setup. No network namespace was created in S1.

### Next bounded read-only inspection — S1 inspection 3

Purpose: determine the **effective selected egress interfaces** for ordinary versus WARP-exempt route lookups without transmitting packets, recheck current worktree safety, and inventory a few network-namespace/capture tools.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

echo "========== WORKTREE STATUS =========="
git status --short

echo "========== UNMARKED IPv4 ROUTE LOOKUP (NO PACKETS) =========="
ip -4 route get 1.1.1.1

echo "========== MARKED IPv4 ROUTE LOOKUP (NO PACKETS) =========="
ip -4 route get 1.1.1.1 mark 0x100cf

echo "========== UNMARKED IPv6 ROUTE LOOKUP (NO PACKETS) =========="
ip -6 route get 2606:4700:4700::1111

echo "========== NAMESPACE / CAPTURE UTILITIES =========="
for tool in unshare nsenter tcpdump ping; do
    command -v "$tool" || echo "$tool: NOT FOUND"
done
```

**Why:** `ip route get` performs kernel route selection for the specified destination but sends no actual packets; comparison of marked/unmarked cases helps confirm WARP routing selection. The address targets are public resolvable addresses used only as lookup keys, not contacted. Tool lookup tests presence only, not namespace privileges or packet-capture functionality. `git status` helps establish that the protected manuscript edits remain intact and no unintended source changes exist.

**Expected:** Command outputs are observable; route lookup may legitimately fail for IPv6 or marked paths, and failures must be retained rather than replaced with guessed routes. Redact any `src`, `via`, or user identifying details before sharing; leave route interface names and rule/mark details. **No sudo, no network mutation, no capture, no rollback.** Do not run a `git pull`/reset while manuscript changes exist without a separate clean-update plan.

**Stop condition:** S1 remains PARTIAL after this inspection until package/runtime, model artifact preflight and offline acceptance are reverified. No S2 topology construction or B6-B2 execution.

---

## S1 inspection 3 — Effective route lookups and utility presence (2026-12-01)

**Source:** Operator-pasted read-only terminal output. This is a sanitized engineering observation summary; private src/gateway/IPv6 addresses and original MACs are omitted from Git.

**Gate verdict:** Inspection 3 PASSED for its stated observation goal; **overall S1 remains PARTIAL / NOT ACCEPTED**.

### Observed facts

- `git status --short`: the same **16 tracked manuscript/Overleaf/research-draft modifications** remain. No other tracked modified paths appeared in the output. The command did not display an updated Git HEAD; the last explicitly verified local HEAD was `c1b7e7946edbace20c99705935edbeec8de37486`.
- `ip -4 route get 1.1.1.1`: selected `CloudflareWARP` via policy table `65743` for an ordinary, unmarked IPv4 lookup.
- `ip -4 route get 1.1.1.1 mark 0x100cf`: selected `wlan0` through the physical-network gateway for the marked IPv4 lookup. This confirms a **route-selection difference for that lookup only**, not all possible packets or mark handling.
- `ip -6 route get 2606:4700:4700::1111`: selected `CloudflareWARP` via table `65743` for an unmarked IPv6 lookup.
- Tools `unshare`, `nsenter`, `tcpdump`, and `ping` are installed at `/usr/bin/`. Their presence does not establish namespace creation permission or capture authorization.
- Inspection 2 found `net.ipv4.ip_forward = 1` and `net.ipv6.conf.all.forwarding = 0`. These values were **not repeated** in inspection 3.

### Technical inference and boundaries

Policy table 65743 materially affects host routing. On the inspected destinations, unmarked IPv4/IPv6 use WARP whereas matching marked IPv4 uses WLAN. Consequently an isolated virtual-lab topology must avoid any bridge, veth endpoint, NAT, or route into the host/WARP/WLAN. Prefer both ends of a private veth pair in separate lab namespaces when S2 is reviewed and authorized. Do not modify `wlan0`, `CloudflareWARP`, `docker0`, `virbr0`, host forwarding sysctls, or host firewall as a workaround.

**Not established:** successful creation of netns, firewall behavior, effective packet forwarding, complete isolation, runtime preflight, model artifacts, or live model inference. Route lookup is read-only and transmitted no packets.

### Next bounded inspection — S1 inspection 4 (R0: environment and artifact presence only)

Purpose: inspect host compute capacity, Python/runtime package versions, offline fixture and artifact locations **without running models or writing files**.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

echo "========== PYTHON RUNTIMES =========="
command -v python3
python3 --version
if [ -x .venv/bin/python ]; then
    .venv/bin/python --version
else
    echo "Project .venv/bin/python: MISSING"
fi

echo "========== INSTALLED PROJECT PACKAGE METADATA =========="
if [ -x .venv/bin/python ]; then
    .venv/bin/python - <<'PY'
from importlib.metadata import PackageNotFoundError, version
for name in ("homenet-aiss", "scikit-learn", "torch", "numpy", "pandas", "fastapi", "scapy"):
    try:
        print(f"{name}: {version(name)}")
    except PackageNotFoundError:
        print(f"{name}: NOT INSTALLED")
PY
fi

echo "========== MEMORY AND STORAGE =========="
free -h
df -h .

echo "========== TRUSTED RESOURCE PRESENCE (NO MODEL LOADING) =========="
for p in research/contracts/track-a-freeze-manifest.json fixtures/demo/danmini_validation_sample_10.csv; do
    if [ -f "$p" ]; then echo "PRESENT: $p"; else echo "MISSING: $p"; fi
done
if [ -d experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001 ]; then
    echo "Track A artifact directory: PRESENT"
else
    echo "Track A artifact directory: MISSING"
fi
```

**Why/healthy result:** Identify a working Python interpreter and separately inspect the project's venv and dependency versions; available RAM/disk; presence of tracked contracts, fixture and external frozen artifact directory. Python package metadata is read without importing the models. Fixture or artifact absence is a preflight blocker, not permission to train replacements. Versions may differ from the accepted x86 test run and require further controlled verification.

**Failure meaning:** Missing `.venv`, missing resources, or package mismatches will guide a separate, carefully scoped remediation. No mutation is authorized here. The block does not verify model bytes/hashes, serialization compatibility or actual successful inference.

**Next step after operator output:** Review and determine whether an R1 accepted `homenet-aiss-panel --check-only` preflight is safe. Do not run it yet. Overall S1 still PARTIAL. No S2 or B6-B2 work.

---

## S1 inspection 4 — Laptop runtime, capacity, resources present (2026-12-01)

**Source:** Operator-pasted read-only terminal output. **Inspection 4 verdict: PASS for presence/version/capacity observations; overall S1 PARTIAL / NOT ACCEPTED.**

### Observed facts

| Check | Result | Interpretation |
|---|---|---|
| System and project Python | `/usr/bin/python3`, `3.14.10` for both system and `.venv/bin/python` | Expected project interpreter version appears available |
| Project metadata | `homenet-aiss 0.1.0` | Installed package metadata present; not an import/inference check |
| scikit-learn | `1.9.0` | Matches the version required by the accepted panel launcher |
| torch | `2.13.0` | Installed; inference and backend have not been exercised in this inspection |
| numpy, pandas | `2.5.2`, `3.0.5` | Installed |
| FastAPI, Scapy | `0.141.1`, `2.7.0` | Installed |
| Physical memory | 14 GiB total; 9.0 GiB used; 450 MiB free; **6.0 GiB available** | Linux available memory includes reclaimable capacity; exact runtime headroom not yet measured |
| Swap | 7.5 GiB total, **4.8 GiB used** | Existing swap occupancy suggests potential prior/current pressure, but swap usage alone does not establish swapping activity or failure |
| Disk | 276 GiB filesystem, **87 GiB free**, 67% used | Appears sufficient for initial engineering evidence; no quota/IO test |
| Frozen freeze manifest | Present | **Hash not verified yet** |
| Danmini approved fixture | Present | **Hash and schema not verified yet** |
| Track A experiment directory | Present | **Required individual frozen artifacts not yet verified** |

### Code-level observation from the tracked launcher

`src/homenet_aiss/service/panel_cli.py` implements `--check-only`, but that path calls `DemoFixtureLoader().load()`, `ArtifactResolver().resolve_device(...)` and `SQLiteEventStore(config.db_path)`. Therefore `--check-only` deserializes the verified model artifacts and may create a SQLite database; it is a **local R1 preflight**, not a pure read-only R0 check. Run it only after separate integrity verification with an operator-approved disposable database. It does **not** start the HTTP service.

### Next bounded check — S1 inspection 5 (R0: byte-level integrity)

The commands below use Python's standard library to **read** the two pinned manifests and verify their expected SHA-256, then verify the Danmini seed-42 preprocessor, IF and AE files and the fixture CSV by the declared manifest hashes. They do not unpickle, load PyTorch or open SQLite; output contains no local IP/MAC addresses.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

.venv/bin/python - <<'PY'
from pathlib import Path
import hashlib, json, sys

root = Path.cwd().resolve()
attempt = root / "experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001"
ok = True

def verify(path, expected, label):
    global ok
    if not path.is_file():
        print(f"FAIL {label}: missing file")
        ok = False
        return False
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    good = h.hexdigest() == expected
    print(f"{'PASS' if good else 'FAIL'} {label}: SHA-256 {'matches' if good else 'MISMATCH'}")
    ok &= good
    return good

m_path = root / "research/contracts/track-a-freeze-manifest.json"
m_ok = verify(m_path, "747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b", "frozen manifest")
f_path = root / "fixtures/demo/fixture-manifest.json"
f_ok = verify(f_path, "88c4dd87762af8aa19a7a2f5f63ce683390b480723096c39cab60ddd726f7fab", "fixture manifest")

if m_ok:
    spec = json.loads(m_path.read_text())["devices"]["Danmini_Doorbell"]
    ae = spec["autoencoder"]["retained_seed_models"]["42"]
    entries = [
        ("preprocessor", spec["preprocessor"]["relative_path"], spec["preprocessor"]["sha256"]),
        ("Isolation Forest", spec["isolation_forest_primary"]["relative_path"], spec["isolation_forest_primary"]["sha256"]),
        ("autoencoder", ae["checkpoint_relative_path"], ae["checkpoint_sha256"]),
    ]
    for label, relative, expected in entries:
        rel = Path(relative)
        if rel.is_absolute() or ".." in rel.parts or not (attempt / rel).resolve().is_relative_to(attempt.resolve()):
            print(f"FAIL {label}: unsafe artifact path")
            ok = False
        else:
            verify(attempt / rel, expected, label)

if f_ok:
    fm = json.loads(f_path.read_text())
    name = fm["csv_filename"]
    if Path(name).name != name:
        print("FAIL fixture CSV: unsafe filename")
        ok = False
    else:
        verify(f_path.parent / name, fm["csv_sha256"], "approved fixture CSV")

print("RESULT:", "INTEGRITY CHECKS PASS" if ok else "INTEGRITY CHECKS FAILED")
sys.exit(0 if ok else 1)
PY
echo "Exit code: $?"
```

**Expected healthy output:** PASS for frozen manifest, fixture manifest, preprocessor, Isolation Forest, autoencoder and approved fixture CSV; final `RESULT: INTEGRITY CHECKS PASS`; exit code 0. A mismatch or missing file means **STOP** and investigate the trusted archive, not regenerate model artifacts. No writes or rollback required. Hash equality proves identity against the pinned manifest, not that deserializing arbitrary untrusted pickle files is safe.

**Next pending checks after inspection 5:** validated resource configuration and R1 disposable-DB panel preflight; actual benign offline inference; and a documented S1 acceptance decision. No privileged network commands are authorized.

---

## S1 inspection 5 — Frozen artifact and fixture hash verification (2026-12-01)

**Source:** Operator pasted the output of the previously documented R0 SHA-256 integrity verification. The executed program was read-only and did not load/pickle models or access SQLite.

**Inspection verdict: PASS — six of six checked resources match their expected digests.** **Overall S1 remains PARTIAL / NOT ACCEPTED.** Results are operator-observed and documented, not independently rerun by the reviewing assistant.

| Verified item | Reported outcome |
|---|---|
| Frozen Track A manifest against literal pinned digest | PASS |
| Demo fixture manifest against literal pinned digest | PASS |
| Danmini seed-42 preprocessor against freeze manifest | PASS |
| Danmini Isolation Forest artifact against freeze manifest | PASS |
| Danmini autoencoder checkpoint against freeze manifest | PASS |
| Danmini approved fixture CSV against fixture manifest | PASS |
| Final process exit code | 0 |

**Interpretation:** Current local bytes have the expected frozen identity. This does **not** by itself demonstrate compatibility of loaded Python objects, safe provenance of the original serialization source, SQLite health, a correctly bound model/device or a successful real inference run. Maintain the original trusted-artifact requirement and no-untrusted-pickle rule.

### S1 inspection 6 — R1 local offline launcher preflight (next operator command)

Before the next command, note that `--check-only` will **deserialize the previously SHA-verified trusted artifacts and initialize a disposable SQLite database under /tmp**. It does **not** start the API server, send network packets, generate lab traffic or execute firewall/network commands. It is therefore a local benign **R1** test, not a pure read-only R0 inspection. Confirm resources came from the trusted experiment archive, not an untrusted source.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

echo "========== CREATE DISPOSABLE PREFLIGHT DIRECTORY =========="
s1_dir="$(mktemp -d "${TMPDIR:-/tmp}/homenet-aiss-s1-XXXXXX")" || exit 1
echo "Disposable directory: $s1_dir"

echo "========== OFFLINE PANEL PREFLIGHT (NO HTTP SERVER) =========="
HOMENET_AISS_RESOURCE_ROOT="$PWD" \
  .venv/bin/python -m homenet_aiss.service.panel_cli \
  --check-only --db-path "$s1_dir/panel-preflight.sqlite3"
rc=$?
echo "PREFLIGHT_EXIT_CODE: $rc"

echo "========== SQLITE FILE RESULT =========="
if [ -f "$s1_dir/panel-preflight.sqlite3" ]; then
    stat -c 'SQLite file: %n (%s bytes)' "$s1_dir/panel-preflight.sqlite3"
else
    echo "SQLite file: NOT CREATED"
fi

echo "Temporary directory retained for inspection: $s1_dir"
```

**Expected healthy output:** `Preflight passed: ...; Danmini_Doorbell; AE seed 42; SQLite <temporary path>`; `MODE: OFFLINE_DEMO | ACTION: SIMULATED_OFFLINE | No live enforcement`; exit code 0; SQLite file exists in the dedicated newly created directory. The command does not infer scores. Missing library/artifact errors, safe deserialization errors and DB failures are meaningful failures; stop and paste complete stderr. Do not patch/retrain or modify frozen assets to force success.

**Side effects and cleanup:** Only the isolated new `/tmp/homenet-aiss-s1-*` directory and SQLite files are expected; the Python interpreter may also generate standard bytecode caches. It does not require `sudo`; do **not** delete the temporary directory yet, since its path and file status are useful evidence. Later cleanup will use the exact verified path and will avoid any broad glob. The local checkout still had 16 uncommitted manuscript edits and older docs; this preflight does not need a Git pull and must not alter those files.

**Next after inspection 6:** If R1 preflight succeeds, review actual program output, then plan a bounded approved benign replay with a separate disposable event database. **S1 remains open until offline replay and prerequisite acceptance checks pass.** S2 isolation construction, B6-B2 and actual enforcement are still not authorized.

---

## S1 inspection 6 — Verified local panel launcher preflight (2026-12-01)

**Evidence:** Operator-pasted output of the prescribed local **R1** `panel_cli --check-only` run. No HTTP server was started.

**Inspection 6 verdict: PASS for its prescribed scope.** **Overall S1: PARTIAL / NOT ACCEPTED** until actual benign inference and subsequent offline trace verification.

### Actual observed output (key fields)

- Disposable preflight directory: `/tmp/homenet-aiss-s1-Qszugt`.
- `Preflight passed: FIXTURE-DEMO-DANMINI-10-20260818; Danmini_Doorbell; AE seed 42; SQLite /tmp/homenet-aiss-s1-Qszugt/panel-preflight.sqlite3`.
- `MODE: OFFLINE_DEMO | ACTION: SIMULATED_OFFLINE | No live enforcement`.
- `PREFLIGHT_EXIT_CODE: 0`.
- SQLite file exists at expected location; observed size **65,536 bytes**.
- The run used local model artifacts previously checked against pinned digests in S1 inspection 5. No model score, inference decision, browser state, or packet capture was observed in this preflight.

**Interpretation:** Launcher successfully loaded the governed fixture, deserialized the trusted seed-42 Danmini artifacts and initialized/health-checked the isolated SQLite database in the reported environment. It does **not** prove a correct detector output or end-to-end persisted decision chain. Hash identity does not independently establish the trust of the original pickle provenance. The side-effect is the retained test database under the dedicated temporary directory.

### S1 inspection 7 — Single approved benign inference (next operator command)

Use the existing tested `src/homenet_aiss/demo/cli.py` entrypoint on canonical Danmini fixture row 0. The input is `DEMO_ONLY`, not an attack or new publication sample. Use the same temporary evidence directory for the JSON result; stop if the directory or chosen output file state is unexpected. **No HTTP service or network traffic is involved.**

```bash
cd /home/user/Documents/homenet-aiss || exit 1

evidence_dir="/tmp/homenet-aiss-s1-Qszugt"
if [ ! -d "$evidence_dir" ]; then
    echo "STOP: expected S1 evidence directory is missing"
    exit 1
fi
if [ -e "$evidence_dir/benign-row0.json" ]; then
    echo "STOP: evidence file already exists; do not overwrite"
    exit 1
fi

echo "========== GENUINE OFFLINE BENIGN INFERENCE =========="
HOMENET_AISS_RESOURCE_ROOT="$PWD" \
  .venv/bin/python -m homenet_aiss.demo \
  --device Danmini_Doorbell \
  --input fixtures/demo/danmini_validation_sample_10.csv \
  --ae-seed 42 \
  --row-index 0 \
  --context-preset CTX_LOW \
  --policy all \
  --output-json "$evidence_dir/benign-row0.json"

rc=$?
echo "INFERENCE_EXIT_CODE: $rc"
if [ "$rc" -eq 0 ]; then
    echo "========== SAVED OFFLINE RESULT =========="
    stat -c 'Output file: %n (%s bytes)' "$evidence_dir/benign-row0.json"
    sha256sum "$evidence_dir/benign-row0.json"
fi
```

**Why/expected healthy result:** Exercise genuine frozen preprocessing, IF and AE scores/thresholds, consensus, V/D risk and P0/P1/P2 for a known approved benign row. Previous recorded evidence measured IF score approximately `0.339593` vs threshold `0.682872`, and AE approximately `0.000393` vs `0.285892`, with both normal and selected action MONITOR. These are **reference expectations from earlier engineering evidence**, not assumed new observations. Output should identify `OFFLINE_DEMO / SIMULATED_OFFLINE` and persist exactly one JSON result, with checksum. If scores deviate, errors occur or classification differs, **preserve output and stop for diagnosis**—do not adjust a frozen threshold or substitute artifacts.

**Side effects:** Creates only `benign-row0.json` in the existing disposable `/tmp` evidence directory, if path was not already present. Does not touch the old SQLite preflight database, open a server, send traffic, apply firewall rules or rewrite frozen research artifacts. Cleanup is deferred until after we review its contents/hashes and collect event-persistence evidence.

**Next:** Review actual CLI results before planning a separate local loopback running-service test for correlated event IDs and simulated receipts. S2 remains blocked until S1 acceptance and explicit lab safety review.

---

## S1 inspection 7 — Genuine frozen-model benign inference (2026-12-01)

**Evidence:** Operator-pasted terminal output of the approved Danmini row-0 CLI using the previously SHA-verified frozen artifacts. No new attack, synthetic OOD or live packet input was generated.

**Inspection verdict: PASS for the approved single-row offline inference.** **Overall S1 remains PARTIAL / NOT ACCEPTED**, pending correlated persisted service/event testing and explicit gate closure.

| Field | Observed |
|---|---|
| Mode | `OFFLINE_DEMO`, `SIMULATED_OFFLINE` |
| Device / seed / input | `Danmini_Doorbell`, AE seed 42, approved `danmini_validation_sample_10.csv`, row 0 |
| IF score / threshold / decision | `0.339593` / `0.682872` / NORMAL (0) |
| AE score / threshold / decision | `0.000393` / `0.285892` / NORMAL (0) |
| Agreement | `C=1` detector agreement (both normal; **not calibrated confidence**) |
| Context | `CTX_LOW`, V=0, D=0, R=0 |
| Policies | P0=MONITOR, P1=MONITOR, P2=MONITOR |
| Selected | `MONITOR` |
| Process exit | `INFERENCE_EXIT_CODE: 0` |
| Saved JSON | `/tmp/homenet-aiss-s1-Qszugt/benign-row0.json` (1252 bytes) |
| Operator-reported JSON SHA-256 | `930be6be10ace606b23c59a58a9aed3edf1d547e2714849223e1b5a7dc05ca33` |

Scores and thresholds agree with previous accepted offline engineering reference to the displayed precision (six decimal places). The assistant has not independently rerun inference or inspected the JSON bytes; checksum comes from operator output. This is a benign demonstration, not a newly validated attack detector or research outcome.

### S1 inspection 8 — Dedicated loopback service startup

Goal: start the actual API/persistence service on loopback, with its **own** temporary SQLite database in the existing S1 directory, without changing the earlier preflight database or JSON evidence. The operator will run this in Terminal A and leave it running only while the following API inspection is conducted in Terminal B. The application is deliberately bound to localhost. This check by itself does not verify persisted events; that is the following bounded step.

```bash
cd /home/user/Documents/homenet-aiss || exit 1
evidence_dir="/tmp/homenet-aiss-s1-Qszugt"
port=8765
if [ ! -d "$evidence_dir" ]; then
    echo "STOP: S1 evidence directory missing"
    exit 1
fi
if [ -e "$evidence_dir/panel-service.sqlite3" ]; then
    echo "STOP: service DB already exists; do not overwrite it"
    exit 1
fi
echo "========== LOCAL SERVICE STARTUP (TERMINAL A) =========="
HOMENET_AISS_RESOURCE_ROOT="$PWD" \
  .venv/bin/python -m homenet_aiss.service.panel_cli \
  --port "$port" --db-path "$evidence_dir/panel-service.sqlite3"
```

**Expected healthy startup:** the same fixture/device/seed preflight success and `OFFLINE_DEMO / SIMULATED_OFFLINE` declarations as inspection 6, then a printed `http://127.0.0.1:8765/` URL and Uvicorn startup/listening output. Leave the process foreground and active; no packet capture, namespace changes or non-loopback service binding. If the requested port is occupied or Uvicorn exits, stop and preserve the exact error before doing anything else. Do not launch a second copy. The test sends no traffic until the next explicitly reviewed HTTP commands.

**Side effects:** new isolated SQLite file under `/tmp/homenet-aiss-s1-Qszugt`, local loopback listener on port 8765, possible Python cache writes. Do not delete the directory yet. To stop after the later API inspection, press Ctrl+C in Terminal A and verify it exits. No host network or firewall configuration changes. No `sudo`.

**Next after startup output:** S1 inspection 9: one benign POST to `/v1/demo/run`, inspect `/v1/stages` and `/v1/events` and verify correlation / simulated receipt. Then close S1 only on explicit reviewed evidence. S2 still NOT authorized.

---

## S1 inspection 8 — Local panel HTTP service startup (2026-12-01)

**Evidence:** Operator-provided Uvicorn terminal logs and browser screenshot of the actual localhost dashboard.

**Inspection verdict: PASS for service startup/empty-state health; overall S1 PARTIAL / NOT ACCEPTED.** This observation is a running-service check, not yet a persisted real model decision.

- Preflight accepted the pinned fixture `FIXTURE-DEMO-DANMINI-10-20260818` and `Danmini_Doorbell`, AE seed 42.
- Runtime printed `OFFLINE_DEMO` and `SIMULATED_OFFLINE`, explicitly no live enforcement.
- Separate SQLite created at `/tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3`; no evidence of modifying the earlier `panel-preflight.sqlite3`.
- Uvicorn reported startup complete and listening on `http://127.0.0.1:8765` (loopback).
- Browser dashboard showed **CONNECTED**, **STORE: HEALTHY (SQLite, 0 events)**, 9 governed device profiles, empty event history and absent anomaly/simulation authorization. Empty state is expected before the first POST.
- Logs reported HTTP 200 for `GET /`, `/static/app.css`, `/static/app.js`, `/v1/runtime/capabilities`, `/v1/devices`, `/health`, `/v1/failures`, `/v1/events` from `127.0.0.1`. Polling requests repeated; this is consistent with the dashboard's periodic status/event checks.
- `GET /favicon.ico` returned 404. This is a **nonblocking missing favicon**, not proof of an API/backend failure.
- No evidence of actual demo POST, saved event, verified stage chain or model scores through the HTTP service in this inspection. Screenshot is an engineering observation, not a publication measurement.

### S1 inspection 9 — One controlled loopback benign request + durable trace

**Preconditions:** Terminal A continues running **the same** `127.0.0.1:8765` process; existing test DB and saved artifacts remain intact. In Terminal B, run the Python block exactly once. It sends `GET /health`, **one** `POST /v1/demo/run` for the approved row 0 (CTX_LOW, seed 42, persist=true), then GETs the exact event detail, six correlated stages, and device/action-filtered event listing. On success, it saves a checksum-labeled *summary only* in an exclusive new /tmp file.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

.venv/bin/python - <<'PY'
from pathlib import Path
import hashlib, json, sys
import httpx

base = "http://127.0.0.1:8765"
evidence = Path("/tmp/homenet-aiss-s1-Qszugt")
result_file = evidence / "service-inspection9.json"

if not evidence.is_dir() or result_file.exists():
    sys.exit("STOP: S1 directory missing or inspection9 output already exists; do not overwrite/retry")

try:
    with httpx.Client(timeout=30, trust_env=False) as client:
        health_response = client.get(base + "/health")
        print("HEALTH_HTTP:", health_response.status_code)
        health_response.raise_for_status()
        health = health_response.json()
        print("HEALTH:", health["status"], health["mode"], health["action_mode"])
        if health["status"] != "HEALTHY" or health["action_mode"] != "SIMULATED_OFFLINE":
            sys.exit("STOP: service is unhealthy or not in simulated mode; no demo POST made")

        print("========== ONE BENIGN DEMO REQUEST ==========")
        response = client.post(base + "/v1/demo/run", json={
            "row_index": 0, "ae_seed": 42, "context_preset": "CTX_LOW",
            "policy": "all", "persist": True
        })
        print("DEMO_HTTP:", response.status_code)
        if response.status_code != 200:
            sys.exit("STOP: demo request did not succeed: " + response.text[:400])
        outcome = response.json()
        event_id = outcome["event_id"]
        record = outcome["decision_record"]
        print("EVENT_ID:", event_id, "PERSISTED:", outcome["persisted"])
        print("IF:", record["detector_results"]["isolation_forest"]["score"],
              "ANOMALY:", record["detector_results"]["isolation_forest"]["anomaly_decision"])
        print("AE:", record["detector_results"]["autoencoder"]["score"],
              "ANOMALY:", record["detector_results"]["autoencoder"]["anomaly_decision"])
        print("POLICIES:", record["policy_decisions"])
        print("ACTION:", record["final_action"], "RECEIPT:", record["action_receipt"]["status"])

        detail_response = client.get(base + "/v1/events/" + event_id)
        stages_response = client.get(base + "/v1/stages", params={"correlation_id": event_id})
        events_response = client.get(base + "/v1/events", params={
            "device": "Danmini_Doorbell", "final_action": "MONITOR", "limit": 100
        })
        for name, r in [("DETAIL", detail_response), ("STAGES", stages_response), ("EVENTS", events_response)]:
            print(name + "_HTTP:", r.status_code)
            r.raise_for_status()

        detail = detail_response.json()
        stages = stages_response.json()
        events = events_response.json()
        names = [item["stage"] for item in stages["items"]]
        print("STAGES:", stages["total_count"], names)
        print("MATCHING_EVENTS:", events["total_count"])

        assert outcome["persisted"] is True
        assert detail["event_id"] == event_id
        assert record["detector_results"]["isolation_forest"]["anomaly_decision"] == 0
        assert record["detector_results"]["autoencoder"]["anomaly_decision"] == 0
        assert all(record["policy_decisions"][k] == "MONITOR" for k in ("P0", "P1", "P2"))
        assert record["final_action"] == "MONITOR"
        assert record["action_receipt"]["status"] == "SIMULATED"
        assert stages["total_count"] == 6
        assert set(names) == {"INPUT", "VALIDATION", "DETECTION", "POLICY_DECISION",
                              "ACTION_PROPOSED", "ACTION_SIMULATED"}
        assert any(item["event_id"] == event_id for item in events["items"])

        summary = {
            "inspection": "S1-09", "scope": "OFFLINE_DEMO/SIMULATED_OFFLINE",
            "event_id": event_id, "persisted": outcome["persisted"],
            "if_score": record["detector_results"]["isolation_forest"]["score"],
            "ae_score": record["detector_results"]["autoencoder"]["score"],
            "policy_actions": record["policy_decisions"],
            "selected_action": record["final_action"],
            "receipt_status": record["action_receipt"]["status"],
            "stage_names": names, "matching_events": events["total_count"]
        }
        with result_file.open("x", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
            f.write("\n")
        print("SAVED:", result_file)
        print("SHA256:", hashlib.sha256(result_file.read_bytes()).hexdigest())
        print("RESULT: S1 INSPECTION 9 PASS")
except (httpx.HTTPError, KeyError, AssertionError, ValueError) as exc:
    print("RESULT: S1 INSPECTION 9 FAILED; preserve state and DO NOT retry the POST yet")
    print(type(exc).__name__ + ":", str(exc))
    sys.exit(1)
PY
```

**Expected:** HTTP 200 for health, demo, detail, stages and events; nonempty `HN-AISS-DEMO-...` ID, `persisted=true`; both detectors NORMAL; P0/P1/P2 MONITOR; actual receipt `status=SIMULATED` (no firewall); six ordered/correlated stage records; at least one filtered event containing that ID; checksum of saved `service-inspection9.json`. If POST fails, **do not automatically repeat**: a partial success may already have been committed. Preserve actual status, errors and the DB, then review.

**Side effects:** one approved benign decision gets persisted to the separate disposable SQLite database; one summary JSON is saved under `/tmp/homenet-aiss-s1-Qszugt`. The loopback HTTP request creates traffic **only to localhost**, not to the future isolated lab; no packet sniffing, host networking changes, real containment, or synthetic OOD inference. No `sudo`. If evidence output already exists, STOP to avoid overwriting or duplicate requests.

**After inspection 9:** Review observed event, score/policy/stage/receipt and the operator's summary SHA. Then decide whether any S1 acceptance check remains (including protected-worktree integrity) and stop the service using Ctrl+C; do **not** start S2 automatically.

---

## S1 inspection 9 — Actual persisted benign decision and correlated pipeline (2026-12-01)

**Source:** Operator-pasted Terminal B output from approved local `httpx` inspection plus screenshot of the connected dashboard, operating against the isolated temporary SQLite database. No live traffic captured; only loopback HTTP and frozen offline inference were exercised.

**Inspection verdict: PASS. Overall S1: PARTIAL / NOT ACCEPTED pending service shutdown/restart retention evidence and final baseline review.**

| Field | Observed |
|---|---|
| GET /health | HTTP 200, `HEALTHY`, `OFFLINE_DEMO`, `SIMULATED_OFFLINE` |
| POST /v1/demo/run (approved Danmini row0) | HTTP 200 |
| Event ID | `HN-AISS-DEMO-20261201101332-ed6d11d6` |
| Persisted | `True` |
| Isolation Forest | `0.33959266259557414`, anomaly=0 |
| Autoencoder | `0.00039314129389822483`, anomaly=0 |
| Policy results | P0=MONITOR, P1=MONITOR, P2=MONITOR |
| Final action | MONITOR |
| Action receipt | `SIMULATED` — **not applied network enforcement** |
| GET exact event | HTTP 200; event ID matched |
| GET six stages | HTTP 200; 6 stages in reported order: `INPUT`, `VALIDATION`, `DETECTION`, `POLICY_DECISION`, `ACTION_PROPOSED`, `ACTION_SIMULATED` |
| GET matching event list | HTTP 200; 1 matching event |
| On-screen dashboard | 1 event, MONITOR, normal IF/AE, agreement C=1, contextual risk R=0, 6 stages and simulated receipt; source explicitly labeled not research evidence |
| Saved summary | `/tmp/homenet-aiss-s1-Qszugt/service-inspection9.json` |
| Summary file SHA-256 (operator reported) | `e38e674f1aceda7c0b36cdb324d3bb01e001d944190bf058c7e583a258131c68` |
| Script outcome | `RESULT: S1 INSPECTION 9 PASS` |

**Interpretation:** Both real frozen detectors were invoked by a loopback API request, the offline pipeline selected MONITOR, and one event was written to and retrieved from the temporary SQLite-backed application while the server was running. The six saved stages are consistent with the returned event. The latest display is an application-level engineering demo and does **not** establish packet inference, live anomaly capture, actual firewall action, or independent scientific findings. `C=1` means the detectors both output NORMAL; it is not a calibrated confidence score.

### S1 inspection 10 — Graceful shutdown and server-state check

**Purpose:** Stop the exact foreground service in Terminal A, verify that its localhost listener is no longer accepting connections, and preserve the existing SQLite/JSON files for a subsequent **restart-with-same-DB** persistence check. Do not relaunch in this inspection; restarting before confirming shutdown could cause a port collision or create a different service instance.

1. In **Terminal A**, press `Ctrl+C` **once** and observe Uvicorn's graceful shutdown / process exit. If it does not exit, **stop** and paste the actual output instead of using `kill -9`.
2. In **Terminal B** run the following read-only command, then paste the output.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

echo "========== SERVICE LISTENER AFTER CTRL+C =========="
ss -ltn "( sport = :8765 )"

echo "========== EXISTING S1 EVIDENCE =========="
for f in \
  /tmp/homenet-aiss-s1-Qszugt/panel-preflight.sqlite3 \
  /tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3 \
  /tmp/homenet-aiss-s1-Qszugt/benign-row0.json \
  /tmp/homenet-aiss-s1-Qszugt/service-inspection9.json
do
  if [ -f "$f" ]; then stat -c '%n (%s bytes)' "$f"; else echo "MISSING: $f"; fi
done

echo "========== SAVED SUMMARY CHECKSUM =========="
sha256sum /tmp/homenet-aiss-s1-Qszugt/service-inspection9.json
```

**Expected:** Uvicorn in Terminal A exits cleanly; `ss` shows only the header (no listener on TCP port 8765); all four named files exist, and the summary checksum matches the prior observed digest. This proves the service has stopped and evidence survived shutdown to the filesystem, **not** yet that the persisted event is accessible after restart. If the listener remains or a file is missing, stop before attempting restart.

**Side effects:** Ctrl+C terminates only the foreground service; SQLite may checkpoint its WAL during graceful close. The Terminal B block is read-only and requires no sudo. Do not remove/rename any evidence or change host routing/WARP/forwarding. Later, S1 inspection 11 will reopen the same DB and verify the same event and six stage records without generating a second POST.

---

## S1 inspection 10 — Service shutdown and evidence retention (2026-12-01)

**Source:** Operator-provided Terminal B read-only output after instructions to stop foreground Uvicorn via Ctrl+C.

**Inspection verdict: PASS for the checked listener/file integrity conditions. Overall S1 PARTIAL / NOT ACCEPTED until restart and independent retrieval confirm persistent DB state.**

### Observed facts

- `ss -ltn "( sport = :8765 )"` reported column headers only; **no TCP listener was observed on port 8765** after the requested Ctrl+C. The actual Uvicorn shutdown log was not pasted, so a fully graceful shutdown sequence is **not independently confirmed**, even though the service listener is gone.
- The dedicated preflight SQLite file exists: `/tmp/homenet-aiss-s1-Qszugt/panel-preflight.sqlite3` (**65,536 bytes**).
- The dedicated service SQLite file exists: `/tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3` (**73,728 bytes**).
- The offline single-row JSON exists: `/tmp/homenet-aiss-s1-Qszugt/benign-row0.json` (**1,252 bytes**).
- The inspection-9 summary JSON exists: `/tmp/homenet-aiss-s1-Qszugt/service-inspection9.json` (**540 bytes**), with SHA-256 `e38e674f1aceda7c0b36cdb324d3bb01e001d944190bf058c7e583a258131c68`, matching Inspection 9.
- These file lengths are not proof of SQLite transaction validity or data recovery across restart. No changes to WLAN, WARP, host network namespaces, Docker/libvirt or research artifacts were requested or observed.

### S1 inspection 11A — Restart against the exact same SQLite database

**Goal:** Start a new Uvicorn process using the **existing** `panel-service.sqlite3`, not a new DB, and confirm the service initializes on localhost. It is important to reuse the same path; otherwise a newly created SQLite database could incorrectly appear to satisfy the durability test.

**Run in Terminal A** (after shutdown and verification that no listener exists on port 8765):

```bash
cd /home/user/Documents/homenet-aiss || exit 1

evidence_dir="/tmp/homenet-aiss-s1-Qszugt"
db="$evidence_dir/panel-service.sqlite3"
summary="$evidence_dir/service-inspection9.json"

echo "========== VERIFY PRE-RESTART EVIDENCE =========="
if [ ! -f "$db" ] || [ ! -f "$summary" ]; then
    echo "STOP: expected original database or summary is missing"
    exit 1
fi

printf '%s  %s\n' \
  'e38e674f1aceda7c0b36cdb324d3bb01e001d944190bf058c7e583a258131c68' \
  "$summary" | sha256sum --check || exit 1

echo "========== VERIFY PORT IS FREE =========="
listeners="$(ss -H -ltn '( sport = :8765 )')" || exit 1
if [ -n "$listeners" ]; then
    echo "STOP: port 8765 still has a listener"
    printf '%s\n' "$listeners"
    exit 1
fi

echo "========== RESTART EXISTING OFFLINE SERVICE =========="
HOMENET_AISS_RESOURCE_ROOT="$PWD" \
  .venv/bin/python -m homenet_aiss.service.panel_cli \
  --port 8765 \
  --db-path "$db"
```

**Expected healthy result:** checksum verifier prints `OK`, empty listener check permits startup, the same Danmini seed-42 fixture/manifest preflight passes, Uvicorn reports `http://127.0.0.1:8765/` and startup complete; OFFLINE_DEMO / SIMULATED_OFFLINE remains explicit. Keep Terminal A running. The preflight itself initializes/opens SQLite and may create journal/WAL files but must not reset the event table.

**Failure handling:** If DB, checksum, or port precheck fails, stop without launching and paste the output. If the service fails during startup, preserve stderr and do not delete/reset/replace the SQLite evidence. **Do not issue another `POST /v1/demo/run`**; the next test is GET-only against the existing event `HN-AISS-DEMO-20261201101332-ed6d11d6`.

**Side effects:** Restarts one loopback-only service, reads frozen trusted resources and opens the existing disposable SQLite DB. No privilege escalation, packet capture or network/firewall change. Stop with Ctrl+C later, after the GET-only verification.

**Next after startup:** S1 inspection 11B — GET-only health, `/v1/events/HN-AISS-DEMO-20261201101332-ed6d11d6`, `/v1/stages?correlation_id=...`, and summary/list queries; prove the prior event survives process restart. S1 still PARTIAL; research/actuation gates remain closed.

---

## S1 inspection 11A — Same-database restart succeeded (2026-12-01)

**Source:** Operator-pasted Terminal A output of the previously approved restart procedure using the existing `/tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3` file.

**Inspection verdict: PASS for restart/startup; overall S1 PARTIAL / NOT ACCEPTED until contents are checked after restart.**

- The `service-inspection9.json` file passed the pinned SHA-256 verification before restart.
- Port 8765 listener check produced no entries before launch.
- Frozen Danmini seed-42 fixture/model preflight passed against the **same** pre-existing SQLite DB path.
- Printed `OFFLINE_DEMO`, `SIMULATED_OFFLINE`, no network enforcement.
- New Uvicorn process PID `898179` reported `Application startup complete`, listening on loopback `http://127.0.0.1:8765`.
- Browser activity after restart produced HTTP 200 for GET `/health`, `/v1/events`, `/v1/stages?correlation_id=HN-AISS-DEMO-20261201101332-ed6d11d6&limit=6`, `/v1/failures`, `/v1/devices`, `/v1/runtime/capabilities` and dashboard root. Favicon HTTP 404 remains nonblocking.
- HTTP 200 by itself does **not** establish that expected event/stage records were returned in the response body. No fresh POST was recorded in the reported restart log.
- The operator has not modified physical network configuration, live inference or firewall enforcement in this step.

### S1 inspection 11B — GET-only persistence after restart

**Goal:** Confirm the same previously committed event, all six correlated stages, scores, decision and simulated receipt are still retrievable from the restarted service, with exactly one event. Uses the SHA-verified inspection-9 summary as expected baseline and saves an exclusive non-research summary `service-inspection11b.json` only on PASS.

**Precondition:** Terminal A remains running on `127.0.0.1:8765` with original SQLite path. Run the block once in Terminal B; there are **no POST operations**.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

.venv/bin/python - <<'PY'
from pathlib import Path
import hashlib, json, sys
import httpx

root = Path("/tmp/homenet-aiss-s1-Qszugt")
previous = root / "service-inspection9.json"
output = root / "service-inspection11b.json"
expected_sha = "e38e674f1aceda7c0b36cdb324d3bb01e001d944190bf058c7e583a258131c68"
expected_id = "HN-AISS-DEMO-20261201101332-ed6d11d6"
expected_stages = [
    "INPUT", "VALIDATION", "DETECTION", "POLICY_DECISION",
    "ACTION_PROPOSED", "ACTION_SIMULATED"
]

if not previous.is_file() or output.exists():
    sys.exit("STOP: previous evidence missing or new output already exists")
if hashlib.sha256(previous.read_bytes()).hexdigest() != expected_sha:
    sys.exit("STOP: inspection 9 summary checksum changed")
original = json.loads(previous.read_text())
if original["event_id"] != expected_id:
    sys.exit("STOP: prior recorded event ID disagrees; no HTTP requests sent")

try:
    with httpx.Client(base_url="http://127.0.0.1:8765", timeout=15, trust_env=False) as client:
        checks = [
            ("HEALTH", "/health", None),
            ("OLD_EVENT", "/v1/events/" + expected_id, None),
            ("STAGES", "/v1/stages", {"correlation_id": expected_id}),
            ("EVENTS", "/v1/events", {"device": "Danmini_Doorbell", "final_action": "MONITOR"})
        ]
        data = {}
        for label, path, params in checks:
            response = client.get(path, params=params)
            print(f"{label}_HTTP: {response.status_code}")
            response.raise_for_status()
            data[label] = response.json()

    health, event, stages, events = (data[key] for key in
                                    ("HEALTH", "OLD_EVENT", "STAGES", "EVENTS"))
    names = [item["stage"] for item in stages["items"]]
    event_ids = [item["event_id"] for item in events["items"]]

    print("HEALTH:", health["status"], health["mode"], health["action_mode"])
    print("PERSISTED_EVENT_COUNT:", health["persistence"]["event_count"])
    print("RECOVERED_EVENT_ID:", event["event_id"])
    print("RECOVERED_ACTION:", event["final_action"])
    print("RECOVERED_RECEIPT:", event["action_receipt"]["status"])
    print("RECOVERED_STAGES:", stages["total_count"], names)
    print("MATCHING_EVENT_COUNT:", events["total_count"])

    if not (
        health["status"] == "HEALTHY"
        and health["mode"] == "OFFLINE_DEMO"
        and health["action_mode"] == "SIMULATED_OFFLINE"
        and health["persistence"]["event_count"] == 1
        and event["event_id"] == expected_id
        and event["scientific_evidence_role"] == "NOT_PUBLICATION_EXPERIMENT_EVIDENCE"
        and event["final_action"] == "MONITOR"
        and event["action_receipt"]["status"] == "SIMULATED"
        and abs(event["detector_results"]["isolation_forest"]["score"] - original["if_score"]) < 1e-12
        and abs(event["detector_results"]["autoencoder"]["score"] - original["ae_score"]) < 1e-12
        and event["policy_decisions"] == original["policy_actions"]
        and stages["total_count"] == 6
        and names == expected_stages
        and all(item["correlation_id"] == expected_id for item in stages["items"])
        and events["total_count"] == 1
        and event_ids == [expected_id]
    ):
        sys.exit("RESULT: S1 INSPECTION 11B FAILED — preserve DB, do not generate another event")

    report = {
        "inspection": "S1-11B", "test": "GET_ONLY_RESTART_RETENTION",
        "previous_event": expected_id, "event_count": health["persistence"]["event_count"],
        "recovered_action": event["final_action"],
        "receipt_status": event["action_receipt"]["status"],
        "stages": names, "outcome": "PASS",
        "scientific_evidence_role": event["scientific_evidence_role"]
    }
    with output.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print("SAVED:", output)
    print("SHA256:", hashlib.sha256(output.read_bytes()).hexdigest())
    print("RESULT: S1 INSPECTION 11B PASS")
except (httpx.HTTPError, KeyError, ValueError, TypeError) as exc:
    print("RESULT: S1 INSPECTION 11B FAILED — preserve state; no POST/retry")
    print(type(exc).__name__ + ":", exc)
    sys.exit(1)
PY
```

**Healthy result:** four HTTP 200 responses, mode `OFFLINE_DEMO / SIMULATED_OFFLINE`, SQLite event count exactly 1, recovered ID `HN-AISS-DEMO-20261201101332-ed6d11d6`, action MONITOR and receipt SIMULATED, six exact correlated stage names, matching model scores/policy from inspection 9, stored record still labeled `NOT_PUBLICATION_EXPERIMENT_EVIDENCE`; saved new report with SHA-256 and final PASS.

**Failure meaning:** non-200 result, missing event, empty stages, additional events, changed scores or receipt means the restart-retention acceptance condition failed. Do not invent a success or run another POST to mask the failure. Preserve SQLite database and paste exact outputs for diagnosis.

**Side effects:** GET-only HTTP calls to localhost, reading the prior evidence summary, and (only after all checks pass) creating one JSON summary in the existing `/tmp` directory. The SQLite library may update its WAL/journal bookkeeping, but no application decision should be created. No sudo, network namespace changes, packet capture or firewall actions.

**After PASS:** Close Terminal A with Ctrl+C; perform final S1 gate assessment and checkpoint review before separately discussing S2 topology design. Hardware testbed is not yet created.

---

## S1 inspection 11B — Independent GET-only restart retention verified (2026-12-01)

**Source:** Operator-pasted Terminal B output of the prescribed `httpx` GET-only inspection after process restart. The exact script compared returned bodies to the SHA-256-pinned Inspection 9 summary, checked the stored model scores, policy, action receipt and six stages, and saved a new output only after all assertions passed.

**Inspection verdict: PASS. S1 closure: PENDING final controlled service shutdown and baseline review; no S2 execution authorized.**

| Check | Operator-observed result |
|---|---|
| `GET /health` | HTTP 200, HEALTHY, OFFLINE_DEMO, SIMULATED_OFFLINE |
| `GET /v1/events/{event_id}` | HTTP 200, recovered prior event |
| `GET /v1/stages?correlation_id=...` | HTTP 200 |
| `GET /v1/events` filtered | HTTP 200 |
| Persisted event count | Exactly 1 |
| Recovered event ID | `HN-AISS-DEMO-20261201101332-ed6d11d6` |
| Recovered action / receipt | MONITOR / SIMULATED |
| Recovered six stages | INPUT, VALIDATION, DETECTION, POLICY_DECISION, ACTION_PROPOSED, ACTION_SIMULATED |
| Stage correlation IDs | All checked against the same existing event |
| Frozen IF/AE scores / policies | The operator's script verified equality to the archived Inspection 9 values (tolerance 1e-12) |
| Persisted evidence role | Checked `NOT_PUBLICATION_EXPERIMENT_EVIDENCE` |
| Matching event count | Exactly 1 |
| One-shot check | `RESULT: S1 INSPECTION 11B PASS` |
| Saved local summary | `/tmp/homenet-aiss-s1-Qszugt/service-inspection11b.json` |
| SHA-256 of new summary | `ea4b098412e53a8fa0050e5959d356f77e14c1d2edfaeca5a0ac0b800dc08477` |

**Meaning:** The original event and its six stages survived a *process shutdown and restart* using the same SQLite DB. No additional inference POST was needed. This does not test crash/power-loss or disk-corruption resilience, does not prove live packet inference, and does not authorize any actual network containment.

### S1 inspection 12 — Final safe stop / evidence / protected-worktree checkpoint

**Purpose:** Close the running localhost service, verify the two saved evidence checksums, and confirm the Git worktree still only contains the 16 pre-existing manuscript changes before the reviewer decides whether S1 is accepted. This is not S2 construction.

1. In Terminal A, press **Ctrl+C once** and observe the Uvicorn shutdown messages; do not force-kill it if shutdown hangs.
2. In Terminal B run the following read-only block:

```bash
cd /home/user/Documents/homenet-aiss || exit 1

echo "========== LOOPBACK LISTENER AFTER STOP =========="
ss -ltn '( sport = :8765 )'

echo "========== PROTECTED GIT WORKTREE =========="
git rev-parse --verify HEAD
git status --short

echo "========== FINAL S1 EVIDENCE DIGESTS =========="
printf '%s  %s\n' \
  'e38e674f1aceda7c0b36cdb324d3bb01e001d944190bf058c7e583a258131c68' \
  '/tmp/homenet-aiss-s1-Qszugt/service-inspection9.json' | sha256sum --check
printf '%s  %s\n' \
  'ea4b098412e53a8fa0050e5959d356f77e14c1d2edfaeca5a0ac0b800dc08477' \
  '/tmp/homenet-aiss-s1-Qszugt/service-inspection11b.json' | sha256sum --check

echo "========== TEMPORARY DB STILL PRESENT =========="
test -f /tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3 && echo 'PRESENT: existing SQLite DB'
```

**Healthy result:** The port listing contains only a header (no TCP listener). The Git HEAD is still the known local accepted offline sprint `c1b7e7946edbace20c99705935edbeec8de37486` unless the operator explicitly updated it; exactly the protected pre-existing 16 manuscript modifications remain. Both SHA-256 checks print `OK`; service SQLite file still exists. Report any additional changes, missing file, lingering listener or checksum mismatch as a blocker rather than assuming closure. This block is read-only, no sudo/network manipulation; do not delete any evidence or attempt a Git reset/pull.

**S1 gate review note:** The controlling S1 protocol's host/route/tool, trusted-resource/preflight and benign-model/API evidence criteria have been met. The historical roadmap also requests a clean-start policy-simulation ID; that was tested in the already accepted offline engineering sprint, **not freshly exercised during this local host S1 sequence**. The reviewer must explicitly document whether prior evidence suffices or whether a separate hypothetical-policy test is needed—do not invent a local simulation identifier. If accepted, mark **LAPTOP_S1_PREFLIGHT_ACCEPTED** only after the final operator shutdown checkpoint, and separately discuss S2 isolated topology and required privileged operator approval.

**Cautions:** RQ1/RQ2/RQ4 findings frozen, RQ3 deferred, B6-B2 and synthetic OOD unapproved; do not configure namespaces, sniff packets or enforce rules under S1.

---

## S1 inspection 12 — Final post-stop integrity and protected-worktree review (2026-12-01)

**Source:** Operator-pasted output of the final R0 checkpoint after stopping the restarted service.

**Inspection verdict: PASS. Final S1 gate: `LAPTOP_S1_PREFLIGHT_ACCEPTED` (engineering only).**

| Final check | Operator-observed result |
|---|---|
| `ss -ltn '( sport = :8765 )'` | Header only, **no listening socket** reported |
| `git rev-parse --verify HEAD` | `c1b7e7946edbace20c99705935edbeec8de37486` (`main`) |
| `git status --short` | Same 16 previously listed **modified manuscript/Overleaf/draft paths**, no other reported tracked changes; file contents were **not rehashed** |
| Inspection 9 summary | SHA-256 check `OK`, expected `e38e674f1aceda7c0b36cdb324d3bb01e001d944190bf058c7e583a258131c68` |
| Inspection 11B summary | SHA-256 check `OK`, expected `ea4b098412e53a8fa0050e5959d356f77e14c1d2edfaeca5a0ac0b800dc08477` |
| Original service SQLite | `/tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3` PRESENT |
| Service shutdown log | Not supplied; no listener confirms port closed, but does not independently prove shutdown signal/exit status |

### Explicit acceptance and carry-forward

**Accepted engineering scope:** laptop operating environment and routing-policy inventory; local Git baseline; required tools/runtime; six pinned hashes; model-loading/SQLite preflight; single approved benign Danmini row0 frozen IF/AE inference; verified localhost API decision and six correlated stages; actual SQLite event persisted and recovered after a fresh process start; final stop/file-digest checkpoint.

**Policy-simulation roadmap subcondition — prior accepted engineering evidence carried forward, not rerun locally:** The original S1 row specifies a clean-start benign decision **and simulation IDs**. This 2026-12-01 host sequence produced a clean-start benign event (`HN-AISS-DEMO-20261201101332-ed6d11d6`) but **did not execute or generate a new policy-simulation ID**. The prior `DRY_RUN_CORE_ACCEPTED` sprint explicitly exercised hypothetical policy persistence, idempotency/conflict and recovery in `docs/capstone/TEST_EVIDENCE.md` and `docs/capstone/FINAL_CAPSTONE_READINESS.md`. This engineering subcondition is **satisfied by cited prior accepted release evidence for the same frozen offline capability**, not by pretending a new S1 observation exists. A new local simulation is not required to approve laptop preflight; any future new-sprint policy simulation must receive its own event ID and evidence.

**Important limits:** This approval does **not** accept Linux network namespace capability, virtual isolation, B5 passive-live capture, 115-feature canonical packet extraction (B6-B2), synthetic OOD, attacks, real network enforcement, Jetson performance or scientific RQ evidence. Nothing was configured on Wi-Fi, WARP, docker0, virbr0 or a host firewall in this S1 operator sequence.

**Provenance:** All observations above are supplied by the operator. The reviewing assistant confirmed the relevant tracked application code and contracts in GitHub but did not run commands on the laptop. Raw JSON/SQLite evidence stays in `/tmp/homenet-aiss-s1-Qszugt` and is **ephemeral**, not a publication-grade long-term archive; preserve it until a separately agreed safe archival/cleanup step.

**Decision:** `LAPTOP_S1_PREFLIGHT_ACCEPTED` as of 2026-12-01. Proceed to **S2-DESIGN (read-only / no root)**, using the [proposed namespace topology](S2_TOPOLOGY_DESIGN_2026-12-01.md). No privileged namespace creation, traffic generation, packet capture, model integration or enforcement is authorized by this decision.
