"""One-shot test of the frozen profit engine on 2026 prices it has never seen.

python scripts/test_2026.py --rehearse   replay 2025 as if it were new; must equal the archive
python scripts/test_2026.py --lock       write the plan and code fingerprints, before any 2026 data exists here
python scripts/test_2026.py --download   fetch prices into datasets/market_2026 (needs the lock)
python scripts/test_2026.py --run        run once (needs the lock and unchanged code)
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(v, '1')
import argparse, datetime, hashlib, json, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from research import growth as G
from research import luck_engine as L

SEEDS = [42, 1, 2, 3, 4, 5, 6, 7, 8, 9]
TRACKING = .1
OUT, NEW = L.RESULTS / 'test_2026', L.ROOT / 'datasets' / 'market_2026'
LOCKED = ['research/luck_engine.py', 'research/growth.py', 'research/engine.py', 'optimization/growth_allocator.py',
          'optimization/robust_allocator.py', 'optimization/hurdle.py', 'analytics/performance_metrics.py', 'scripts/test_2026.py',
          'results/prices.csv', 'results/forecasts.npz', 'results/luck/forecasts_by_seed.npz']
NAMES = {'guarded': 'Profit engine + trust meter', 'growth': 'Profit engine', 'equal': 'Equal split', 'h21': '21-day models',
         'control': 'No predictions', 'k05': 'Main policy (κ=0.5)'}
PLAN = """# Plan for the 2026 test

Written before any 2026 price was downloaded.

