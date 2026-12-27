"""Run the Luck Detector: python scripts/luck_research.py [--workers 12]

Settings were fixed before any 21-session or multi-seed result was seen, except FOLLOW_UP.
Writes only to results/luck/; the archived experiment is never modified.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(v, '1')
import argparse, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from research import luck_engine as L
from research import growth as G

SEEDS = [42, 1, 2, 3, 4, 5, 6, 7, 8, 9]
OUT = L.RESULTS / 'luck'
# key: label, forecast source, mode, kappa
POLICIES = {
    'control': ('No predictions', 'archive', 'control', .5),
    'equal': ('Equal split', 'archive', 'equal', .5),
    'k0': ('No doubt charge (κ=0)', 'archive', 'forecast', 0.),
    'k05': ('Main policy (κ=0.5)', 'archive', 'forecast', .5),
    'k1': ('Strong doubt charge (κ=1)', 'archive', 'forecast', 1.),
    'gated': ('Conviction-gated', 'archive', 'gated', .5),
    'trust1': ('Main policy + trust meter', 'archive', 'trust', .5),
    'h21': ('21-day models', 'h21', 'forecast', .5),
    'h21trust': ('21-day models + trust meter', 'h21', 'trust', .5),
}
# Profit engine: 27 candidates. The winner is the highest mean 2014-2021 CAGR over all
# 21 starts; only that winner is then scored on 2022-2025.
SIGNALS = {'momentum': ('momentum',), 'models': ('models',), 'both': ('momentum', 'models')}
FOLLOW_UP = ('guarded', 0., .1)   # winner's settings plus the trust meter; run once, after the holdout was seen
GRID = [(s, k, t) for s in SIGNALS for k in (0., .5, 1.) for t in (.1, .25, .5)]
_archive = None
_views = {}


def grow(job):
    """One start of one candidate; 'guarded' is the single follow-up run after the holdout was seen."""
    global _archive
    if _archive is None:
        _archive = L.Archive()
    (s, k, t), o = job
    if (s, k) not in _views:
        forecast = np.load(OUT / 'forecasts_by_seed.npz')['h21'].mean(axis=0).astype(float)
        _views[s, k] = G.guarded_views(_archive, forecast) if s == 'guarded' else \
            G.earned_views(_archive, G.signals(_archive, forecast), SIGNALS[s], k)
    return job, G.replay_growth(_archive, _views[s, k], t, o)


def train(job):
    horizon, seed = job
    return job, L.train_forecasts(seed, horizon)


def simulate(job):
    global _archive
    if _archive is None:
        _archive = L.Archive()
    key, offset, forecast, horizon, mode, kappa = job
    net, turnover = L.replay(_archive, offset, forecast=forecast, horizon=horizon, mode=mode, confidence=kappa)
    return key, offset, net, turnover


def main(workers):
    began = time.time()
    sys.stdout.reconfigure(encoding='utf-8')
    OUT.mkdir(exist_ok=True)
    A = L.Archive()
    cache = OUT / 'forecasts_by_seed.npz'
    with ProcessPoolExecutor(workers) as pool:
        if cache.exists():
            saved = np.load(cache)
            bank = {1: saved['h1'].astype(float), 21: saved['h21'].astype(float)}
        else:
            got = dict(pool.map(train, [(h, s) for s in SEEDS for h in (1, 21)]))
            bank = {h: np.array([got[h, s] for s in SEEDS]) for h in (1, 21)}
            np.savez_compressed(cache, h1=bank[1].astype('float32'), h21=bank[21].astype('float32'), seeds=SEEDS)
        print(f'forecasts ready {time.time() - began:.0f}s', flush=True)
        source = {'archive': (None, 1), 'h21': (bank[21].mean(axis=0), 21)}
        jobs = [(k, o, *source[src], mode, kappa) for k, (_, src, mode, kappa) in POLICIES.items() for o in range(L.CYCLE)]
        jobs += [((h, i), o, bank[h][i], h, 'forecast', .5) for h in (1, 21) for i in range(len(SEEDS)) for o in range(L.CYCLE)]
        done = {(k, o): (n, t) for k, o, n, t in pool.map(simulate, jobs, chunksize=4)}
        grown = dict(pool.map(grow, [(c, o) for c in [*GRID, FOLLOW_UP] for o in range(L.CYCLE)], chunksize=7))
    print(f'{len(jobs) + len(grown)} replays ready {time.time() - began:.0f}s', flush=True)

    net = {k: np.array([done[k, o][0] for o in range(L.CYCLE)]) for k in POLICIES}
    turn = {k: np.array([done[k, o][1].mean() * 252 for o in range(L.CYCLE)]) for k in POLICIES}
    early = np.asarray(A.dates < '2022')
    dev = pd.DataFrame([dict(signal=c[0], kappa=c[1], tracking=c[2], dev_cagr=np.mean(
        [L.portfolio_metrics(grown[c, o][0][early])['cagr'] for o in range(L.CYCLE)])) for c in GRID])
    dev['chosen'] = dev.dev_cagr == dev.dev_cagr.max()
    dev.to_csv(OUT / 'profit_selection.csv', index=False)
    winner = GRID[int(dev.dev_cagr.idxmax())]
    print(dev.round(4).to_string(index=False), winner, flush=True)
    policies = {**POLICIES, 'growth': ('Profit engine',), 'guarded': ('Profit engine + trust meter',)}
    profit = dict(signal=winner[0], kappa=winner[1], tracking=winner[2], candidates=len(GRID),
                  rule='highest 2014-2021 mean CAGR over 21 starts; 2022-2025 then scored once',
                  follow_up='guarded: same settings plus the pre-set trust meter, run once after 2022-2025 had been seen')
    for key, c in (('growth', winner), ('guarded', FOLLOW_UP)):
        net[key] = np.array([grown[c, o][0] for o in range(L.CYCLE)])
        turn[key] = np.array([grown[c, o][1].mean() * 252 for o in range(L.CYCLE)])
        pd.DataFrame(np.mean([grown[c, o][2] for o in range(L.CYCLE)], axis=0), columns=A.assets).round(5).assign(
            date=A.dates).to_csv(OUT / f'weights_{key}.csv', index=False)
        gap = (net[key] - net['equal']).mean(axis=0)
        profit[key] = {}
        for name, mask in (('full', early | True), ('development', early), ('holdout', ~early)):
            g, e = (L.metrics_by_start(net[k][:, mask]) for k in (key, 'equal'))
            profit[key][name] = dict(cagr=g.cagr.mean(), equal_cagr=e.cagr.mean(), sharpe=g.sharpe.mean(), equal_sharpe=e.sharpe.mean(),
                drawdown=g.max_drawdown.min(), equal_drawdown=e.max_drawdown.min(), volatility=g.volatility.mean(),
                equal_volatility=e.volatility.mean(), wins=int((g.cagr > e.cagr).sum()), active_ci95=L.block_interval(gap[mask]))
    starts, summary = [], []
    base = L.metrics_by_start(net['control']).cagr
    for k, (label, *_) in policies.items():
        m = L.metrics_by_start(net[k])
        starts.append(m.assign(key=k, policy=label, start=range(1, L.CYCLE + 1), turnover=turn[k]))
        whole = L.portfolio_metrics(L.blend(net[k]))
        # Prediction policies answer to the same optimizer without predictions; profit engines to equal split.
        rival = 'equal' if k in ('growth', 'guarded') else 'control'
        reference = k in ('control', 'equal')
        difference = net[k].mean(axis=0) - net[rival].mean(axis=0)
        low, high = L.block_interval(difference) if not reference else (np.nan, np.nan)
        summary.append(dict(key=k, policy=label, start1_cagr=m.cagr[0], mean_cagr=m.cagr.mean(), min_cagr=m.cagr.min(),
            max_cagr=m.cagr.max(), luck=m.cagr[0] - m.cagr.mean(), start1_rank=int((m.cagr > m.cagr[0]).sum()) + 1,
            mean_sharpe=m.sharpe.mean(), worst_fall=m.max_drawdown.min(), mean_turnover=turn[k].mean(),
            blend_cagr=whole['cagr'], blend_sharpe=whole['sharpe'], blend_drawdown=whole['max_drawdown'],
            wins_vs_control=int((m.cagr > base).sum()), judged_against='' if reference else rival,
            active_mean=np.nan if reference else difference.mean() * 252, ci_low=low, ci_high=high,
            verdict='Reference' if reference else L.verdict(low, high)))
    pd.concat(starts).to_csv(OUT / 'starts.csv', index=False)
    summary = pd.DataFrame(summary)
    summary.to_csv(OUT / 'summary.csv', index=False)
    grid = [dict(horizon=h, seed=s, start=o + 1, cagr=L.portfolio_metrics(done[(h, i), o][0])['cagr'])
            for h in (1, 21) for i, s in enumerate(SEEDS) for o in range(L.CYCLE)]
    grid = pd.DataFrame(grid)
    grid.to_csv(OUT / 'seed_grid.csv', index=False)
    np.savez_compressed(OUT / 'paths.npz', dates=A.dates.strftime('%Y-%m-%d').to_numpy().astype('U10'),
                        **{k: np.cumprod(1 + v, axis=1).astype('float32') for k, v in net.items()})
    trust = pd.DataFrame({'date': A.dates, 'daily': L.trust_series(A, A.forecast, 1),
                          'h21': L.trust_series(A, source['h21'][0], 21)})
    trust.to_csv(OUT / 'trust.csv', index=False)
    kappa = net['k1'].mean(axis=0) - net['k0'].mean(axis=0)
    cut = 1 - turn['k1'] / turn['k0']
    spread = {str(h): dict(start_sd=float(g.groupby('start').cagr.mean().std()), seed_sd=float(g.groupby('seed').cagr.mean().std()),
                           low=float(g.cagr.min()), high=float(g.cagr.max()), mean=float(g.cagr.mean()))
              for h, g in grid.groupby('horizon')}
    json.dump(dict(design='Retrospective. Settings fixed before 21-session and multi-seed results were seen, except the guarded follow-up',
        starts=L.CYCLE, seeds=SEEDS, trust_lookback=L.TRUST_LOOKBACK, trust_minimum=L.TRUST_MINIMUM, block_sessions=63,
        replicates=4000, turnover_cut_min=float(cut.min()), turnover_cut_mean=float(cut.mean()), turnover_cut_max=float(cut.max()),
        k1_beats_k0=int((L.metrics_by_start(net['k1']).cagr > L.metrics_by_start(net['k0']).cagr).sum()),
        k1_minus_k0_mean=float(kappa.mean() * 252), k1_minus_k0_ci95=L.block_interval(kappa), profit=profit, seed_study=spread,
        note='The 21 starts share one market history, so they are not independent samples.'),
        open(OUT / 'evidence.json', 'w'), indent=2)
    print(summary.round(4).to_string(index=False))
    print((OUT / 'evidence.json').read_text())
    print(f'total {time.time() - began:.0f}s')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--workers', type=int, default=min(12, os.cpu_count() or 1))
    main(p.parse_args().workers)
