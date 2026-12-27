"""Luck and profit views: 21 start days, trust meter, profit engine and seed study.

Shared by the research terminal (dark) and the stand-alone Luck Detector (light). Reads only results/luck/.
"""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

R = Path(__file__).resolve().parents[1] / 'results' / 'luck'
DASH = {'guarded': 'solid', 'k05': 'dot', 'equal': 'dash'}
LIGHT = SimpleNamespace(blue='#257de0', orange='#f47230', aqua='#00b894', quiet='#c9ced6', ink='#191919', ink2='#5b616b', grid='#eceef2', axis='#cfd5de',
    surface='#fff', edge='#e3e8ef', head='#edf3fb', line='#edf0f4', track='#dfe4eb', dot='#84b9f3', mean='#0e3d7e', warn=('#fff8e8', '#f3dfae'), good=('#eefaf2', '#c5e8d0'),
    ramp=[[0, '#cce3fd'], [.5, '#338ced'], [1, '#0e3d7e']])
DARK = SimpleNamespace(blue='#3987e5', orange='#d95926', aqua='#199e70', quiet='#4b4b48', ink='#ffffff', ink2='#c3c2b7', grid='#2c2c2a', axis='#383835',
    surface='#1a1a19', edge='rgba(255,255,255,0.10)', head='#232321', line='#2c2c2a', track='#343432', dot='#6da7ec', mean='#ffffff', warn=('#2a2415', '#5a4a1c'), good=('#14241b', '#24513a'),
    ramp=[[0, '#0d366b'], [.5, '#3987e5'], [1, '#cde2fb']])
pct = '{:.1%}'.format
html = lambda s: st.markdown(s, unsafe_allow_html=True)


T26 = R.parent / 'test_2026'


def has_2026():
    return (T26 / 'summary.csv').exists()


@st.cache_data
def load_2026(stamp):
    z = np.load(T26 / 'paths.npz')
    return SimpleNamespace(S=pd.read_csv(T26 / 'summary.csv').set_index('key'), ev=json.loads((T26 / 'evidence.json').read_text(encoding='utf-8')),
        starts=pd.read_csv(T26 / 'starts.csv'), paths={k: z[k] for k in z.files})


def data_2026():
    return load_2026((T26 / 'summary.csv').stat().st_mtime)


def available():
    return (R / 'evidence.json').exists()


@st.cache_data
def load(stamp):
    read = lambda n, **k: pd.read_csv(R / n, **k)
    z = np.load(R / 'paths.npz')
    return SimpleNamespace(ev=json.loads((R / 'evidence.json').read_text(encoding='utf-8')), S=read('summary.csv').set_index('key'), starts=read('starts.csv'),
        seeds=read('seed_grid.csv'), trust=read('trust.csv', parse_dates=['date']), weights=read('weights_guarded.csv', parse_dates=['date']),
        selection=read('profit_selection.csv'), paths={k: z[k] for k in z.files})


def data():
    return load((R / 'evidence.json').stat().st_mtime)


def css(P):
    html(f"""<style>
.say{{background:{P.surface};border:1px solid {P.edge};border-radius:14px;padding:13px 17px;margin:6px 0 14px;font-size:15px;line-height:1.5;color:{P.ink}}}
.say.warn{{background:{P.warn[0]};border-color:{P.warn[1]}}}.say.good{{background:{P.good[0]};border-color:{P.good[1]}}}
.tb{{width:100%;border-collapse:collapse;background:{P.surface};border:1px solid {P.edge};font-size:14px;margin:4px 0 14px;color:{P.ink}}}
.tb th{{background:{P.head};text-align:left;padding:9px 11px;font-weight:650;color:{P.ink}}}.tb td{{padding:8px 11px;border-top:1px solid {P.line};color:{P.ink}}}
.tb td:not(:first-child),.tb th:not(:first-child){{text-align:right;font-variant-numeric:tabular-nums}}
@media(max-width:800px){{.tb{{display:block;overflow-x:auto}}}}
</style>""")


