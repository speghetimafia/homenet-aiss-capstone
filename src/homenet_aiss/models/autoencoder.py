"""PyTorch Autoencoder detector models with Kaiming Uniform initialization and 5-seed selection."""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from homenet_aiss.models.base import BaseDetector


class PyTorchAutoencoderModule(nn.Module):
    """MLP Autoencoder module with LeakyReLU hidden activations and linear output."""

    def __init__(self, layer_dims: list[int], negative_slope: float = 0.1) -> None:
        super().__init__()
        self.layer_dims = layer_dims
        self.negative_slope = negative_slope

        # Find bottleneck index (minimum dimension in the architecture)
        bottleneck_idx = int(np.argmin(layer_dims))
        encoder_dims = layer_dims[: bottleneck_idx + 1]
        decoder_dims = layer_dims[bottleneck_idx:]

        # Build encoder layers
        encoder_layers: list[nn.Module] = []
        for i in range(len(encoder_dims) - 1):
            linear = nn.Linear(encoder_dims[i], encoder_dims[i + 1])
            # Kaiming Uniform Initialization
            nn.init.kaiming_uniform_(linear.weight, a=negative_slope, nonlinearity="leaky_relu")
            nn.init.zeros_(linear.bias)
            encoder_layers.append(linear)
            encoder_layers.append(nn.LeakyReLU(negative_slope=negative_slope))

        self.encoder = nn.Sequential(*encoder_layers)

        # Build decoder layers
        decoder_layers: list[nn.Module] = []
        for i in range(len(decoder_dims) - 1):
            linear = nn.Linear(decoder_dims[i], decoder_dims[i + 1])
            if i < len(decoder_dims) - 2:
                nn.init.kaiming_uniform_(linear.weight, a=negative_slope, nonlinearity="leaky_relu")
                nn.init.zeros_(linear.bias)
                decoder_layers.append(linear)
                decoder_layers.append(nn.LeakyReLU(negative_slope=negative_slope))
            else:
                # Output layer: linear reconstruction of standardized inputs
                nn.init.xavier_uniform_(linear.weight)
                nn.init.zeros_(linear.bias)
                decoder_layers.append(linear)

        self.decoder = nn.Sequential(*decoder_layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        latent = self.encoder(x)
        reconstruction = self.decoder(latent)
        return reconstruction


class TrackAAutoencoder(BaseDetector):
    """Autoencoder normality detector wrapper managing training, early stopping, and scoring."""

    CANDIDATE_ARCHITECTURES = {
        "AE-115-64-32-64-115": [115, 64, 32, 64, 115],
        "AE-115-48-16-48-115": [115, 48, 16, 48, 115],
        "AE-115-32-8-32-115": [115, 32, 8, 32, 115],
    }

    def __init__(
        self,
        architecture_id: str = "AE-115-64-32-64-115",
        learning_rate: float = 1e-3,
        weight_decay: float = 1e-5,
        batch_size: int = 256,
        max_epochs: int = 100,
        early_stopping_patience: int = 10,
        negative_slope: float = 0.1,
        seed: int = 42,
        device: str = "cpu",
    ) -> None:
        if architecture_id not in self.CANDIDATE_ARCHITECTURES:
            raise ValueError(f"Unknown architecture_id: {architecture_id}. Must be one of {list(self.CANDIDATE_ARCHITECTURES.keys())}")

        self.architecture_id = architecture_id
        self.layer_dims = self.CANDIDATE_ARCHITECTURES[architecture_id]
        self.learning_rate = learning_rate
        self.weight_decay = weight_decay
        self.batch_size = batch_size
        self.max_epochs = max_epochs
        self.early_stopping_patience = early_stopping_patience
        self.negative_slope = negative_slope
        self.seed = seed
        self.device = torch.device(device)

        self.module: PyTorchAutoencoderModule | None = None
        self.best_val_loss: float = float("inf")
        self.best_epoch: int = 0
        self.is_fitted: bool = False

    def _set_deterministic_seed(self) -> None:
        random.seed(self.seed)
        np.random.seed(self.seed)
        torch.manual_seed(self.seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(self.seed)

    def fit(self, X_train: np.ndarray, X_val: np.ndarray | None = None) -> TrackAAutoencoder:
        """Fits the autoencoder on BENIGN_TRAIN with early stopping monitored on BENIGN_VALIDATION."""
        self._set_deterministic_seed()

        self.module = PyTorchAutoencoderModule(self.layer_dims, self.negative_slope).to(self.device)
        optimizer = torch.optim.Adam(
            self.module.parameters(),
            lr=self.learning_rate,
            weight_decay=self.weight_decay,
        )
        criterion = nn.MSELoss(reduction="mean")

        train_tensor = torch.tensor(X_train, dtype=torch.float32)
        train_dataset = TensorDataset(train_tensor)
        train_loader = DataLoader(train_dataset, batch_size=self.batch_size, shuffle=True, drop_last=False)

        val_tensor: torch.Tensor | None = None
        if X_val is not None and len(X_val) > 0:
            val_tensor = torch.tensor(X_val, dtype=torch.float32).to(self.device)

        best_weights: dict[str, torch.Tensor] | None = None
        patience_counter = 0

        for epoch in range(1, self.max_epochs + 1):
            self.module.train()
            for (batch_x,) in train_loader:
                batch_x = batch_x.to(self.device)
                optimizer.zero_grad()
                recon = self.module(batch_x)
                loss = criterion(recon, batch_x)
                loss.backward()
                optimizer.step()

            # Validation monitoring
            if val_tensor is not None:
                self.module.eval()
                with torch.no_grad():
                    val_recon = self.module(val_tensor)
                    val_loss = criterion(val_recon, val_tensor).item()

                if val_loss < self.best_val_loss:
                    self.best_val_loss = val_loss
                    self.best_epoch = epoch
                    best_weights = {k: v.cpu().clone() for k, v in self.module.state_dict().items()}
                    patience_counter = 0
                else:
                    patience_counter += 1
                    if patience_counter >= self.early_stopping_patience:
                        break

        # Restore best weights if validation set was used
        if best_weights is not None and self.module is not None:
            self.module.load_state_dict(best_weights)

        self.is_fitted = True
        return self

    def decision_function(self, X: np.ndarray) -> np.ndarray:
        """Computes per-sample continuous reconstruction error MSE(x, x_hat)."""
        if not self.is_fitted or self.module is None:
            raise RuntimeError("Autoencoder must be fitted before computing anomaly scores.")

        self.module.eval()
        with torch.no_grad():
            x_tensor = torch.tensor(X, dtype=torch.float32).to(self.device)
            recon = self.module(x_tensor)
            # Per-sample mean squared error over the 115 feature dimensions
            per_sample_mse = torch.mean((x_tensor - recon) ** 2, dim=1).cpu().numpy()

        return per_sample_mse.astype(np.float64)

    @classmethod
    def select_best_candidate_architecture(
        cls,
        X_train: np.ndarray,
        X_val: np.ndarray,
        seeds: list[int] = [42, 1337, 2026, 7, 99],
    ) -> tuple[str, dict[str, float]]:
        """Evaluates all candidate architectures across the 5 seeds and selects the one with minimum 5-seed mean validation MSE."""
        results: dict[str, float] = {}
        for arch_id in cls.CANDIDATE_ARCHITECTURES:
            val_losses = []
            for s in seeds:
                model = cls(architecture_id=arch_id, seed=s)
                model.fit(X_train, X_val)
                # Compute final validation MSE
                val_mse = float(np.mean(model.decision_function(X_val)))
                val_losses.append(val_mse)

            mean_val_mse = float(np.mean(val_losses))
            results[arch_id] = mean_val_mse

        # Select candidate with minimum mean validation MSE
        best_arch_id = min(results, key=results.get)
        return best_arch_id, results
