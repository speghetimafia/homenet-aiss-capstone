"""115-column schema verification, float64 validation, and non-finite conversion."""

from __future__ import annotations

import hashlib
from typing import List, Tuple
import numpy as np
import pandas as pd

from homenet_aiss.core.errors import SchemaMismatchError
from homenet_aiss.core.contract_loader import GovernedContractLoader


class SchemaVerifier:
    """Validates dataframes against the frozen 115-feature N-BaIoT schema."""

    FROZEN_SCHEMA_HEADER_SHA256 = "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"
    EXPECTED_FEATURE_COUNT = 115
    FROZEN_115_FEATURE_NAMES = GovernedContractLoader.FROZEN_115_FEATURE_NAMES

    @classmethod
    def validate_columns(cls, columns: list[str]) -> tuple[bool, str | None]:
        if len(columns) != cls.EXPECTED_FEATURE_COUNT:
            return False, f"Expected {cls.EXPECTED_FEATURE_COUNT} columns, got {len(columns)}"
        if columns != cls.FROZEN_115_FEATURE_NAMES:
            return False, "Column names or ordering does not match frozen 115-column schema."
        return True, None

    @classmethod
    def clean_and_validate_dataframe(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Enforces schema header validation, float64 casting, and replaces non-finite values with NaN."""
        valid, err = cls.validate_columns(list(df.columns))
        if not valid:
            raise SchemaMismatchError(f"DataFrame schema validation failed: {err}")

        # Cast to float64 eagerly
        cleaned_df = df.astype(np.float64).copy()

        # Replace +/- inf with NaN
        cleaned_df.replace([np.inf, -np.inf], np.nan, inplace=True)

        return cleaned_df
