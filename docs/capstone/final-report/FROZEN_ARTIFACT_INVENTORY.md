# Frozen artifact and workload inventory

The compatible full-suite rerun resolved the five scikit-learn pin failures.
The remaining 33 test failures are caused by unavailable frozen inputs. The
tests repeat those missing inputs across checks, so the 33 failures are not 33
unique files. The complete file-level inventory is the CSV
[`tables/frozen_artifact_inventory.csv`](tables/frozen_artifact_inventory.csv).

Inventory sources and provenance:

- `research/contracts/track-a-freeze-manifest.json` (SHA-256
  `747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b`) defines
  the frozen per-device preprocessor, Isolation Forest, and five AE seed
  artifacts. Three Danmini artifacts are present and hash-verified; the other
  60 manifest entries are missing. No replacement or regeneration was done.
- `research/workloads/arm64-portability/fixture-manifest.json` requires
  `research/workloads/arm64-portability/portability_fixture_100.npz` with
  SHA-256 `76eb57b704b02fdd83ca1a399d6d08fe1211e0549d3b1787d342824ca33f5d48`.
  The file is absent.
- `research/workloads/rq1-resource/workload-manifest.json` requires nine raw
  and nine preprocessed workload fixtures with per-file hashes. All 18 are
  absent in this checkout.
- `research/preflight/rq4-primary/preflight_002/device_workload_manifest.json`
  references the same governed workload files; its preflight contract remains
  unresolved rather than being regenerated.

The CSV records `PRESENT_VERIFIED`, `MISSING`, or `HASH_MISMATCH`, expected and
observed SHA-256 values, exact paths, source manifest, and the prohibition on
substitution. Current inventory totals are 82 governed files: 3 present and
79 missing, with no observed hash mismatch because unavailable files cannot be
reconstructed or verified. The test-level failure count remains 33 because
multiple tests exercise the same missing inputs.
