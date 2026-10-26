"""Alpha hurdle and conviction ratio: how large must a forecast be to justify a trade?

The robust objective charges kappa*q_i per unit of active position and 12*c per unit
traded, so an asset's forecast must clear h_i = 12c + kappa*q_i (annualized) before it
can profitably move the book. The conviction ratio CR_i = |active mu_i| / h_i is a
diagnostic heuristic, not a statistical test.
"""
from __future__ import annotations
import numpy as np


def hurdle(uncertainty, confidence=0.5, fee_bps=10):
    return 12 * fee_bps / 10000 + confidence * np.asarray(uncertainty, dtype=float)


def conviction(mu, uncertainty, confidence=0.5, fee_bps=10):
    mu = np.asarray(mu, dtype=float)
    return np.abs(mu - mu.mean()) / hurdle(uncertainty, confidence, fee_bps)


def gate_forecast(mu, uncertainty, confidence=0.5, fee_bps=10, threshold=1.0):
    """Zero the active tilt of assets whose conviction is below the threshold."""
    mu = np.asarray(mu, dtype=float)
    keep = conviction(mu, uncertainty, confidence, fee_bps) >= threshold
    return np.where(keep, mu, mu.mean()), keep