def table(head, rows):
    html('<table class="tb"><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>' +
         ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table>')


def luck_views(P):
    """Draw the five tabs in palette P."""
    D = data()
    ev, S, starts, seeds, trust, weights, selection, paths = D.ev, D.S, D.starts, D.seeds, D.trust, D.weights, D.selection, D.paths
    dates, name = pd.to_datetime(paths['dates']), S.policy.to_dict()
    full, late, early = (ev['profit']['guarded'][k] for k in ('full', 'holdout', 'development'))
    first = ev['profit']['growth']['holdout']
    C = {'guarded': P.blue, 'k05': P.orange, 'equal': P.aqua}      # colour follows the portfolio everywhere
    css(P)

    def say(s, kind=''):
        html(f'<div class="say {kind}">{s}</div>')

    def show(fig, height=420, key=None, legend=True):
        fig.update_layout(height=height, paper_bgcolor=P.surface, plot_bgcolor=P.surface, font=dict(color=P.ink, size=13, family='system-ui, Segoe UI, sans-serif'),
            margin=dict(l=16, r=24, t=44 if legend else 20, b=16), showlegend=legend, legend=dict(orientation='h', y=1.02, yanchor='bottom', x=0, font_color=P.ink),
            hoverlabel=dict(bgcolor=P.surface, font_color=P.ink, bordercolor=P.axis))
        axis = dict(gridcolor=P.grid, zerolinecolor=P.axis, linecolor=P.axis, tickfont_color=P.ink2, title_font_color=P.ink2, automargin=True)
        fig.update_xaxes(**axis)
        fig.update_yaxes(**axis)
        st.plotly_chart(fig, width='stretch', theme=None, key=f'luck_{key}', config={'displayModeBar': False})

    t1, t2, t3, t4, t6, t5 = st.tabs(['21 parallel portfolios', 'Skill or luck', 'Trust meter', 'Profit engine', '2026 test', 'Day or seed'])
    with t1:
        a, b = st.columns([1, 1])
        order = ['k05', 'k1', 'k0', 'gated', 'h21', 'h21trust', 'guarded', 'growth', 'equal', 'control', 'trust1']
        key = a.selectbox('Portfolio', order, format_func=name.get)
        pick = b.slider('Which day does rebalancing start?', 1, 21, 1)
        nav, step = paths[key], slice(None, None, 5)
        fig = go.Figure()
        for o in range(21):
            if o != pick - 1:
                fig.add_scatter(x=dates[step], y=nav[o][step], mode='lines', line=dict(color=P.quiet, width=1), hoverinfo='skip',
                                name='The other 20 starts', legendgroup='o', showlegend=o == (1 if pick == 1 else 0))
        fig.add_scatter(x=dates[step], y=nav[pick - 1][step], mode='lines', name=f'Start day {pick}', line=dict(color=C.get(key, P.blue), width=3),
                        hovertemplate='%{x|%d %b %Y}<br>$1 became $%{y:.2f}<extra></extra>')
        fig.update_yaxes(title='Value of $1', tickprefix='$')
        show(fig, 440, 'paths')
        m = starts[starts.key == key].set_index('start')
        end = nav[:, -1]
        say(f'<b>{name[key]}, start day {pick}:</b> {pct(m.cagr[pick])} a year, ranked {int((m.cagr > m.cagr[pick]).sum()) + 1} of 21. '
            f'Same rules, same stocks, yet $1 ends anywhere from <b>${end.min():.2f}</b> to <b>${end.max():.2f}</b> depending only on the start day.')
        fig = go.Figure(go.Bar(x=m.index, y=m.cagr, marker=dict(color=[C.get(key, P.blue) if i == pick else P.quiet for i in m.index], cornerradius=4),
                               hovertemplate='Start day %{x}<br>%{y:.2%} a year<extra></extra>'))
        fig.add_hline(y=m.cagr.mean(), line=dict(color=P.ink2, width=1.5, dash='dash'), annotation_text=f'average {pct(m.cagr.mean())}', annotation_font_color=P.ink, annotation_bgcolor=P.surface)
        fig.update_yaxes(tickformat='.0%', title='Return a year')
        fig.update_xaxes(title='Start day', dtick=1)
        show(fig, 280, 'bars', False)
    with t2:
        keys = S.sort_values('mean_cagr').index
        fig = go.Figure()
        for k in keys:
            fig.add_scatter(x=[S.min_cagr[k], S.max_cagr[k]], y=[name[k]] * 2, mode='lines', line=dict(color=P.track, width=9), hoverinfo='skip', showlegend=False)
        s = starts.set_index('key').loc[keys]
        fig.add_scatter(x=s.cagr, y=s.policy, mode='markers', name='One of the 21 starts', marker=dict(size=8, color=P.dot, line=dict(color=P.surface, width=1)),
                        customdata=s.start, hovertemplate='%{y}<br>Start day %{customdata}: %{x:.2%}<extra></extra>')
        fig.add_scatter(x=S.mean_cagr[keys], y=S.policy[keys], mode='markers+text', name='Average', marker=dict(size=13, color=P.mean, symbol='diamond', line=dict(color=P.surface, width=2)),
                        text=[pct(v) for v in S.mean_cagr[keys]], textposition='top center', textfont=dict(color=P.ink, size=12), hovertemplate='%{y}<br>Average %{x:.2%}<extra></extra>')
        fig.add_scatter(x=S.start1_cagr[keys], y=S.policy[keys], mode='markers', name='Start day 1 (the usual single test)', marker=dict(size=13, color='rgba(0,0,0,0)', line=dict(color=P.orange, width=2.5)),
                        hovertemplate='%{y}<br>Start day 1: %{x:.2%}<extra></extra>')
        fig.update_xaxes(tickformat='.0%', title='Return a year, 2014–2025')
        show(fig, 600, 'dots')
        say('<b>How to read it:</b> a wide spread means the result depends on luck. If the orange ring sits right of the diamond, a single test would have looked better than the truth.')
        table(['Portfolio', 'Single test', 'Average of 21', 'Lowest', 'Highest', 'Sharpe', 'Worst fall', 'Trading a year'],
              [[name[k], pct(S.start1_cagr[k]), f'<b>{pct(S.mean_cagr[k])}</b>', pct(S.min_cagr[k]), pct(S.max_cagr[k]), f'{S.mean_sharpe[k]:.2f}', pct(S.worst_fall[k]), f'{S.mean_turnover[k]:.1f}×'] for k in keys[::-1]])
        say(f"<b>The finding that survives:</b> the doubt charge cut trading by {ev['turnover_cut_min']:.0%} to {ev['turnover_cut_max']:.0%} on every start, and κ=1 earned more than κ=0 on {ev['k1_beats_k0']} of 21. "
            'The 21 starts share one market history, so they are not 21 independent proofs.', 'good')
    with t3:
        monthly = trust.set_index('date').h21.resample('ME').mean()
        fig = go.Figure(go.Scatter(x=monthly.index, y=monthly, mode='lines', line=dict(color=P.blue, width=3), fill='tozeroy', fillcolor='rgba(37,125,224,.12)',
                                   hovertemplate='%{x|%b %Y}<br>Trust %{y:.0%}<extra></extra>'))
        fig.update_yaxes(tickformat='.0%', range=[0, 1.05], title='Trust in the 21-day models')
        show(fig, 400, 'trust', False)
        y = trust.groupby(trust.date.dt.year).h21.mean()
        say(f'<b>The system learned to doubt its own AI.</b> The meter compares two years of past predictions with what really happened. It averaged {y[2021]:.0%} in 2021, then fell to {y[2022]:.0%} in 2022 and {y[2023]:.0%} in 2023, when the predictions stopped working.')
        say(f"<b>Did that help?</b> On 2022–2025 the profit engine earned {pct(late['cagr'])} a year with it and {pct(first['cagr'])} without it. Equal split still earned more: {pct(late['equal_cagr'])}. The meter reacts with a delay, because it must wait 21 days to see each outcome.")
        st.latex(r'\text{trust}_t=\min\!\left(1,\max\!\left(0,\frac{\sum \hat y\,y}{\sum \hat y^{2}}\right)\right)')
        st.caption('ŷ = predicted 21-day return compared with the 11-stock average · y = what really happened · summed over the last 504 trading days with known outcomes')
    with t4:
        fig = go.Figure()
        for k in ('guarded', 'equal', 'k05'):
            v = paths[k].mean(axis=0)
            fig.add_scatter(x=dates[::5], y=v[::5], mode='lines', name=name[k], line=dict(color=C[k], width=3, dash=DASH[k]), hovertemplate='$%{y:.2f}')
            fig.add_annotation(x=dates[-1], y=v[-1], text=f'<b>${v[-1]:.2f}</b>', showarrow=False, xanchor='left', xshift=6, font_color=P.ink)
        fig.add_vrect(x0=pd.Timestamp('2022-01-01'), x1=dates[-1], fillcolor='#f2a600', opacity=.09, line_width=0, annotation_text='2022–2025, kept apart', annotation_position='top left', annotation_font_color=P.ink2)
        fig.update_layout(hovermode='x unified')
        fig.update_yaxes(title='Value of $1 (average of 21 starts)', tickprefix='$')
        fig.update_xaxes(range=[dates[0], dates[-1] + pd.Timedelta(days=260)])
        show(fig, 460, 'growth')
        table(['Average of 21 starts', 'Profit engine + trust', 'Equal split', 'Starts it won'],
              [[lab, f"<b>{pct(p['cagr'])}</b>", pct(p['equal_cagr']), f"{p['wins']} of 21"] for lab, p in
               [('2014–2021 (settings chosen here)', early), ('2022–2025 (kept apart)', late), ('All years', full)]]
              + [['Sharpe ratio, all years', f"{full['sharpe']:.2f}", f"{full['equal_sharpe']:.2f}", '–'], ['Worst fall, all years', pct(full['drawdown']), pct(full['equal_drawdown']), '–']])
        lo, hi = full['active_ci95']
        say(f"<b>Say this honestly:</b> it earned more than equal split over the full period, but it took more risk and it lost to equal split on 2022–2025. The likely yearly gap runs from {lo:+.1%} to {hi:+.1%}, which includes zero, so extra profit is <b>not proven</b>. "
            'The trust meter was added after seeing that the first version failed on 2022–2025, so those years are no longer a fully fresh test for it.', 'warn')
        st.markdown('**What it held, average by year**')
        w = weights.set_index('date').groupby(lambda d: d.year).mean()
        w = w[w.mean().sort_values().index]
        fig = go.Figure(go.Heatmap(z=w.T, x=w.index.astype(str), y=w.columns, colorscale=P.ramp, zmin=0, zmax=.2, xgap=2, ygap=2, texttemplate='%{z:.0%}',
                                   colorbar=dict(tickformat='.0%', title='Weight'), hovertemplate='%{y}, %{x}: %{z:.1%}<extra></extra>'))
        show(fig, 430, 'weights', False)
        with st.expander('All 27 settings tried'):
            table(['Signal', 'Doubt κ', 'Caution', 'Return 2014–2021'], [[r.signal, r.kappa, r.tracking, pct(r.dev_cagr) + (' ✓ chosen' if r.chosen else '')] for r in selection.sort_values('dev_cagr', ascending=False).itertuples()])
    with t6:
        if has_2026():
            N = data_2026()
            Q, day = N.S, pd.to_datetime(N.paths['dates'])
            g, e = Q.loc['guarded'], Q.loc['equal']
            say(f"<b>Tested on prices it had never seen.</b> The plan, code and settings were locked before any 2026 price was downloaded. The test ran once, from {day[0]:%d %B} to {day[-1]:%d %B %Y}.")
            fig = go.Figure()
            for o in range(21):
                fig.add_scatter(x=day, y=N.paths['guarded'][o], mode='lines', line=dict(color=P.quiet, width=1), hoverinfo='skip', name='Profit engine, all 21 starts', legendgroup='o', showlegend=o == 0)
            for k in ('guarded', 'equal'):
                fig.add_scatter(x=day, y=N.paths[k].mean(axis=0), mode='lines', name=name[k] + ', average', line=dict(color=C[k], width=3, dash=DASH[k]), hovertemplate='%{x|%d %b}<br>$1 became $%{y:.2f}<extra></extra>')
            fig.update_yaxes(title='Value of $1 during 2026', tickprefix='$')
            show(fig, 420, 'y2026')
            order = Q.mean_return.sort_values(ascending=False).index
            table(['Portfolio', 'Return in 2026', 'Lowest start', 'Highest start', 'Worst fall', 'Starts ahead of equal split'],
                  [[Q.policy[k], f'<b>{pct(Q.mean_return[k])}</b>', pct(Q.min_return[k]), pct(Q.max_return[k]), pct(Q.worst_fall[k]), '–' if k == 'equal' else f'{Q.starts_above_equal[k]} of 21'] for k in order])
            say(f"<b>The profit engine did not beat the equal split.</b> It earned {pct(g.mean_return)} against {pct(e.mean_return)}, and was ahead on {int(g.starts_above_equal)} of 21 start days. The lead it built before 2022 did not continue. One year is a short test, but it is the fairest one here.", 'warn')
        else:
            st.info('Run python scripts/test_2026.py to create the 2026 results.')
    with t5:
        h = {'1-day models': 1, '21-day models': 21}[st.radio('Models', ['1-day models', '21-day models'], horizontal=True)]
        g = seeds[seeds.horizon == h].pivot(index='seed', columns='start', values='cagr').sort_index()
        fig = go.Figure(go.Heatmap(z=g, x=g.columns, y=[f'Seed {s}' for s in g.index], colorscale=P.ramp, zmin=seeds.cagr.min(), zmax=seeds.cagr.max(), xgap=2, ygap=2,
                                   colorbar=dict(tickformat='.0%', title='Return'), hovertemplate='%{y}, start day %{x}<br>%{z:.2%} a year<extra></extra>'))
        fig.update_xaxes(title='Start day', dtick=1)
        fig.update_yaxes(autorange='reversed')
        show(fig, 420, 'seeds', False)
        q, z = ev['seed_study'][str(h)], ev['seed_study']
        say(f"<b>210 backtests.</b> Changing the start day moves the return by about {q['start_sd'] * 100:.1f} points. Retraining the neural networks with a new seed moves it by only about {q['seed_sd'] * 100:.1f}. The columns differ; the rows barely do.")
        say(f"<b>Predicting the period you hold helps:</b> 21-day models averaged {pct(z['21']['mean'])} a year against {pct(z['1']['mean'])} for 1-day models under the same main policy, and depended much less on the start day. Their gain over using no predictions ({pct(S.mean_cagr['control'])}) is still too small to call proven.", 'good')
