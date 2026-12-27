"""Light charts for the luck audit chapter. Every number is read from results/luck."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

R = Path(__file__).resolve().parents[1] / 'results'
L, F = R / 'luck', R / 'figures'
BLUE, ORANGE, GREEN, PALE = '#2F7DB5', '#D36539', '#259A70', '#A9C4EB'
INK, SUB, LINE = '#24364F', '#55657C', '#D5DCE6'
plt.rcParams.update({'font.family': ['Segoe UI', 'DejaVu Sans'], 'font.size': 8, 'text.color': INK,
    'axes.edgecolor': LINE, 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 8.6, 'axes.titleweight': 'bold',
    'axes.titlecolor': INK, 'axes.titlelocation': 'left', 'axes.grid': True, 'axes.grid.axis': 'y',
    'grid.color': '#EBEFF4', 'grid.linewidth': .7, 'axes.axisbelow': True, 'xtick.major.size': 0, 'ytick.major.size': 0})
PCT = PercentFormatter(1, decimals=0)

starts = pd.read_csv(L / 'starts.csv')
summary = pd.read_csv(L / 'summary.csv').set_index('key')
paths = np.load(L / 'paths.npz', allow_pickle=True)
dates = pd.to_datetime(paths['dates'])
evidence = json.loads((L / 'evidence.json').read_text(encoding='utf-8'))
by_start = starts.pivot(index='start', columns='key', values='cagr')


def save(fig, name):
    fig.savefig(F / f'{name}.png', dpi=300, facecolor='white')
    plt.close(fig)


def fan():
    fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.55), width_ratios=[1.25, 1], layout='constrained')
    a = ax[0]
    for p in paths['k05']:
        a.plot(dates, p, color=PALE, lw=.7)
    a.plot(dates, paths['k05'][0], color=BLUE, lw=1.7, label='Published start (1)')
    a.plot(dates, paths['control'].mean(0), color=GREEN, lw=1.7, label='No predictions, average')
    a.plot([], [], color=PALE, lw=1.2, label='Main policy, all 21 starts')
    end = paths['k05'][:, -1]
    a.set_title(f'\\$1 ends between \\${end.min():.2f} and \\${end.max():.2f}')
    a.set_ylabel('Value of $1'.replace('$', '\\$'))
    a.legend(frameon=False, fontsize=7, loc='upper left')
    b, s = ax[1], by_start['k05']
    b.bar(s.index, s, color=[BLUE if i == 1 else PALE for i in s.index], width=.72)
    b.axhline(by_start['control'].mean(), color=GREEN, lw=1.4)
    b.text(21.5, by_start['control'].mean() + .0012, 'No predictions, average', ha='right', va='bottom', fontsize=7, color=INK)
    b.set(title='Main policy: yearly return by start', xlabel='Start (first rebalance day)', xticks=[1, 6, 11, 16, 21], ylim=(0, .138))
    b.yaxis.set_major_formatter(PCT)
    save(fig, 'luck_fan')


def strips():
    order = ['equal', 'guarded', 'growth', 'control', 'trust1', 'h21trust', 'h21', 'k1', 'gated', 'k05', 'k0']
    fig, a = plt.subplots(figsize=(6.4, 3.15), layout='constrained')
    for y, k in enumerate(order[::-1]):
        v, c = by_start[k], ORANGE if k in ('growth', 'guarded') else GREEN if k in ('control', 'equal') else BLUE
        a.plot([v.min(), v.max()], [y, y], color=c, alpha=.22, lw=7, solid_capstyle='round')
        a.scatter(v, np.full(21, y), s=9, color=c, alpha=.55, lw=0)
        a.scatter(v.mean(), y, s=44, color=c, edgecolor='white', lw=1.2, zorder=3)
        a.scatter(v[1], y, s=34, marker='D', facecolor='white', edgecolor=INK, lw=1, zorder=4)
        a.text(.243, y, f'{v.mean():.2%}', ha='right', va='center', fontsize=8, fontweight='bold')
    a.set_yticks(range(len(order)), [summary.policy[k] for k in order[::-1]], fontsize=8, color=INK)
    a.set(xlim=(.05, .245), ylim=(-.6, len(order) - .1), xlabel='Yearly return after costs', xticks=[.05, .10, .15, .20])
    a.xaxis.set_major_formatter(PCT)
    a.grid(axis='x', visible=True); a.grid(axis='y', visible=False); a.spines['left'].set_visible(False)
    a.text(.243, len(order) - .42, 'Average', ha='right', fontsize=7, color=SUB)
    a.scatter([], [], s=9, color=SUB, label='one start'); a.scatter([], [], s=44, color=SUB, label='average of 21')
    a.scatter([], [], s=34, marker='D', facecolor='white', edgecolor=INK, label='start 1, the single test')
    fig.legend(*a.get_legend_handles_labels(), frameon=False, fontsize=7.5, ncols=3, loc='outside upper center')
    save(fig, 'luck_starts')


def seeds():
    g = pd.read_csv(L / 'seed_grid.csv')
    fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.35), sharey=True, layout='constrained')
    for a, h, name in zip(ax, (1, 21), ('Models trained for 1 day', 'Models trained for 21 days')):
        p, e = g[g.horizon == h].pivot(index='start', columns='seed', values='cagr'), evidence['seed_study'][str(h)]
        a.fill_between(p.index, p.min(axis=1), p.max(axis=1), color=PALE, alpha=.75, lw=0, label='range of 10 seeds')
        a.plot(p.index, p.mean(axis=1), color=BLUE, lw=1.7, marker='o', ms=3.4, label='average of 10 seeds')
        a.set(title=f"{name}\nday changes it by {e['start_sd']*100:.2f} points, seed by {e['seed_sd']*100:.2f}",
              xlabel='Start (first rebalance day)', xticks=[1, 6, 11, 16, 21], ylim=(.04, .145))
        a.yaxis.set_major_formatter(PCT)
    ax[0].set_ylabel('Yearly return'); ax[1].legend(frameon=False, fontsize=7, loc='lower right')
    save(fig, 'luck_seeds')


def trust():
    t = pd.read_csv(L / 'trust.csv', parse_dates=['date'])
    fig, a = plt.subplots(figsize=(6.4, 1.95), layout='constrained')
    a.axvspan(pd.Timestamp('2022-01-01'), pd.Timestamp('2025-12-31'), color='#FEF5EA', lw=0)
    a.fill_between(t.date, t.h21, color=PALE, alpha=.55, lw=0)
    a.plot(t.date, t.h21, color=BLUE, lw=1.5)
    for y, v in t.groupby(t.date.dt.year).h21.mean().items():
        a.text(pd.Timestamp(f'{y}-07-01'), 1.04, f'{v:.2f}', ha='center', fontsize=7.4, fontweight='bold')
    a.set(ylim=(0, 1.15), yticks=[0, .5, 1], title='Trust in the 21-day models (yearly average on top)',
          xlim=(pd.Timestamp('2014-01-01'), pd.Timestamp('2025-12-31')))
    save(fig, 'luck_trust')


def profit():
    fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.75), width_ratios=[1.35, 1], layout='constrained')
    a = ax[0]
    a.axvspan(pd.Timestamp('2022-01-01'), pd.Timestamp('2025-12-31'), color='#FEF5EA', lw=0)
    for k, c, n in (('guarded', ORANGE, 'Profit engine + trust'), ('equal', GREEN, 'Equal split'), ('k05', BLUE, 'Main policy')):
        m = paths[k].mean(0)
        a.plot(dates, m, color=c, lw=1.7, label=f'{n}: \\${m[-1]:.2f}')
    a.set(title='Value of \\$1, average of 21 starts', xlim=(dates[0], dates[-1]), ylim=(0, 10))
    a.legend(frameon=False, fontsize=7.4, loc='upper left')
    a.text(pd.Timestamp('2024-01-01'), .35, 'later years', ha='center', fontsize=7, color=SUB)
    b, e = ax[1], evidence['profit']['guarded']
    for i, period in enumerate(('development', 'holdout')):
        for d, key, c in ((-.2, 'cagr', ORANGE), (.2, 'equal_cagr', GREEN)):
            v = e[period][key]
            b.bar(i + d, v, width=.36, color=c)
            b.text(i + d, v + .004, f'{v:.1%}', ha='center', fontsize=7.6, fontweight='bold')
    b.set(title='Yearly return by period', ylim=(0, .27))
    b.set_xticks([0, 1], ['2014–2021\n(settings chosen here)', '2022–2025\n(not used to choose)'], color=INK)
    b.yaxis.set_major_formatter(PCT)
    save(fig, 'luck_profit')


def test_2026():
    T = R / 'test_2026'
    z, s = np.load(T / 'paths.npz'), pd.read_csv(T / 'summary.csv').set_index('key')
    day = pd.to_datetime(z['dates'])
    fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.45), width_ratios=[1.2, 1], layout='constrained')
    a = ax[0]
    for p in z['guarded']:
        a.plot(day, p, color='#F3D3C5', lw=.6)
    a.plot([], [], color='#F3D3C5', lw=1.2, label='Profit engine, all 21 starts')
    for k, c, n in (('guarded', ORANGE, 'Profit engine, average'), ('equal', GREEN, 'Equal split, average')):
        a.plot(day, z[k].mean(0), color=c, lw=1.8, label=n)
    a.set(title='Value of \\$1 during 2026', xlim=(day[0], day[-1]))
    a.xaxis.set_major_locator(matplotlib.dates.MonthLocator((1, 4, 7, 10)))
    a.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%b'))
    a.legend(frameon=False, fontsize=7, loc='upper left')
    b, order = ax[1], s.mean_return.sort_values().index
    names = {'guarded': 'Profit engine\n+ trust meter', 'growth': 'Profit engine', 'equal': 'Equal split', 'h21': '21-day models', 'control': 'No predictions', 'k05': 'Main policy'}
    b.barh([names[k] for k in order], s.mean_return[order], height=.62, color=[ORANGE if k == 'guarded' else GREEN if k == 'equal' else PALE for k in order])
    for i, k in enumerate(order):
        b.text(s.mean_return[k] + .004, i, f'{s.mean_return[k]:.1%}', va='center', fontsize=7.6, fontweight='bold')
    b.set(title='Return in 2026, average of 21 starts', xlim=(0, .25)); b.xaxis.set_major_formatter(PCT)
    b.grid(axis='y', visible=False); b.tick_params(axis='y', labelsize=7.4)
    save(fig, 'luck_2026')


if __name__ == '__main__':
    fan(); strips(); seeds(); trust(); profit(); test_2026()
    print('Luck figures written')
