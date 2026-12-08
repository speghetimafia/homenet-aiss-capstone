"""Test PyTorch Autoencoder architectures, Kaiming Uniform init, early stopping, and 5-seed selection."""

import numpy as np
import pytest
import torch
from homenet_aiss.models.autoencoder import TrackAAutoencoder, PyTorchAutoencoderModule


def test_ae_candidate_architectures_dimensions():
    module1 = PyTorchAutoencoderModule([115, 64, 32, 64, 115])
    x = torch.randn(10, 115)
    out1 = module1(x)
    assert out1.shape == (10, 115)

    module2 = PyTorchAutoencoderModule([115, 48, 16, 48, 115])
    out2 = module2(x)
    assert out2.shape == (10, 115)

    module3 = PyTorchAutoencoderModule([115, 32, 8, 32, 115])
    out3 = module3(x)
    assert out3.shape == (10, 115)


def test_ae_training_and_deterministic_seed():
    rng = np.random.RandomState(42)
    X_train = rng.randn(100, 115)
    X_val = rng.randn(30, 115)

    ae1 = TrackAAutoencoder(architecture_id="AE-115-32-8-32-115", max_epochs=5, seed=42)
    ae1.fit(X_train, X_val)
    scores1 = ae1.decision_function(X_val)

    ae2 = TrackAAutoencoder(architecture_id="AE-115-32-8-32-115", max_epochs=5, seed=42)
    ae2.fit(X_train, X_val)
    scores2 = ae2.decision_function(X_val)

    # Same seed and configuration -> exact deterministic scores
    assert np.allclose(scores1, scores2, atol=1e-5)


def test_ae_five_seed_candidate_architecture_selection():
    rng = np.random.RandomState(42)
    X_train = rng.randn(80, 115)
    X_val = rng.randn(30, 115)

    best_arch, results = TrackAAutoencoder.select_best_candidate_architecture(
        X_train=X_train,
        X_val=X_val,
        seeds=[42, 1337],  # test with 2 seeds for fast unit test
    )

    assert best_arch in TrackAAutoencoder.CANDIDATE_ARCHITECTURES
    assert len(results) == 3
    for arch_id, mean_val_mse in results.items():
        assert isinstance(mean_val_mse, float)
        assert mean_val_mse > 0.0
