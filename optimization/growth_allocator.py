"""Fully invested allocation around an equal split, moved only by signals that earned it.

minimize  tracking/2 |w-p|^2 - mu'(w-p) + 12c |w-w_old|_1
subject to  sum(w) = invested, 0 <= w <= asset cap, sector caps.
`mu` is the annualized active return left after the doubt charge (see research/growth.py).
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import minimize
from optimization.robust_allocator import SECTORS


def allocate_growth(mu, previous, assets, *, tracking=.25, fee_bps=10, asset_cap=.20, sector_cap=.40, invested=.998):
    mu, old = np.asarray(mu, float), np.asarray(previous, float)
    n = len(assets)
    if mu.shape != (n,) or old.shape != (n,) or not (np.isfinite(mu).all() and np.isfinite(old).all()):
        raise ValueError('Invalid portfolio input')
    if tracking <= 0 or fee_bps < 0 or asset_cap * n < invested:
        raise ValueError('Invalid mandate')
    prior = np.full(n, invested / n)
    names = sorted({SECTORS[a] for a in assets})
    groups = np.array([[float(SECTORS[a] == s) for a in assets] for s in names])
    cost, eye, m = 12 * fee_bps / 10000, np.eye(n), len(names)
    A = np.vstack([np.c_[-groups, np.zeros((m, n))], np.c_[-eye, eye], np.c_[eye, eye]])
    b = np.r_[np.full(m, sector_cap), old, -old]
    total = np.r_[np.ones(n), np.zeros(n)]
    value = lambda x: tracking / 2 * np.sum((x[:n] - prior) ** 2) - mu @ (x[:n] - prior) + cost * x[n:].sum()
    slope = lambda x: np.r_[tracking * (x[:n] - prior) - mu, np.full(n, cost)]
    sol = minimize(value, np.r_[prior, np.abs(prior - old)], jac=slope, method='SLSQP',
        bounds=[(0, asset_cap)] * n + [(0, None)] * n,
        constraints=[{'type': 'ineq', 'fun': lambda x: A @ x + b, 'jac': lambda x: A},
                     {'type': 'eq', 'fun': lambda x: total @ x - invested, 'jac': lambda x: total}],
        options={'ftol': 1e-11, 'maxiter': 300})
    if not sol.success or (A @ sol.x + b).min() < -1e-7:
        raise RuntimeError(f'Allocation failed: {sol.message}')
    return np.clip(sol.x[:n], 0, asset_cap)
