"""Long-run averages and context after the locked 2026 test. Reads its saved files only; changes no result."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from research import growth as G, luck_engine as L

OUT = L.RESULTS / 'test_2026'
A = L.Archive(OUT)
forecast = np.load(OUT / 'forecasts.npz')['h21'].astype(float)
views = G.guarded_views(A, forecast)
runs = [G.replay_growth(A, views, .1, o) for o in range(L.CYCLE)]
net = {'engine': np.array([r[0] for r in runs]), 'equal': np.array([L.replay(A, o, mode='equal')[0] for o in range(L.CYCLE)])}
year = np.asarray(A.dates.year == 2026)
saved = pd.read_csv(OUT / 'summary.csv').set_index('key').mean_return
for name, key in (('engine', 'guarded'), ('equal', 'equal')):
    assert abs((np.prod(1 + net[name][:, year], axis=1) - 1).mean() - saved[key]) < 1e-6
average = lambda mask: {k: float(np.mean([L.portfolio_metrics(r[mask])['cagr'] for r in v])) for k, v in net.items()}
prices = pd.read_csv(OUT / 'prices.csv', index_col=0, parse_dates=True)
move = prices.iloc[-1] / prices.loc[:'2025-12-31'].iloc[-1] - 1
weight = np.mean([r[2][year].mean(axis=0) for r in runs], axis=0)
trust = pd.read_csv(OUT / 'trust.csv', parse_dates=['date'])
quarter = trust.groupby(trust.date.dt.quarter).trust.mean()
json.dump(dict(cagr_2014_2026=average(year | True), cagr_2022_2026=average(np.asarray(A.dates.year >= 2022)), trust_low=float(quarter.min()), trust_high=float(quarter.max()),
    stocks={a: dict(return_2026=float(move[a]), engine_weight=float(w)) for a, w in zip(A.assets, weight)}), open(OUT / 'context.json', 'w'), indent=2)
print((OUT / 'context.json').read_text()[:420])