- **Question:** does the frozen profit engine with trust meter earn more in 2026 than an equal split of the same 11 stocks?
- **Main number:** return from the first to the last available 2026 session, after 0.10% cost per trade, average of all 21 start days.
- **Comparison:** equal split, same dates, same costs. Also reported: number of start days won, worst fall inside 2026, Sharpe ratio.
- **Secondary, for information only:** profit engine without trust meter, 21-day models, no predictions, main policy.
- **Models:** same recipe. The 2026 models train only on rows whose outcomes were complete before the first 2026 session. Seeds 42, 1-9 averaged.
- **Settings:** unchanged. Tracking 0.1, trust look-back 504 sessions, 20% stock cap, 40% sector cap, rebalance every 21 sessions.
- **Portfolios** continue from the archive (2014 onward); only their 2026 part is scored.
- **One run.** Whatever comes out is reported. No setting is changed afterwards.
- **Limits known in advance:** one year cannot prove skill, the 21 start days share one market, and the 11 stocks were chosen in hindsight.
"""
_A = _H = _V = None


def fingerprints():
    return {f: hashlib.sha256((L.ROOT / f).read_bytes()).hexdigest() for f in LOCKED}


def train(job):
    horizon, seed, folder, years = job
    return job[:2], L.train_forecasts(seed, horizon, results=Path(folder), test_years=years)


def replay(job):
    global _A, _H, _V
    key, offset, folder = job
    if _A is None:
        _A = L.Archive(Path(folder))
        _H = np.load(Path(folder) / 'forecasts.npz')['h21'].astype(float)
        _V = {'guarded': G.guarded_views(_A, _H), 'growth': G.earned_views(_A, G.signals(_A, _H), ('models',), 0.)}
    if key in _V:
        return key, offset, G.replay_growth(_A, _V[key], TRACKING, offset)[0]
    if key == 'h21':
        return key, offset, L.replay(_A, offset, forecast=_H, horizon=21)[0]
    return key, offset, L.replay(_A, offset, mode={'equal': 'equal', 'control': 'control', 'k05': 'forecast'}[key])[0]


def experiment(prices, known_until, years, folder, workers):
    """Extend the archive after `known_until` with `prices`; returns dates, net returns by policy, trust, retraining error."""
    folder = Path(folder)
    prices.to_csv(folder / 'prices.csv')
    index = prices.pct_change().dropna().index[21:]
    dates = index[index.year >= 2014]
    old = np.asarray(dates <= known_until)
    base, bank = np.load(L.RESULTS / 'forecasts.npz'), np.load(L.RESULTS / 'luck' / 'forecasts_by_seed.npz')['h21']
    m = int(old.sum())
    with ProcessPoolExecutor(workers) as pool:
        got = dict(pool.map(train, [(21, s, str(folder), years) for s in SEEDS] + [(1, 42, str(folder), years)]))
    fresh = np.array([got[21, s] for s in SEEDS]).astype('float32')
    check = old & np.isfinite(got[1, 42]).all(axis=1)
    rows = np.flatnonzero(check)
    error = max(np.abs(got[1, 42][rows] - base['ensemble'][rows]).max(), np.abs(fresh[:, rows] - bank[:, rows]).max()) if len(rows) else 0.
    daily = np.vstack([base['ensemble'][:m], got[1, 42][m:].astype(base['ensemble'].dtype)])
    h21 = np.vstack([bank.mean(axis=0)[:m], fresh.mean(axis=0)[m:]])
    actual = np.vstack([base['actual'][:m], prices.pct_change().dropna().loc[dates[m:]].to_numpy().astype(base['actual'].dtype)])
    if not all(np.isfinite(v).all() for v in (daily, h21, actual)):
        raise ValueError('Missing forecasts or returns')
    np.savez_compressed(folder / 'forecasts.npz', ensemble=daily, actual=actual, h21=h21)
    pd.DataFrame({'date': dates}).to_csv(folder / 'diagnostics.csv', index=False)
    with ProcessPoolExecutor(workers) as pool:
        done = list(pool.map(replay, [(k, o, str(folder)) for k in NAMES for o in range(L.CYCLE)], chunksize=3))
    net = {k: np.array([r for q, _, r in done if q == k]) for k in NAMES}
    trust = L.trust_series(L.Archive(folder), h21.astype(float), 21)
    return dates, net, trust, float(error)


def rehearse(workers):
    prices = pd.read_csv(L.RESULTS / 'prices.csv', index_col=0, parse_dates=True)
    with tempfile.TemporaryDirectory() as t:
        dates, net, _, _ = experiment(prices, pd.Timestamp('2024-12-31'), (2025,), t, workers)
    paths = np.load(L.RESULTS / 'luck' / 'paths.npz')
    worst = max(np.abs(np.cumprod(1 + net[k], axis=1) / paths[k] - 1).max() for k in NAMES)
    print(f'rehearsal on 2025: largest difference from the archive {worst:.2e}')
    if worst > 1e-3:
        raise SystemExit('Rehearsal does not reproduce the archive')


def download():
    if not (OUT / 'lock.json').exists():
        raise SystemExit('Lock the plan first')
    import yfinance as yf
    from research.engine import ASSETS
    NEW.mkdir(parents=True, exist_ok=True)
    end = datetime.date.today()  # exclusive, so only finished sessions are used
    for a in ASSETS:
        d = yf.Ticker(a).history(start='2025-01-02', end=end.isoformat(), auto_adjust=False)
        d.index = pd.DatetimeIndex(d.index.tz_localize(None).normalize(), name='Date')
        d.to_csv(NEW / f'{a}.csv')
        print(a, len(d), d.index[0].date(), d.index[-1].date())


def extended():
    """Archived prices, then new adjusted closes chained on through their returns."""
    old = pd.read_csv(L.RESULTS / 'prices.csv', index_col=0, parse_dates=True)
    new = pd.DataFrame({a: pd.read_csv(NEW / f'{a}.csv', index_col='Date', parse_dates=True)['Adj Close'] for a in old.columns})
    if new.isna().any().any() or (new <= 0).any().any() or not new.index.is_monotonic_increasing or new.index.duplicated().any():
        raise ValueError('Bad downloaded prices')
    last = old.index[-1]
    both = old.index.intersection(new.index)
    gap = (old.loc[both].pct_change() - new.loc[both].pct_change()).abs().max()
    tail = new.loc[new.index > last]
    return pd.concat([old, tail / new.loc[last] * old.loc[last]]), last, gap


def run(workers):
    lock = json.loads((OUT / 'lock.json').read_text(encoding='utf-8'))
    changed = [f for f, h in fingerprints().items() if lock['sha256'].get(f) != h]
    if changed:
        raise SystemExit(f'Locked files changed: {changed}')
    if (OUT / 'summary.csv').exists():
        raise SystemExit('The test was already run; it runs only once')
    prices, last, gap = extended()
    dates, net, trust, error = experiment(prices, last, (2025, 2026), OUT, workers)
    paths = np.load(L.RESULTS / 'luck' / 'paths.npz')
    drift = max(np.abs(np.cumprod(1 + net[k][:, :len(paths['dates'])], axis=1) / paths[k] - 1).max() for k in NAMES)
    year = np.asarray(dates.year == 2026)
    rows, starts = [], []
    for k, label in NAMES.items():
        r = net[k][:, year]
        nav = np.cumprod(1 + r, axis=1)
        m = L.metrics_by_start(r)
        starts.append(pd.DataFrame({'key': k, 'policy': label, 'start': range(1, L.CYCLE + 1), 'return_2026': nav[:, -1] - 1, 'max_drawdown': m.max_drawdown, 'sharpe': m.sharpe}))
        rows.append(dict(key=k, policy=label, mean_return=(nav[:, -1] - 1).mean(), min_return=nav[:, -1].min() - 1, max_return=nav[:, -1].max() - 1,
            worst_fall=m.max_drawdown.min(), mean_fall=m.max_drawdown.mean(), sharpe=m.sharpe.mean(), volatility=m.volatility.mean()))
    starts = pd.concat(starts)
    by = starts.pivot(index='start', columns='key', values='return_2026')
    summary = pd.DataFrame(rows)
    summary['starts_above_equal'] = [int((by[k] > by['equal']).sum()) for k in summary.key]
    np.savez_compressed(OUT / 'paths.npz', dates=dates[year].strftime('%Y-%m-%d').to_numpy().astype('U10'),
                        **{k: np.cumprod(1 + v[:, year], axis=1).astype('float32') for k, v in net.items()})
    pd.DataFrame({'date': dates[year], 'trust': trust[year]}).to_csv(OUT / 'trust.csv', index=False)
    starts.to_csv(OUT / 'starts.csv', index=False)
    json.dump(dict(locked_at=lock['locked_at'], run_at=datetime.datetime.now().isoformat(timespec='seconds'), first=str(dates[year][0].date()), last=str(dates[year][-1].date()),
        sessions=int(year.sum()), retraining_error=error, archive_drift=float(drift), largest_download_gap={a: float(v) for a, v in gap.items()}), open(OUT / 'evidence.json', 'w'), indent=2)
    summary.to_csv(OUT / 'summary.csv', index=False)
    print((OUT / 'evidence.json').read_text())
    print(summary.round(4).to_string(index=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser()
    for f in ('rehearse', 'lock', 'download', 'run'):
        p.add_argument(f'--{f}', action='store_true')
    p.add_argument('--workers', type=int, default=min(10, os.cpu_count() or 1))
    a = p.parse_args()
    if a.rehearse:
        rehearse(a.workers)
    if a.lock:
        if NEW.exists() or (OUT / 'lock.json').exists():
            raise SystemExit('Already locked, or 2026 data already present')
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / 'PLAN.md').write_text(PLAN, encoding='utf-8')
        (OUT / 'lock.json').write_text(json.dumps(dict(locked_at=datetime.datetime.now().isoformat(timespec='seconds'), sha256=fingerprints()), indent=2), encoding='utf-8')
        print('locked')
    if a.download:
        download()
    if a.run:
        run(a.workers)
