"""Governed Dependence-Aware Resampling and Paired Contrast Statistics for RQ2.

Implements:
1. Benign Moving Block Bootstrap (MBB) with L=100 (non-circular, length truncation)
2. Stratified Subtype-Cluster Bootstrap for Attack traffic
3. Percentile Confidence Intervals (95% CI: [q_0.025, q_0.975], B=2000, linear quantile)
4. Matched Null Test for Delta_UCR with device-level centering prior to resampling
5. Deterministic, keyed RNG stream management using numpy.random.SeedSequence(20260817)

References:
  - research/contracts/rq2-policy-evaluation-contract.json
  - research/amendments/rq2-dependence-aware-resampling-amendment-20260817-002.json
  - research/amendments/rq2-dependence-aware-resampling-amendment-20260817-002.md
  - research/audits/rq2-resampling-amendment-forensic-audit-20260817.md
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Mapping, Sequence
import numpy as np

from homenet_aiss.evaluation.detector_adapter import GOVERNED_AE_SEEDS, GOVERNED_DEVICES
from homenet_aiss.evaluation.policy_metrics import (
    COMBINED_ACS_POPULATION_WEIGHTING,
    DUAL_FAMILY_DEVICES,
    SINGLE_FAMILY_DEVICES,
    canonicalize_family_name,
)

# Governed constants
MASTER_RNG_SEED: Final[int] = 20260817
FORMAL_BLOCK_LENGTH_L: Final[int] = 100
FORMAL_BOOTSTRAP_REPLICATES_B: Final[int] = 2000
FORMAL_QUANTILE_METHOD: Final[str] = "linear"
AMENDMENT_ID: Final[str] = "AMEND-RQ2-STAT-20260817-002"

ANALYSIS_TYPE_CODES: Final[dict[str, int]] = {
    "benign_mbb_ucr": 101,
    "benign_null_ucr": 102,
    "attack_cluster_acr": 201,
    "benign_mbb_acs": 301,
    "attack_cluster_acs": 302,
}

DEVICE_CODES: Final[dict[str, int]] = {
    device_name: idx for idx, device_name in enumerate(GOVERNED_DEVICES)
}

FAMILY_CODES: Final[dict[str, int]] = {
    "Gafgyt": 1,
    "Mirai": 2,
}


def get_child_rng(
    master_seed: int,
    analysis_type: str,
    ae_seed: int,
    device_name: str,
    replicate_index: int = 0,
    stratum_code: int = 0,
) -> np.random.Generator:
    """Derives a deterministic, keyed child RNG from master seed and analysis context."""
    if analysis_type not in ANALYSIS_TYPE_CODES:
        raise ValueError(f"Unknown analysis_type '{analysis_type}'. Governed: {list(ANALYSIS_TYPE_CODES.keys())}")
    if ae_seed not in GOVERNED_AE_SEEDS:
        raise ValueError(f"Unknown ae_seed {ae_seed}. Governed: {GOVERNED_AE_SEEDS}")
    if device_name not in DEVICE_CODES:
        raise ValueError(f"Unknown device_name '{device_name}'. Governed: {GOVERNED_DEVICES}")

    entropy = [
        int(master_seed),
        ANALYSIS_TYPE_CODES[analysis_type],
        int(ae_seed),
        DEVICE_CODES[device_name],
        int(stratum_code),
        int(replicate_index),
    ]
    seq = np.random.SeedSequence(entropy)
    return np.random.default_rng(seq)


# ---------------------------------------------------------------------------
# Result Data Structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PercentileConfidenceInterval:
    """95% Percentile Confidence Interval [q_0.025, q_0.975]."""

    lower: float
    upper: float
    confidence_level: float = 0.95
    quantile_method: str = FORMAL_QUANTILE_METHOD

    def __post_init__(self) -> None:
        if not np.isfinite(self.lower) or not np.isfinite(self.upper):
            raise ValueError(f"CI bounds must be finite: [{self.lower}, {self.upper}]")
        if self.lower > self.upper:
            raise ValueError(f"lower bound {self.lower} exceeds upper bound {self.upper}")


@dataclass(frozen=True)
class BenignMBBResult:
    """Result of 95% Percentile Moving Block Bootstrap for Benign Macro Metric."""

    observed_macro: float
    ci_95: PercentileConfidenceInterval
    replicate_macro_values: np.ndarray  # shape (B,), float64
    ae_seed: int
    block_length_L: int = FORMAL_BLOCK_LENGTH_L
    replicates_B: int = FORMAL_BOOTSTRAP_REPLICATES_B

    def __post_init__(self) -> None:
        if len(self.replicate_macro_values) != self.replicates_B:
            raise ValueError(
                f"Expected {self.replicates_B} replicate macro values, got {len(self.replicate_macro_values)}"
            )


@dataclass(frozen=True)
class MatchedNullTestResult:
    """Result of Matched Null Test for Delta_UCR."""

    observed_macro: float
    p_value: float | None
    null_macro_values: np.ndarray  # shape (B,), float64
    ae_seed: int
    is_all_zero: bool
    block_length_L: int = FORMAL_BLOCK_LENGTH_L
    replicates_B: int = FORMAL_BOOTSTRAP_REPLICATES_B
    interpretation: str = "EVIDENCE_OF_NONZERO_UCR_REDUCTION_UNDER_PREDECLARED_POLICY"

    def __post_init__(self) -> None:
        if len(self.null_macro_values) != self.replicates_B:
            raise ValueError(
                f"Expected {self.replicates_B} null macro values, got {len(self.null_macro_values)}"
            )


@dataclass(frozen=True)
class AttackClusterBootstrapResult:
    """Result of 95% Percentile Stratified Subtype-Cluster Bootstrap for Attack Macro Metric."""

    observed_macro: float
    ci_95: PercentileConfidenceInterval
    replicate_macro_values: np.ndarray  # shape (B,), float64
    ae_seed: int
    replicates_B: int = FORMAL_BOOTSTRAP_REPLICATES_B
    limitation_note: str = (
        "Quantifies uncertainty induced by governed subtype-cluster composition. "
        "Does not estimate within-subtype between-capture variability."
    )

    def __post_init__(self) -> None:
        if len(self.replicate_macro_values) != self.replicates_B:
            raise ValueError(
                f"Expected {self.replicates_B} replicate macro values, got {len(self.replicate_macro_values)}"
            )


# ---------------------------------------------------------------------------
# Low-Level Sampling Primitives
# ---------------------------------------------------------------------------

def generate_moving_block_indices(
    n: int,
    L: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Generates 1D array of resampled indices for a sequence of length n using MBB with block length L.

    Rules:
      - Valid block start indices: 0 ... n - L (inclusive).
      - K = ceil(n / L) block starts sampled with replacement uniformly.
      - Non-circular: blocks are contiguous slices [start, start + L).
      - Order is preserved within each block.
      - Blocks concatenated in sampled order and truncated to exactly n indices.
    """
    if n < L:
        raise ValueError(f"Sequence length n={n} must be >= block length L={L}")
    if L <= 0:
        raise ValueError(f"Block length L={L} must be positive")

    num_valid_starts = n - L + 1
    k_blocks = (n + L - 1) // L

    start_indices = rng.integers(0, num_valid_starts, size=k_blocks)

    # Construct indices array
    offsets = np.arange(L, dtype=np.int64)
    # Shape: (k_blocks, L) -> flattened -> truncated to n
    block_indices = (start_indices[:, None] + offsets[None, :]).ravel()[:n]
    return block_indices


