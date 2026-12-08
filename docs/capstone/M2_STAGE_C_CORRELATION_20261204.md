# M2 Stage-C packet/action/session correlation

Experiment: `HN-AISS-M2-STAGE-C-20261204-puzzl7cv`
Implementation commit: `2756eb1302948b4527fd021100a3c748ddae3c15`

The provider intentionally records payload digests rather than raw payloads.
The source client payloads, their SHA-256 values, the sealed interaction JSONL,
and the action receipts therefore provide an independently checkable link
without asserting malicious ground truth. `ground_truth` is `UNKNOWN` for all
rows.

| Source payload | Path | Interaction/session | Action receipt | Result |
|---|---:|---|---|---|
| `ssh-direct\n` / `8a196b3fa022d2d5f11b757b5ffe8e963c5c5c9fb296bd33e6d98d677e22b56b` | receiver `2222` | event `37b387e796b7478a9368`, session `cb006a4a698b405b925d` | none (direct listener proof) | banner received |
| `telnet-direct\n` / `65efbcd66b4995e4557fbc57929d0e95f347ac2ca0c5c4de99bcef3b61c02007` | receiver `2323` | event `ae819fb5b8984fddaa8b`, session `12e99127f7b54428adc6` | none (direct listener proof) | banner received |
| `http-direct\n` / `a65017654fc0bafa8db3f38fe7da4cc13c891448238c1051c07e4b85e4b43e27` | receiver `8080` | event `1e6bc4f36e7048d6a9d8`, session `1a02cca006494b0aa9c3` | none (direct listener proof) | HTTP response received |
| `ssh-nat\n` / `58967bd1c259732fcea0c68c073151f1c63bb90945733b3e99f70fc710730d93` | source `22` → receiver `2222` | event `eaff0ec5ecda487b8f47`, session `4fc0ca1e3cb54f239e43` | `m2-dnat-manual-ssh`, `M2-EVENT-MANUAL-ssh` | DNAT banner received |
| `telnet-nat\n` / `f3ad560c496abff233a04422f883b21be1e6169dc964c2662e00f2febc2cf416` | source `23` → receiver `2323` | event `2422abb5e12a4cb8a147`, session `e3cd28892f9c44c68492` | `m2-dnat-manual-telnet`, `M2-EVENT-MANUAL-telnet` | DNAT banner received |
| `http-nat\n` / `449434032b7a0a1272c2018e1b4e0c0ec0a05432ac831aa820d7c55aa7e87a18` | source `80` → receiver `8080` | event `bc15ec3f8379422e99b8`, session `0e5809ef5a914521a6f6` | `m2-dnat-manual-http`, `M2-EVENT-MANUAL-http` | DNAT HTTP response received |
| `expiry\n` / `8a896c0b9cbe610fd942b79e7f6cd29b5aad75c40424b0594d0f219fdc786194` | source `23` → receiver `2323` | event `d9a0c36dc57446c0884f`, session `e6fa1aea69224bc1be1f` | `m2-dnat-expiry`, `M2-EVENT-EXPIRY` | response before provider-stop; watchdog later removed table |

Raw interaction evidence: `/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv/deception/interactions.jsonl`
Provider manifest: `/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv/deception/evidence-manifest.json`
Action receipts: `/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv/receipts/`
Watchdog receipt: `/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv/watchdogs/m2-dnat-expiry.json`

This is provenance correlation, not attack confirmation and not detector
correlation. The operational detector was not connected to the action.
