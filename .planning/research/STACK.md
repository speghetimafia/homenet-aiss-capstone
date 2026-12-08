# Technology Stack: HomeNet-AiSS

**Dimension:** Stack  
**Researched:** 2026-08-14  
**Confidence:** MEDIUM — primary documentation was checked, but every image, wheel, and kernel capability still needs a Nano hardware smoke test.

## Recommendation

Build a **CPU-first, single-node Python pipeline** in a pinned arm64 container, while keeping the two operations that must touch the gateway—packet capture and network enforcement—in two tiny, host-native adapters. Use NVIDIA JetPack only as the hardware/driver boundary, not as the application dependency manager. This is the most reproducible and least risky fit for a Jetson Nano 4GB: it avoids a GPU framework and a distributed platform before evidence shows either is necessary.

The unavoidable platform fact is that Jetson Nano is supported only through **JetPack 4.6.6 / Jetson Linux R32.7.6**, NVIDIA's final JetPack 4 release for Nano. Treat that host as frozen legacy infrastructure: exact-release it, keep it off the public Internet where feasible, and record its L4T/kernel version in every run manifest. Do not design around JetPack 5/6-only packages or Orin-only container guides.

## Recommended Stack

| Layer | Recommendation | Why it fits this project |
|---|---|---|
| Jetson host | **JetPack 4.6.6 / Jetson Linux R32.7.6** | This is the final NVIDIA-supported Nano release. It supplies the matched kernel, NIC drivers, CUDA 10.2-era libraries, and NVIDIA container-runtime packages. |
| Application runtime | **arm64 Linux container, CPython 3.11, pinned by image digest** | A CPU-only container decouples research code from JetPack 4's old userland while retaining the Nano host kernel. Pin its digest and all Python hashes; do not use a floating `latest` image. |
| Service orchestration | **Docker Engine + Compose Specification (`docker compose`)** | One checked-in `compose.yaml` makes the test stack, volumes, networks, and service versions reconstructible without Kubernetes. Verify the chosen Compose CLI on the Nano during environment setup. |
| Capture adapter | **libpcap + Scapy 2.6.x** | Scapy has the needed live/offline capture API and BPF support. It is appropriate for a controlled research gateway if capture uses a narrow kernel BPF filter, `store=False`, and emits compact records immediately. |
| Flow construction | **Project-owned bounded Python flow aggregator** using standard-library `ipaddress`, `dataclasses`, `asyncio`, and monotonic timestamps | Flow semantics are a research-controlled boundary; a small explicit implementation is easier to validate against PCAP replay than a heavyweight external flow engine. It must cap active-flow cardinality and expire state deterministically. |
| Numerical/ML baseline | **NumPy + SciPy + scikit-learn 1.3.2**, lock all arm64 wheels/hashes after the target build | `IsolationForest` is stable and CPU-suitable for the primary detector. scikit-learn 1.3.2 requires Python 3.8+, so Python 3.11 remains within its documented floor. Keep inference single-process by default and cap estimator count/jobs by measured Nano memory and latency, not assumptions. |
| Model persistence | **joblib** only for scikit-learn artifacts, with a JSON model card/feature-schema hash beside every artifact | It is the native persistence path for the baseline. Never load an untrusted joblib/pickle artifact; artifacts are local experiment outputs, not external uploads. |
| Evidence and metadata | **SQLite 3, local volume, WAL mode** | It is sufficient for experiment manifests, decisions, action receipts, summarized flows, and links to immutable files. WAL permits concurrent local readers with one writer and avoids operating a database server on 4GB RAM. Keep raw PCAP/JSONL as append-only files rather than inserting packets into SQLite. |
| Event transport | **In-process bounded `asyncio.Queue` initially**; **Redis Streams 7.x only if process isolation is proven necessary** | A single process removes an always-on cache server and a new failure mode. Redis Streams is a good later boundary between independently restarted components, but is not justified for the initial reproducibility artifact. |
| Policy/control API | **No API in the minimum experiment path**. If an operator/control endpoint is needed, add **FastAPI** and Uvicorn as a loopback-only, pinned optional service. | The research pipeline does not need a web service to run. FastAPI gives typed local control endpoints and OpenAPI when needed, but its pre-1.0 minor releases must be pinned and tested as a set. |
| Network action | **A minimal, auditable host action agent** using **`iptables` on JetPack 4** for BLOCK/CONTAIN and **`tc`** for RATE_LIMIT | Firewall/routing changes require host privileges and must not be granted to the detector container. `iptables` is the conservative compatibility backend for the legacy Nano host; `tc` Token Bucket Filter is the right primitive for shaping. Add an nftables backend only after rules and Docker interaction have been verified on the exact L4T kernel. |
| Deception | **Cowrie as a separate optional container or separate arm64 host**, pinned and isolated | Cowrie gives SSH/Telnet interaction evidence without coupling it to detector training. Current Cowrie requires Python 3.10+, so it must use its own compatible image/build. Make it an explicit experiment profile, not a required service for baseline detection/policy runs. |
| Observability/reproducibility | **structured JSONL + SQLite manifest + PCAP/Parquet-or-CSV derived datasets + container/image/package hashes** | This keeps raw, derived, and decision evidence distinct. Add no ELK, MLflow, or Prometheus stack until a concrete analysis/operations need is demonstrated. |
| Tests | **pytest + PCAP fixtures + golden flow/action/deception-event fixtures** | Replayable tests are more valuable than live-network tests for preserving scientific behavior through changes. |