def resample_moving_blocks_1d(
    series: np.ndarray,
    L: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Resamples a 1D float64 series using non-circular Moving Block Bootstrap."""
    if series.ndim != 1:
        raise ValueError(f"series must be 1-dimensional, got shape {series.shape}")
    if not np.issubdtype(series.dtype, np.floating):
        series = series.astype(np.float64)
    if not np.all(np.isfinite(series)):
        raise ValueError("series contains NaN or infinite values")

    n = len(series)
    indices = generate_moving_block_indices(n, L, rng)
    return series[indices]


def compute_percentile_ci(
    bootstrap_distribution: np.ndarray,
    confidence_level: float = 0.95,
    method: str = FORMAL_QUANTILE_METHOD,
) -> PercentileConfidenceInterval:
    """Computes two-sided percentile confidence interval from bootstrap distribution."""
    if len(bootstrap_distribution) == 0:
        raise ValueError("bootstrap_distribution cannot be empty")
    if not np.all(np.isfinite(bootstrap_distribution)):
        raise ValueError("bootstrap_distribution contains non-finite values")

    alpha = 1.0 - confidence_level
    q_low = alpha / 2.0
    q_high = 1.0 - (alpha / 2.0)

    quantiles = np.quantile(bootstrap_distribution, [q_low, q_high], method=method)
    return PercentileConfidenceInterval(
        lower=float(quantiles[0]),
        upper=float(quantiles[1]),
        confidence_level=confidence_level,
        quantile_method=method,
    )


# ---------------------------------------------------------------------------
# Benign MBB Pipeline
# ---------------------------------------------------------------------------

def run_benign_moving_block_bootstrap(
    device_series: Mapping[str, Sequence[float] | np.ndarray],
    ae_seed: int,
    analysis_type: str = "benign_mbb_ucr",
    block_length_L: int = FORMAL_BLOCK_LENGTH_L,
    replicates_B: int = FORMAL_BOOTSTRAP_REPLICATES_B,
    master_seed: int = MASTER_RNG_SEED,
    formal_mode: bool = True,
) -> BenignMBBResult:
    """Runs 95% Percentile Moving Block Bootstrap across the 9 governed devices.

    Parameters:
      device_series: mapping from device_name to 1D sequence of row differences (e.g. d_UCR).
      ae_seed: AE realization seed (one of 42, 1337, 2026, 7, 99).
      analysis_type: 'benign_mbb_ucr' or 'benign_mbb_acs'.
      block_length_L: block length (strictly 100 in formal mode).
      replicates_B: replicate count (strictly 2000 in formal mode).
      master_seed: master RNG seed (strictly 20260817 in formal mode).
      formal_mode: if True, validates exact 9 devices, seeds, and parameter locks.
    """
    if formal_mode:
        if block_length_L != FORMAL_BLOCK_LENGTH_L:
            raise ValueError(f"Formal mode requires L={FORMAL_BLOCK_LENGTH_L}, got {block_length_L}")
        if replicates_B != FORMAL_BOOTSTRAP_REPLICATES_B:
            raise ValueError(f"Formal mode requires B={FORMAL_BOOTSTRAP_REPLICATES_B}, got {replicates_B}")
        if master_seed != MASTER_RNG_SEED:
            raise ValueError(f"Formal mode requires master_seed={MASTER_RNG_SEED}, got {master_seed}")
        if ae_seed not in GOVERNED_AE_SEEDS:
            raise ValueError(f"Unknown ae_seed {ae_seed}. Governed: {GOVERNED_AE_SEEDS}")
        missing_devs = set(GOVERNED_DEVICES) - set(device_series.keys())
        if missing_devs:
            raise ValueError(f"Formal mode requires all 9 devices, missing: {missing_devs}")

    devices = [d for d in GOVERNED_DEVICES if d in device_series] if formal_mode else list(device_series.keys())
    if not devices:
        raise ValueError("No devices provided for benign bootstrap")

    # Validate and convert series
    clean_series: dict[str, np.ndarray] = {}
    device_means: list[float] = []
    for d in devices:
        arr = np.asarray(device_series[d], dtype=np.float64)
        if len(arr) < block_length_L:
            raise ValueError(
                f"Device '{d}' sequence length {len(arr)} is less than block length L={block_length_L}"
            )
        if not np.all(np.isfinite(arr)):
            raise ValueError(f"Device '{d}' sequence contains NaN or inf")
        clean_series[d] = arr
        device_means.append(float(np.mean(arr)))

    # Equal-device unweighted macro observed statistic
    observed_macro = float(np.mean(device_means))

    # Resample replicates
    replicate_macro_values = np.zeros(replicates_B, dtype=np.float64)

    # For deterministic reproducibility, instantiate per-device child RNG
    device_rngs = {
        d: get_child_rng(
            master_seed=master_seed,
            analysis_type=analysis_type,
            ae_seed=ae_seed,
            device_name=d,
        )
        for d in devices
    }

    # Pre-generate block indices for all replicates per device
    device_resampled_means = np.zeros((len(devices), replicates_B), dtype=np.float64)
    for dev_idx, d in enumerate(devices):
        arr = clean_series[d]
        rng = device_rngs[d]
        n = len(arr)
        for b in range(replicates_B):
            idx = generate_moving_block_indices(n, block_length_L, rng)
            device_resampled_means[dev_idx, b] = np.mean(arr[idx])

    # Unweighted equal-device macro across devices for each replicate
    replicate_macro_values = np.mean(device_resampled_means, axis=0)

    ci_95 = compute_percentile_ci(replicate_macro_values, confidence_level=0.95, method=FORMAL_QUANTILE_METHOD)

    return BenignMBBResult(
        observed_macro=observed_macro,
        ci_95=ci_95,
        replicate_macro_values=replicate_macro_values,
        ae_seed=ae_seed,
        block_length_L=block_length_L,
        replicates_B=replicates_B,
    )


# ---------------------------------------------------------------------------
# Matched Null Test Pipeline
# ---------------------------------------------------------------------------

def run_matched_null_test_ucr(
    device_series: Mapping[str, Sequence[float] | np.ndarray],
    ae_seed: int,
    block_length_L: int = FORMAL_BLOCK_LENGTH_L,
    replicates_B: int = FORMAL_BOOTSTRAP_REPLICATES_B,
    master_seed: int = MASTER_RNG_SEED,
    formal_mode: bool = True,
) -> MatchedNullTestResult:
    """Runs the governed Matched Null Test for Delta_UCR.

    Protocol:
      1. Compute device mean bar_d_d,s = mean(d_i,s).
      2. Center row differences BEFORE resampling: d_i,s,null = d_i,s - bar_d_d,s.
      3. Apply MBB with L=100 to null-centered series independently per device.
      4. Compute null macro statistic for replicate b: T_b,null = (1/9) * sum_d mean(resampled null).
      5. One-sided left-tail p-value: p = (1 + count(T_b,null <= T_obs)) / (B + 1).

    Special cases:
      - All observed differences exactly zero: p = 1.0.
      - No usable units: p = None.
    """
    if formal_mode:
        if block_length_L != FORMAL_BLOCK_LENGTH_L:
            raise ValueError(f"Formal mode requires L={FORMAL_BLOCK_LENGTH_L}, got {block_length_L}")
        if replicates_B != FORMAL_BOOTSTRAP_REPLICATES_B:
            raise ValueError(f"Formal mode requires B={FORMAL_BOOTSTRAP_REPLICATES_B}, got {replicates_B}")
        if master_seed != MASTER_RNG_SEED:
            raise ValueError(f"Formal mode requires master_seed={MASTER_RNG_SEED}, got {master_seed}")
        if ae_seed not in GOVERNED_AE_SEEDS:
            raise ValueError(f"Unknown ae_seed {ae_seed}. Governed: {GOVERNED_AE_SEEDS}")
        missing_devs = set(GOVERNED_DEVICES) - set(device_series.keys())
        if missing_devs:
            raise ValueError(f"Formal mode requires all 9 devices, missing: {missing_devs}")

    devices = [d for d in GOVERNED_DEVICES if d in device_series] if formal_mode else list(device_series.keys())
    if not devices:
        return MatchedNullTestResult(
            observed_macro=0.0,
            p_value=None,
            null_macro_values=np.zeros(replicates_B, dtype=np.float64),
            ae_seed=ae_seed,
            is_all_zero=False,
            block_length_L=block_length_L,
            replicates_B=replicates_B,
        )

    # Validate and check all-zero condition
    all_zero = True
    clean_series: dict[str, np.ndarray] = {}
    null_centered_series: dict[str, np.ndarray] = {}
    device_means: list[float] = []

    for d in devices:
        arr = np.asarray(device_series[d], dtype=np.float64)
        if len(arr) < block_length_L:
            raise ValueError(
                f"Device '{d}' sequence length {len(arr)} is less than block length L={block_length_L}"
            )
        if not np.all(np.isfinite(arr)):
            raise ValueError(f"Device '{d}' sequence contains NaN or inf")
        clean_series[d] = arr
        mean_d = float(np.mean(arr))
        device_means.append(mean_d)

        if not np.all(arr == 0.0):
            all_zero = False

        # Center row-level paired differences BEFORE resampling
        centered = arr - mean_d
        null_centered_series[d] = centered

    observed_macro = float(np.mean(device_means))

    if all_zero:
        return MatchedNullTestResult(
            observed_macro=0.0,
            p_value=1.0,
            null_macro_values=np.zeros(replicates_B, dtype=np.float64),
            ae_seed=ae_seed,
            is_all_zero=True,
            block_length_L=block_length_L,
            replicates_B=replicates_B,
        )

    # Child RNGs for null test
    device_rngs = {
        d: get_child_rng(
            master_seed=master_seed,
            analysis_type="benign_null_ucr",
            ae_seed=ae_seed,
            device_name=d,
        )
        for d in devices
    }

    # MBB over null-centered series
    device_null_means = np.zeros((len(devices), replicates_B), dtype=np.float64)
    for dev_idx, d in enumerate(devices):
        arr_null = null_centered_series[d]
        rng = device_rngs[d]
        n = len(arr_null)
        for b in range(replicates_B):
            idx = generate_moving_block_indices(n, block_length_L, rng)
            device_null_means[dev_idx, b] = np.mean(arr_null[idx])

    null_macro_values = np.mean(device_null_means, axis=0)

    # One-sided left-tail p-value formula: (1 + count(T_b_null <= T_obs)) / (B + 1)
    # Using float64 precision and tolerance for exact numerical boundary
    count_le = int(np.sum(null_macro_values <= observed_macro + 1e-15))
    p_value = float(1 + count_le) / float(replicates_B + 1)

    return MatchedNullTestResult(
        observed_macro=observed_macro,
        p_value=p_value,
        null_macro_values=null_macro_values,
        ae_seed=ae_seed,
        is_all_zero=False,
        block_length_L=block_length_L,
        replicates_B=replicates_B,
    )


# ---------------------------------------------------------------------------
# Attack Stratified Subtype-Cluster Bootstrap Pipeline
# ---------------------------------------------------------------------------

def run_attack_cluster_bootstrap(
    device_family_subtypes: Mapping[str, Mapping[str, Mapping[str, float]]],
    ae_seed: int,
    analysis_type: str = "attack_cluster_acr",
    replicates_B: int = FORMAL_BOOTSTRAP_REPLICATES_B,
    master_seed: int = MASTER_RNG_SEED,
    formal_mode: bool = True,
) -> AttackClusterBootstrapResult:
    """Runs 95% Percentile Stratified Subtype-Cluster Bootstrap for Attack Macro Metric.

    Input structure:
      device_family_subtypes[device_name][family_name][subtype_name] = subtype_mean_metric

    Sufficient-Statistic Optimization:
      Because primary attack aggregation equal-weights subtypes within each family,
      resampling subtype clusters with replacement is mathematically identical to
      sampling subtype cluster means with replacement.

    Weighting hierarchy:
      - Subtypes: equal weighting within family.
      - Families: 50/50 for dual-family devices; 100% Gafgyt for single-family devices.
      - Devices: unweighted arithmetic macro mean (1/9 per device).
    """
    if formal_mode:
        if replicates_B != FORMAL_BOOTSTRAP_REPLICATES_B:
            raise ValueError(f"Formal mode requires B={FORMAL_BOOTSTRAP_REPLICATES_B}, got {replicates_B}")
        if master_seed != MASTER_RNG_SEED:
            raise ValueError(f"Formal mode requires master_seed={MASTER_RNG_SEED}, got {master_seed}")
        if ae_seed not in GOVERNED_AE_SEEDS:
            raise ValueError(f"Unknown ae_seed {ae_seed}. Governed: {GOVERNED_AE_SEEDS}")
        missing_devs = set(GOVERNED_DEVICES) - set(device_family_subtypes.keys())
        if missing_devs:
            raise ValueError(f"Formal mode requires all 9 devices, missing: {missing_devs}")

    devices = [d for d in GOVERNED_DEVICES if d in device_family_subtypes] if formal_mode else list(device_family_subtypes.keys())
    if not devices:
        raise ValueError("No devices provided for attack bootstrap")

    # 1. Compute Observed Macro Statistic
    observed_device_values: list[float] = []
    for d in devices:
        fam_dict = device_family_subtypes[d]
        if d in SINGLE_FAMILY_DEVICES:
            # Single-family: 100% Gafgyt
            gaf_subtypes = fam_dict.get("Gafgyt") or fam_dict.get("gafgyt")
            if not gaf_subtypes:
                raise ValueError(f"Single-family device '{d}' missing required Gafgyt subtypes")
            sub_vals = [float(v) for v in gaf_subtypes.values()]
            observed_device_values.append(float(np.mean(sub_vals)))
        else:
            # Dual-family: 50/50 Gafgyt and Mirai
            gaf_subtypes = fam_dict.get("Gafgyt") or fam_dict.get("gafgyt")
            mir_subtypes = fam_dict.get("Mirai") or fam_dict.get("mirai")
            if not gaf_subtypes or not mir_subtypes:
                raise ValueError(f"Dual-family device '{d}' requires both Gafgyt and Mirai, found: {list(fam_dict.keys())}")
            gaf_mean = float(np.mean(list(gaf_subtypes.values())))
            mir_mean = float(np.mean(list(mir_subtypes.values())))
            observed_device_values.append(0.5 * gaf_mean + 0.5 * mir_mean)

    observed_macro = float(np.mean(observed_device_values))

    # 2. Resample Replicates
    # For each device and family, resample subtype values with replacement
    device_replicate_values = np.zeros((len(devices), replicates_B), dtype=np.float64)

    for dev_idx, d in enumerate(devices):
        fam_dict = device_family_subtypes[d]
        if d in SINGLE_FAMILY_DEVICES:
            gaf_subtypes = fam_dict.get("Gafgyt") or fam_dict.get("gafgyt")
            assert gaf_subtypes is not None
            sub_arr = np.array(list(gaf_subtypes.values()), dtype=np.float64)
            m = len(sub_arr)
            rng_gaf = get_child_rng(
                master_seed=master_seed,
                analysis_type=analysis_type,
                ae_seed=ae_seed,
                device_name=d,
                stratum_code=FAMILY_CODES["Gafgyt"],
            )
            # Sample m indices with replacement per replicate
            indices = rng_gaf.integers(0, m, size=(replicates_B, m))
            resampled_gaf_means = np.mean(sub_arr[indices], axis=1)
            device_replicate_values[dev_idx, :] = resampled_gaf_means
        else:
            gaf_subtypes = fam_dict.get("Gafgyt") or fam_dict.get("gafgyt")
            mir_subtypes = fam_dict.get("Mirai") or fam_dict.get("mirai")
            assert gaf_subtypes is not None and mir_subtypes is not None

            gaf_arr = np.array(list(gaf_subtypes.values()), dtype=np.float64)
            mir_arr = np.array(list(mir_subtypes.values()), dtype=np.float64)

            m_gaf = len(gaf_arr)
            m_mir = len(mir_arr)

            rng_gaf = get_child_rng(
                master_seed=master_seed,
                analysis_type=analysis_type,
                ae_seed=ae_seed,
                device_name=d,
                stratum_code=FAMILY_CODES["Gafgyt"],
            )
            rng_mir = get_child_rng(
                master_seed=master_seed,
                analysis_type=analysis_type,
                ae_seed=ae_seed,
                device_name=d,
                stratum_code=FAMILY_CODES["Mirai"],
            )

            idx_gaf = rng_gaf.integers(0, m_gaf, size=(replicates_B, m_gaf))
            idx_mir = rng_mir.integers(0, m_mir, size=(replicates_B, m_mir))

            resampled_gaf_means = np.mean(gaf_arr[idx_gaf], axis=1)
            resampled_mir_means = np.mean(mir_arr[idx_mir], axis=1)

            device_replicate_values[dev_idx, :] = 0.5 * resampled_gaf_means + 0.5 * resampled_mir_means

    # Equal-device unweighted macro across devices
    replicate_macro_values = np.mean(device_replicate_values, axis=0)

    ci_95 = compute_percentile_ci(replicate_macro_values, confidence_level=0.95, method=FORMAL_QUANTILE_METHOD)

    return AttackClusterBootstrapResult(
        observed_macro=observed_macro,
        ci_95=ci_95,
        replicate_macro_values=replicate_macro_values,
        ae_seed=ae_seed,
        replicates_B=replicates_B,
    )


# ---------------------------------------------------------------------------
# Combined ACS Safeguard
# ---------------------------------------------------------------------------

def run_combined_acs_bootstrap(*args, **kwargs) -> None:
    """Explicitly blocks combined ACS bootstrap because cross-population weighting is not defined."""
    raise ValueError(
        f"Combined ACS bootstrap is prohibited: COMBINED_ACS_POPULATION_WEIGHTING='{COMBINED_ACS_POPULATION_WEIGHTING}'."
    )
