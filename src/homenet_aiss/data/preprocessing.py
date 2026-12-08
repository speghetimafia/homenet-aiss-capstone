"""7-step fail-safe preprocessing pipeline retaining all 115 schema columns."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from homenet_aiss.core.errors import PreprocessingIntegrityError
from homenet_aiss.data.schema_verifier import SchemaVerifier


class TrackAPreprocessor:
    """Preprocesses 115-feature N-BaIoT streams following the frozen Phase 0 7-step sequence."""

    def __init__(self) -> None:
        self.feature_names: list[str] | None = None
        self.train_medians: np.ndarray | None = None
        self.scaler: StandardScaler | None = None
        self.is_fitted: bool = False

    def fit(self, X_train: pd.DataFrame) -> TrackAPreprocessor:
        """Fits column medians and StandardScaler strictly on BENIGN_TRAIN only."""
        # 1. Schema check & 2. float64 casting & 3. non-finite -> NaN
        cleaned_train = SchemaVerifier.clean_and_validate_dataframe(X_train)
        self.feature_names = list(cleaned_train.columns)

        train_mat = cleaned_train.to_numpy(dtype=np.float64)

        # 4. Train-only median fit
        # Check if any column has all NaNs (no finite values)
        nan_mask = np.isnan(train_mat)
        all_nan_cols = np.all(nan_mask, axis=0)
        if np.any(all_nan_cols):
            bad_indices = np.where(all_nan_cols)[0]
            bad_names = [self.feature_names[i] for i in bad_indices]
            raise PreprocessingIntegrityError(
                f"BENIGN_TRAIN has columns with no finite values: {bad_names}. "
                "Execution halted (inventing replacement values is prohibited)."
            )

        # Compute column medians on finite values
        self.train_medians = np.nanmedian(train_mat, axis=0)

        # 5. Apply median imputation to BENIGN_TRAIN
        imputed_train = np.where(nan_mask, self.train_medians, train_mat)

        # 6. Fit StandardScaler on imputed BENIGN_TRAIN only (retaining all 115 columns)
        self.scaler = StandardScaler(copy=True, with_mean=True, with_std=True)
        self.scaler.fit(imputed_train)

        # Handle zero-variance features (std == 0): set scale_ to 1.0 to retain column
        zero_var_mask = (self.scaler.scale_ == 0.0) | np.isnan(self.scaler.scale_)
        self.scaler.scale_[zero_var_mask] = 1.0

        self.is_fitted = True
        return self

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        """Transforms a partition using previously fitted training medians and training scaler."""
        if not self.is_fitted or self.train_medians is None or self.scaler is None:
            raise PreprocessingIntegrityError("Preprocessor must be fitted on BENIGN_TRAIN before transform.")

        # 1. Schema check & 2. float64 casting & 3. non-finite -> NaN
        cleaned = SchemaVerifier.clean_and_validate_dataframe(X)
        mat = cleaned.to_numpy(dtype=np.float64)

        # 5. Apply frozen training medians
        nan_mask = np.isnan(mat)
        imputed = np.where(nan_mask, self.train_medians, mat)

        # 7. Transform using fitted training scaler without refitting
        scaled = self.scaler.transform(imputed)
        return scaled

    def fit_transform(self, X_train: pd.DataFrame) -> np.ndarray:
        """Fits on training data and transforms it in one call."""
        return self.fit(X_train).transform(X_train)

    def save(self, path: Path | str) -> str:
        """Serializes fitted preprocessor artifact and returns its SHA-256 checksum."""
        if not self.is_fitted:
            raise PreprocessingIntegrityError("Cannot save an unfitted preprocessor.")
        target_path = Path(path).resolve()
        target_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, target_path)

        # Compute SHA-256
        h = hashlib.sha256()
        with open(target_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    @classmethod
    def load(cls, path: Path | str) -> TrackAPreprocessor:
        """Loads a serialized preprocessor artifact."""
        target_path = Path(path).resolve()
        if not target_path.is_file():
            raise FileNotFoundError(f"Preprocessor artifact not found: {target_path}")
        preprocessor = joblib.load(target_path)
        if not isinstance(preprocessor, cls):
            raise PreprocessingIntegrityError(f"Loaded artifact is not a {cls.__name__}")
        return preprocessor
