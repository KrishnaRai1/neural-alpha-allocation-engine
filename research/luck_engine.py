"""Luck Detector: is a backtest result skill, or a lucky rebalance day / random seed?

Three parts, all additions to the archived experiment (which is only read here):
  1. replay()          the archived allocation rule, restarted on any of 21 rebalance days
  2. train_forecasts() the archived model recipe with any seed, for 1- or 21-session targets
  3. trust_series()    how far past forecasts earned the right to be believed (0 to 1)

Timing contract, as in research/engine.py: the decision for session j may use
information only through session j-2.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from analytics.performance_metrics import portfolio_metrics
from optimization.hurdle import gate_forecast
from optimization.robust_allocator import allocate

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
CYCLE = 21            # sessions between rebalances, hence 21 possible rebalance days
CLIP = .30            # annualized forecast bound, as archived
TRUST_LOOKBACK = 504  # sessions of matured forecasts used by the trust meter
TRUST_MINIMUM = 252   # below this history the meter reads zero


class Archive:
    """Read-only view of the saved experiment."""
    def __init__(self, results=RESULTS):
        prices = pd.read_csv(results / 'prices.csv', index_col=0, parse_dates=True)
        returns = prices.pct_change().dropna()
        self.assets = list(prices.columns)
        self.returns = returns.to_numpy()
        self.return_dates = returns.index
        self.dates = pd.DatetimeIndex(pd.read_csv(results / 'diagnostics.csv', parse_dates=['date']).date)
        saved = np.load(results / 'forecasts.npz')
        self.forecast, self.actual = saved['ensemble'], saved['actual']
        self.position = returns.index.get_indexer(self.dates)
        self._covariance = {}

    def covariance(self, j):
        if j not in self._covariance:
            t = self.position[j]
            c = np.cov(self.returns[max(0, t - 253):t - 1].T)
            self._covariance[j] = (.7 * c + .3 * np.diag(np.diag(c))) * 252
        return self._covariance[j]


def forward_sum(actual, horizon):
    """Row s is the summed return of sessions s .. s+horizon-1."""
    c = np.vstack([np.zeros(actual.shape[1]), np.cumsum(actual, axis=0, dtype=float)])
    return c[horizon:] - c[:-horizon]


def matured(j, horizon):
    """Exclusive end of forecasts whose outcome is fully known by session j-2."""
    return max(0, j - horizon)


def uncertainty(actual, forecast, j, horizon, covariance, outcomes=None):
    outcomes = forward_sum(actual, horizon) if outcomes is None else outcomes
    end = matured(j, horizon)
    start = max(0, j - 252) if horizon == 1 else max(0, end - 252)
    errors = outcomes[start:end] - forecast[start:end]
    if len(errors) < 60:
        return np.sqrt(np.diag(covariance))
    return errors.std(axis=0) * np.sqrt(252 / horizon)


def trust_at(forecast, outcomes21, j, horizon):
    """Pooled slope of realized on predicted 21-session active return, held to [0, 1].

    1 means past forecasts could be taken at face value; 0 means ignore them.
    The meter can shrink a forecast but never amplify it.
    """
    end = matured(j, CYCLE)
    start = max(0, end - TRUST_LOOKBACK)
    if end - start < TRUST_MINIMUM:
        return 0.
    x = np.asarray(forecast[start:end], float) * (CYCLE / horizon)
    x = (x - x.mean(axis=1, keepdims=True)).ravel()
    y = outcomes21[start:end]
    y = (y - y.mean(axis=1, keepdims=True)).ravel()
    denominator = x @ x
    return float(np.clip(x @ y / denominator, 0, 1)) if denominator > 0 else 0.


def replay(archive, offset=0, *, forecast=None, horizon=1, mode='forecast', confidence=.5, fee_bps=10):
    """Replay one policy whose rebalance day is shifted by `offset` sessions.

    mode: forecast | control (no predictions) | gated | trust | equal
    Every start buys in on the first session, then rebalances at offset, offset+21, ...
    """
    if not 0 <= offset < CYCLE:
        raise ValueError('offset must lie in [0, 21)')
    forecast = archive.forecast if forecast is None else forecast
    actual, n, assets = archive.actual, len(archive.actual), archive.assets
    k = len(assets)
    outcomes = forward_sum(actual, horizon)
    outcomes21 = forward_sum(actual, CYCLE)
    old = np.zeros(k)
    net, turnover = np.empty(n), np.zeros(n)
    for j in range(n):
        cost = 0.
        if j == 0 or (j - offset) % CYCLE == 0:
            if mode == 'equal':
                w = np.full(k, 1 / (k * (1 + fee_bps / 10000)) if j == 0 else 1 / k)
                w *= min(1., (1 - np.abs(w - old).sum() * fee_bps / 10000) / w.sum())
            else:
                cov = archive.covariance(j)
                q = uncertainty(actual, forecast, j, horizon, cov, outcomes)
                mu = np.clip(forecast[j] * (252 / horizon), -CLIP, CLIP)
                if mode == 'control':
                    mu = np.zeros(k)
                elif mode == 'gated':
                    mu, _ = gate_forecast(mu, q, confidence, fee_bps)
                elif mode == 'trust':
                    mu = trust_at(forecast, outcomes21, j, horizon) * (mu - mu.mean())
                elif mode != 'forecast':
                    raise ValueError(f'Unknown mode {mode}')
                w = allocate(mu, cov, q, old, assets, confidence=confidence, fee_bps=fee_bps)['weights']
            turnover[j] = np.abs(w - old).sum()
            cost = turnover[j] * fee_bps / 10000
            if w.sum() + cost > 1 + 1e-6:
                raise AssertionError('Fee funding failed')
        else:
            w = old
        net[j] = w @ actual[j] - cost
        old = w * (1 + actual[j]) / (1 + net[j])
    return net, turnover


def trust_series(archive, forecast, horizon):
    outcomes21 = forward_sum(archive.actual, CYCLE)
    return np.array([trust_at(forecast, outcomes21, j, horizon) for j in range(len(archive.actual))])


def training_rows(years, year, horizon, window=1260):
    """Rows for one test year, embargoed until every label has matured."""
    test = np.flatnonzero(years == year)
    return np.arange(max(0, test[0] - horizon))[-window:], test


def train_forecasts(seed, horizon, epochs=12, results=RESULTS, test_years=range(2014, 2026)):
    """Annual walk-forward Ridge + LSTM + Transformer mean; same recipe as the archive.

    21-session targets are divided by sqrt(21) while fitting, so the loss has the
    same scale as the daily recipe. Returns summed-return forecasts per session.
    """
    import torch
    from torch import nn
    from sklearn.linear_model import Ridge
    from sklearn.preprocessing import StandardScaler
    from research.engine import SequenceNet, make_sequences
    torch.set_num_threads(1)
    prices = pd.read_csv(results / 'prices.csv', index_col=0, parse_dates=True)
    returns = prices.pct_change().dropna()
    a = returns.to_numpy(dtype=np.float32)
    n = a.shape[1]
    x, y = make_sequences(a)
    years = returns.index[21:].year.to_numpy()
    scale = 100 / np.sqrt(horizon)
    target_all = (forward_sum(y, horizon) * scale).astype('float32')
    parts = {m: np.full((len(y), n), np.nan) for m in ('Ridge', 'LSTM', 'Transformer')}
    for year in test_years:
        train, test = training_rows(years, year, horizon)
        scaler = StandardScaler().fit(x[train].reshape(-1, n))
        xt = scaler.transform(x[train].reshape(-1, n)).reshape(-1, 20, n).astype('float32')
        xv = scaler.transform(x[test].reshape(-1, n)).reshape(-1, 20, n).astype('float32')
        target = target_all[train]
        ridge = Ridge(alpha=100).fit(xt.reshape(len(xt), -1), target)
        parts['Ridge'][test] = ridge.predict(xv.reshape(len(xv), -1)) / scale
        tx, ty = torch.from_numpy(xt), torch.from_numpy(target)
        for kind in ('LSTM', 'Transformer'):
            torch.manual_seed(seed)
            model = SequenceNet(n, kind)
            optim = torch.optim.Adam(model.parameters(), lr=.001, weight_decay=.01)
            model.train()
            for _ in range(epochs):
                for b in range(0, len(tx), 128):
                    optim.zero_grad()
                    loss = ((model(tx[b:b + 128]) - ty[b:b + 128]) ** 2).mean()
                    loss.backward()
                    nn.utils.clip_grad_norm_(model.parameters(), 1)
                    optim.step()
            model.eval()
            with torch.no_grad():
                parts[kind][test] = model(torch.from_numpy(xv)).numpy() / scale
    valid = years >= 2014
    return np.mean([p[valid] for p in parts.values()], axis=0)


def block_interval(difference, block=63, replicates=4000, seed=42):
    """95% moving-block bootstrap interval for the annualized mean difference."""
    d = np.asarray(difference, float)
    rng = np.random.default_rng(seed)
    count = int(np.ceil(len(d) / block))
    means = [d[(rng.integers(0, len(d) - block + 1, count)[:, None] + np.arange(block)).ravel()[:len(d)]].mean()
             for _ in range(replicates)]
    return (np.quantile(means, [.025, .975]) * 252).tolist()


def verdict(low, high):
    if low > 0:
        return 'Skill'
    if high < 0:
        return 'Harmful'
    return 'Not proven'


def blend(net):
    """Daily returns of holding every start at once with equal opening capital."""
    nav = np.cumprod(1 + np.asarray(net, float), axis=1).mean(axis=0)
    return np.diff(np.r_[1., nav]) / np.r_[1., nav[:-1]]


def metrics_by_start(net):
    return pd.DataFrame([portfolio_metrics(r) for r in net])
