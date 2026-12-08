"""Test 7-step preprocessing, train-only median/scaler fit, 115-column retention, and fail on all-NaN."""

import numpy as np
import pandas as pd
import pytest
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import PreprocessingIntegrityError
from homenet_aiss.data.preprocessing import TrackAPreprocessor


@pytest.fixture
def sample_115_columns():
    loader = GovernedContractLoader()
    return loader.get_115_feature_names()


def test_preprocessing_7_step_pipeline(sample_115_columns, tmp_path):
    # Create synthetic train and validation data
    rng = np.random.RandomState(42)
    train_data = rng.randn(100, 115)
    train_data[0, 0] = np.nan  # test imputation
    train_data[1, 1] = np.inf  # test non-finite
    train_data[:, 2] = 5.0    # zero-variance feature

    val_data = rng.randn(50, 115)
    val_data[0, 0] = np.nan

    train_df = pd.DataFrame(train_data, columns=sample_115_columns)
    val_df = pd.DataFrame(val_data, columns=sample_115_columns)

    preproc = TrackAPreprocessor()
    X_train_scaled = preproc.fit_transform(train_df)
    X_val_scaled = preproc.transform(val_df)

    assert X_train_scaled.shape == (100, 115)
    assert X_val_scaled.shape == (50, 115)
    assert not np.isnan(X_train_scaled).any()
    assert not np.isnan(X_val_scaled).any()

    # Zero variance feature must have scale_ == 1.0 and retained (mean subtracted -> 0.0)
    assert np.allclose(X_train_scaled[:, 2], 0.0)

    # Test artifact save and reload parity
    art_path = tmp_path / "preproc.joblib"
    art_hash = preproc.save(art_path)
    assert len(art_hash) == 64

    loaded_preproc = TrackAPreprocessor.load(art_path)
    X_val_loaded = loaded_preproc.transform(val_df)
    assert np.allclose(X_val_scaled, X_val_loaded)


def test_preprocessing_fails_on_all_nan_column(sample_115_columns):
    train_data = np.random.randn(50, 115)
    train_data[:, 5] = np.nan  # Entire column is NaN

    train_df = pd.DataFrame(train_data, columns=sample_115_columns)
    preproc = TrackAPreprocessor()

    with pytest.raises(PreprocessingIntegrityError) as exc_info:
        preproc.fit(train_df)
    assert "BENIGN_TRAIN has columns with no finite values" in str(exc_info.value)