## Boundary and Deployment Shape

```text
JetPack 4.6.6 host (Nano)
  ├─ capture adapter: libpcap/Scapy, read-only capture capability
  ├─ action agent: iptables/tc, narrow privileged interface, append-only receipts
  ├─ Docker/Compose
  │    └─ analysis container: flow aggregation → detectors → risk/policy → SQLite/JSONL
  └─ optional isolated Cowrie service (or a separate testbed host)
```

The detector/policy container must never receive unrestricted `NET_ADMIN`, the Docker socket, or shell access to the host. The action agent accepts a small typed action request and returns an immutable receipt containing the rule identifier, before/after state, timestamp, and result. This separation supports reproducibility and prevents a model bug from becoming arbitrary host control.

## Component-Specific Guidance

### Packet capture and flows

Use Scapy as the capture/read-PCAP adapter, not as an in-memory packet archive. Apply BPF in the kernel, request only IP/TCP/UDP/ARP fields needed for the eventual locked schema, disable packet storage, and release packet objects after updating flow state. Scapy itself notes that OS-side BPF filtering is faster and that asynchronous sniffing does not automatically improve performance.

Do not adopt Zeek, Suricata, PyShark/TShark, or nfstream/nDPI as the default first stack. They are good products, but each adds a daemon, a native parser/ABI, an external schema, or a large runtime cost exactly where the project needs a stable, research-owned feature boundary. They remain useful validation comparators or later ingestion alternatives—not core dependencies.

### Detection and optional neural path

Use scikit-learn `IsolationForest` for the primary classical detector and preserve the estimator, seed, feature schema, scaler, threshold-selection input ID, and package lock with every saved model. Do not assume `n_jobs=-1` is faster on this workload: for small scoring batches scikit-learn documents that parallel scoring may be slower.

Do **not** put PyTorch, TensorFlow, CUDA, TensorRT, or ONNX Runtime in the baseline image. An optional autoencoder needs its own Nano-compatible image pinned to the exact JetPack/CUDA line and a measured RAM/latency budget. This is a phase-specific stack decision after the methodology has declared the neural comparison; it is not a prerequisite for detector consensus.

### Local evidence storage

Enable SQLite WAL only on a local Docker volume or host filesystem. WAL supports concurrent readers with one writer on the same machine, but does not work over a network filesystem; long readers can also stop checkpoint completion and allow the WAL to grow. Serialize writes through one repository/writer task, close read transactions promptly, include `-wal` and `-shm` files in live-consistent backups, and record checkpoint health.

Store:

- immutable raw PCAP and honeypot JSON logs as files with checksums;
- normalized flow/action/decision records as JSONL or a versioned columnar export;
- SQLite rows for indexes, run manifests, configuration IDs, model IDs, policy decisions, action receipts, and evaluation links.

### Network actions

Use exact policy vocabulary in the implementation and artifacts: `MONITOR`, `RATE_LIMIT`, `BLOCK`/`CONTAIN`, and `REDIRECT`. An `iptables` DROP is a block/contain action, not VLAN isolation. The action agent should make rules idempotent, time-bounded, tagged with an experiment/action ID, and able to reconcile/remove only rules it owns. Apply `tc` only for rate limiting; it is a traffic shaper, not an isolation control.

Begin with `iptables` on this host because Nano's supported JetPack line is legacy. `nftables` is the strategic Linux direction, but it is not the conservative default until the specific R32.7.6 kernel, Docker interaction, and rollback semantics have passed fixture and hardware tests.

### Deception

Cowrie is appropriate for the SSH/Telnet deception profile because it emits structured event logs and has a documented container path. It is not a lightweight dependency on the Nano by default: current Cowrie requires Python 3.10+ and its image must be verified for arm64 before inclusion. Run it unprivileged with a dedicated writable state volume, no host-network mode, a constrained port mapping, and an explicit log bridge. Its observations are adversarial evidence—not benign training data.

## Alternatives Considered

