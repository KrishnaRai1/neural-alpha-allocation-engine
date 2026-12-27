"""Profit engine: equal split, plus tilts whose size a signal has to earn.

A signal is a cross-sectional z-score. Its lesson is the average past slope b of realized
21-session active return on z. The doubt charge is now kappa standard errors of that lesson:
expected active return = 12 * max(b - kappa*SE, 0) * z.
"""
from __future__ import annotations
import numpy as np
from optimization.growth_allocator import allocate_growth
from research.luck_engine import CLIP, CYCLE, forward_sum, trust_series

MINIMUM = 252


def zscore(x):
    x = np.asarray(x, float)
    x = x - x.mean(axis=1, keepdims=True)
    return x / np.maximum(x.std(axis=1, keepdims=True), 1e-12)


def signals(archive, model_forecast):
    """Signals on the full return index; a row t uses returns through t-2 only."""
    r = archive.returns
    c = np.vstack([np.zeros(r.shape[1]), np.cumsum(r, axis=0)])
    momentum = np.full(r.shape, np.nan)
    t = np.arange(253, len(r))
    momentum[t] = zscore(c[t - 22] - c[t - 253])     # twelve months, skipping the latest one
    models = np.full(r.shape, np.nan)
    models[archive.position] = zscore(model_forecast)
    return {'momentum': momentum, 'models': models}


def daily_slopes(signal, returns):
    y = forward_sum(returns, CYCLE)
    y = y - y.mean(axis=1, keepdims=True)
    z = signal[:len(y)]
    return (z * y).sum(axis=1) / (z * z).sum(axis=1)


def lesson(slopes, t):
    """Mean slope and standard error from outcomes complete by session t-2."""
    s = slopes[:max(0, t - CYCLE)]
    s = s[np.isfinite(s)]
    if len(s) < MINIMUM:
        return 0., np.inf
    return float(s.mean()), float(s.std(ddof=1) / np.sqrt(len(s) / CYCLE))


def earned_views(archive, bank, use, kappa):
    """Expected active return per session of the archive, using the full-history lesson."""
    views = np.zeros(archive.actual.shape)
    for k in use:
        slopes = daily_slopes(bank[k], archive.returns)
        for j, t in enumerate(archive.position):
            b, se = lesson(slopes, t)
            if np.isfinite(se):
                views[j] += 12 * max(b - kappa * se, 0) * bank[k][t]
    return views


def guarded_views(archive, forecast, horizon=CYCLE):
    """The model's own active forecast, scaled by the two-year trust meter (0 to 1)."""
    mu = np.clip(forecast * (252 / horizon), -CLIP, CLIP)
    return trust_series(archive, forecast, horizon)[:, None] * (mu - mu.mean(axis=1, keepdims=True))


def replay_growth(archive, views, tracking, offset=0, fee_bps=10):
    """Rebalance every 21 sessions around the equal split, following the given views."""
    actual, n = archive.actual, len(archive.actual)
    old = np.zeros(actual.shape[1])
    net, turnover, weights = np.empty(n), np.zeros(n), np.empty(actual.shape)
    for j in range(n):
        cost = 0.
        if j == 0 or (j - offset) % CYCLE == 0:
            w = allocate_growth(views[j], old, archive.assets, tracking=tracking, fee_bps=fee_bps)
            turnover[j] = np.abs(w - old).sum()
            cost = turnover[j] * fee_bps / 10000
            if w.sum() + cost > 1 + 1e-6:
                raise AssertionError('Fee funding failed')
        else:
            w = old
        weights[j] = w
        net[j] = w @ actual[j] - cost
        old = w * (1 + actual[j]) / (1 + net[j])
    return net, turnover, weights
