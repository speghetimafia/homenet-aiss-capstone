"""Test 115-column schema verifier, float64 casting, and non-finite conversion."""

import numpy as np
import pandas as pd
import pytest
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import SchemaMismatchError


def test_schema_verifier_accepts_valid_header():
    loader = GovernedContractLoader()
    valid_cols = loader.get_115_feature_names()
    
    assert valid_cols is not None
    assert len(valid_cols) == 115
    
    valid, err = SchemaVerifier.validate_columns(valid_cols)
    assert valid is True
    assert err is None


def test_schema_verifier_rejects_wrong_column_count():
    cols = [f"feat_{i}" for i in range(10)]
    valid, err = SchemaVerifier.validate_columns(cols)
    assert valid is False
    assert "Expected 115 columns" in err


def test_schema_verifier_rejects_wrong_column_names():
    cols = [f"wrong_name_{i}" for i in range(115)]
    valid, err = SchemaVerifier.validate_columns(cols)
    assert valid is False
    assert "Column names or ordering does not match" in err


def test_clean_and_validate_dataframe_converts_inf_to_nan():
    loader = GovernedContractLoader()
    cols = loader.get_115_feature_names()

    data = np.zeros((5, 115))
    data[0, 0] = np.inf
    data[1, 1] = -np.inf
    data[2, 2] = 42.0

    df = pd.DataFrame(data, columns=cols)
    cleaned = SchemaVerifier.clean_and_validate_dataframe(df)

    assert np.isnan(cleaned.iloc[0, 0])
    assert np.isnan(cleaned.iloc[1, 1])
    assert cleaned.iloc[2, 2] == 42.0
    assert cleaned.dtypes.iloc[0] == np.float64