| Category | Recommended | Alternative | Why not the alternative now |
|---|---|---|---|
| Runtime | CPU-first CPython container | Native JetPack Python environment | JetPack 4 userland is old; native dependency resolution makes reproducibility and current package support worse. |
| ML | scikit-learn IsolationForest baseline | PyTorch/TensorFlow autoencoder first | GPU frameworks consume scarce RAM, bind to the legacy CUDA stack, and introduce a separate experimental variable before a classical baseline is established. |
| Capture/features | Scapy + explicit flow code | Zeek, Suricata, TShark, nfstream/nDPI | Valuable later, but add heavyweight processes/native ABIs and externally defined schemas before the research feature schema is locked. |
| Persistence | SQLite WAL + files | PostgreSQL/TimescaleDB | A server database increases RAM, operations, backup, and versioned-state burden without solving an initial single-node need. |
| Eventing | bounded in-process queue | Redis Streams from day one | Redis is justified only when independently deployable/restartable services are a demonstrated requirement. |
| Firewall backend | `iptables` + `tc` | nftables-only | nftables is a reasonable future backend, but exact behavior on the final Nano L4T release needs verification first. |
| API | optional FastAPI loopback control plane | dashboard/cloud control plane | No web UI or remote API is needed to run defensible experiments. |
| Honeypot | optional isolated Cowrie | full ELK/Cowrie/agent stack | Centralized analytics is oversized for a Nano and obscures the evidence path; retain Cowrie logs locally first. |
| Orchestration | Docker Compose | Kubernetes, k3s | Explicitly outside scope and disproportionate for one Nano research node. |

## Dependency and Image Policy

The implementation should create a **hardware-verified lock**, not claim universal compatibility in advance:

1. Pin JetPack/L4T version, kernel release, Docker/Compose versions, and CPU architecture in `environment.json`.
2. Build the analysis image for `linux/arm64`; pin the base-image digest and record the resulting image digest.
3. Generate a hash-locked Python requirements file from a clean arm64 build. Do not reuse an x86 lock blindly where native wheels differ.
4. Run a Nano smoke test covering offline PCAP replay, live BPF capture, SQLite WAL writes/checkpoints, model load/score, and action-agent dry-run/reconciliation.
5. Record only measured resource results in later experiment artifacts; this stack recommendation makes no performance claim.

## Explicit Non-Recommendations for the Baseline

- No Kubernetes/k3s, Kafka, Elasticsearch, Grafana, Prometheus, MLflow, DVC, or cloud SIEM.
- No GPU dependency and no preselected autoencoder framework.
- No root or broad network-admin capability in the detector/policy container.
- No raw packets stored in Redis or SQLite.
- No Docker `latest` tags, unpinned Python minor releases, implicit model serialization formats, or mutable public dataset copies.
- No ARP-spoof capture path, active scanning core, or claims that a firewall DROP is VLAN isolation.

## Sources and Confidence Notes

All findings below are **MEDIUM confidence**: sources are first-party/official and cross-checked where material, but arm64 image/wheel availability and host-kernel rule behavior remain hardware-specific verification items.

- [NVIDIA JetPack archive](https://developer.nvidia.com/embedded/jetpack-archive) — JetPack 4.6.6/L4T 32.7.6 lists Jetson Nano support.
- [NVIDIA JetPack 4.6.6 final-release notice](https://forums.developer.nvidia.com/t/announcing-end-of-life-for-nvidia-jetpack-4-with-the-release-of-jetpack-4-6-6/314300) — identifies 4.6.6 as the final recommended Nano release.
- [NVIDIA JetPack 4 package documentation](https://docs.nvidia.com/jetson/jetpack/4.6/install-jetpack/index.html) — documents CUDA-era packages and NVIDIA container-runtime integration for JetPack 4.6.
- [Scapy capture API](https://scapy.readthedocs.io/en/stable/api/scapy.sendrecv.html) and [performance guidance](https://scapy.readthedocs.io/en/stable/usage.html) — `AsyncSniffer`, BPF filtering, and the OS-filtering guidance.
- [scikit-learn 1.3.2 install documentation](https://scikit-learn.org/1.3/install.html) and [IsolationForest API](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html) — Python floor and baseline detector behavior.
- [Docker Compose reference](https://docs.docker.com/reference/compose-file/) — Compose Specification is the recommended compose-file format.
- [SQLite WAL documentation](https://www.sqlite.org/wal.html) — local concurrency, one-writer behavior, checkpointing, and network-filesystem limitation.
- [Linux `tc` Token Bucket Filter manual](https://man7.org/linux/man-pages/man8/tbf.8.html) — rate-shaping primitive.
- [FastAPI versioning guidance](https://fastapi.tiangolo.com/deployment/versions/) — pin a known compatible release rather than allowing moving minor versions.
- [Cowrie installation and Docker documentation](https://docs.cowrie.org/en/stable/README.html) and [current installation requirements](https://docs.cowrie.org/en/stable/INSTALL.html) — container path and Python 3.10+ requirement.

## Research Gaps to Carry Forward

- The project must select a particular arm64 base-image digest and produce the target-native lockfile; generic compatibility cannot prove Nano deployment.
- Measure capture loss, flow-state memory, detector score latency, and concurrent SQLite behavior on the actual gateway topology before setting queue sizes, estimator counts, or rate limits.
- Verify `iptables`, `tc`, and any future nftables rule lifecycle against the exact R32.7.6 kernel and Docker networking setup.
- If the optional autoencoder is admitted after methodology lock, research the exact JetPack-4-compatible framework/container and resource budget then; do not backfill it as a baseline dependency.
- Confirm Cowrie arm64 image/build, port topology, and safe isolation before making deception evidence part of a live experiment profile.
