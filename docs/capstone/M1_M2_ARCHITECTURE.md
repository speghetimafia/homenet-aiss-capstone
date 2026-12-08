# M1/M2 architecture and isolation boundary

The normal service path remains rootless and non-enforcing. A separately
gated disposable-lab path now supports a receiver-namespace listener and an
owner-scoped DNAT action; it does not authorize a production worker, public
honeypot, or protected-network redirect.

```mermaid
flowchart LR
  P[B5 packet observation] --> W[18-feature window]
  W --> D[Operational IF score]
  D --> Q[Policy proposal]
  Q --> G[ActionGateway]
  G --> S[SIMULATED_OFFLINE receipt]
  G -. separately authorized .-> X[S8 worker / namespace executor]

  I[Loopback SSH/Telnet/HTTP provider] --> E[Append-only hashed evidence]
  E --> A[Read-only deception API]
  Q -. event correlation only .-> I
  R[Typed DNAT proposal] -. separately authorized .-> G
```

## Trust boundaries

- The operational detector and FastAPI processes are non-privileged and can
  emit only typed proposals or simulated receipts.
- The S8 worker remains a separate supervised boundary. It requires a fresh,
  action-specific namespace identity, interface scope, TTL, watchdog and
  rollback authorization. This prompt does not supply that authorization.
- The rootless deception provider binds to `127.0.0.1` only. The
  `NamespaceDeceptionProvider` is a separately authorized lab process that
  verifies its receiver namespace inode before binding `10.250.42.20` on
  allowlisted ports; neither provider executes commands.
- Deception evidence uses `UNKNOWN` ground truth unless an independent
  operator-controlled label is supplied. Interaction is not automatically an
  attack finding and is never fed into trusted-benign training.
- `RedirectProposal` rejects host-like interfaces, unapproved destinations or
  ports, unbounded TTLs, namespace mismatches and missing authorization. The
  default gateway is `DRY_RUN` with `NO_NETWORK_EFFECT`; `LAB_EXECUTE` is
  limited to the gateway `ha-gs` DNAT transport and requires an independent
  watchdog.

## Residual threat model

The loopback provider remains a rehearsal and is not an isolated honeypot.
The bounded Stage-C run proved the namespace-local listener and DNAT action
layer only; it did not establish malicious ground truth, detector
effectiveness, public exposure, or autonomous response.
