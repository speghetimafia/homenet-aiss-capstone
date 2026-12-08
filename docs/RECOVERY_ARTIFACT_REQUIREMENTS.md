# Supported offline demo artifact requirements

The release-ready local demo is intentionally narrower than the full research
repository. A fresh checkout must contain the tracked contracts and fixture,
plus the following three **trusted, ignored** files for the supported Danmini
seed-42 path:

| Relative path | Required SHA-256 |
| --- | --- |
| `experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/raw/Danmini_Doorbell/preprocessor.joblib` | `ec30cab8786cdce26a11810af69e11457d7bb4d879b3f0a38716c21b5e0af014` |
| `experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/raw/Danmini_Doorbell/isolation_forest_primary.joblib` | `465df1ad7e14d79d4a57bbf18a4354cedc932528b8e2237663ed5112569854d6` |
| `experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/raw/Danmini_Doorbell/ae_AE-115-64-32-64-115_seed_42.pt` | `9af8cb5d13b44b6ebfe42316298e43f5a818c70aad6720a86636bceee022439d` |

The tracked freeze manifest is itself pinned by the resolver to
`747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b`. The
canonical 115-feature schema hash is
`5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`; the
freeze ID is `HN-AISS-FREEZE-TRACK-A-20260816-001`.

## Reproducible provisioning

From a clean checkout, install the declared package and use only a trusted
archive containing the original `attempt_001/raw` files:

```sh
python -m pip install -e '.[dev]'
./scripts/homenet-aiss.sh provision \
  --source /absolute/path/to/trusted/attempt_001 \
  --device Danmini_Doorbell --seed 42
./scripts/homenet-aiss.sh verify --mode demo
```

`provision` delegates to the existing manifest/hash-checking helper. It links
complete bytes atomically, never overwrites a different destination, and does
not load models during provisioning. If any source is missing or mismatched,
the command fails closed.

The broader research suite requires additional separately managed inputs and is
not a prerequisite for the supported demo:

* all nine devices, each with a preprocessor, IF model and five AE checkpoints;
* the 18 `research/workloads/rq1-resource/workload_{raw,preprocessed}_*.npz`
  files and their manifest hashes;
* `research/workloads/arm64-portability/portability_fixture_100.npz`;
* the recorded RQ4 preflight and host-provenance bundle.

These files are intentionally ignored and must come from their approved
experiment archives. They are not regenerated, tuned, or committed by the
offline runtime increment.
