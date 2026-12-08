# Phase B6-B1 Parity Validation Attempt History

## Attempt 001 (2026-08-20)
- **Status**: **`INVALID_REFERENCE_ORACLE`**
- **Reason**: The initial oracle harness (`tests/reference/AfterImage.py`) used a simplified paired-value update function (`update_cov(val_A, val_B, timestamp)`) rather than the true upstream event-driven API (`update_cov(ID, v, t)`). Although candidate and test harness agreed 432/432 BIT_EXACT, the oracle was not a faithful representation of the true upstream `ymirsky/Kitsune-py` implementation.
- **Action**: Invalidated prior parity claim, preserved as historical evidence, and initiated corrective Attempt 002.

---

## Attempt 002 (2026-08-20)
- **Status**: **`B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED`**
- **Oracle Source**: Pinned exact upstream `ymirsky/Kitsune-py` commit [`28a654b5813936380d264c0934136efda672174a`](https://github.com/ymirsky/Kitsune-py/blob/28a654b5813936380d264c0934136efda672174a/AfterImage.py).
- **Provenance**:
  - `raw_upstream_bytes_sha256`: `baff6a4e490ced5c56eafdba49421b46040f9fb1b3bf268a5030aeb5cefc3836`
  - `local_reference_file_sha256`: `2046762b3db4abe92bcb792be78a5a2c30e086fddb0ba9687feb550f01738c42`
  - `exact_byte_match`: `false` (whitespace normalized)
  - `semantic_source_match`: `true`
- **Event Model**: Single-event event-driven updates (`insert(v, t)` on 1D stats triggering `update_cov(ID, v, t)` on linked covariance objects after each individual packet event).
- **Parity Result**: Evaluated across single-stream, paired asymmetric, out-of-order, equal-timestamp, and multi-lambda event sequences. All primitive outputs evaluated against true upstream reference oracle after every single event (674 evaluations, max relative error = 3.6e-14 vs predeclared rtol=1e-12).
