"""Luck Detector: a light, stand-alone presentation screen. Reads only results/luck/.

python scripts/open_luck_detector.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import streamlit as st
from dashboards.luck_lab import LIGHT, available, data, html, luck_views, pct

st.set_page_config(page_title='Luck Detector', page_icon='🎲', layout='wide', initial_sidebar_state='collapsed')
st.markdown("""<style>
.stApp,[data-testid="stHeader"]{background:#f7f9fc!important;color:#191919}
.block-container{max-width:1240px;padding-top:2.6rem}
.stApp p,.stApp li,.stApp label,.stApp h1,.stApp h2,.stApp h3{color:#191919}
.hero{background:linear-gradient(120deg,#e4f0ff,#f1ecff 55%,#e2f8f2);border:1px solid #dbe5f3;border-radius:20px;padding:30px 34px;margin-bottom:18px}
.hero .k{font-size:13px;font-weight:650;color:#2370cd}.hero h1{font-size:2.55rem;line-height:1.1;margin:6px 0 8px;padding:0;letter-spacing:-.02em}
.hero p{font-size:1.06rem;color:#454b55!important;max-width:820px;margin:0}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:4px 0 18px}
.tile{background:#fff;border:1px solid #e3e8ef;border-radius:16px;padding:16px 18px}
.tile .l{font-size:13px;color:#5b616b}.tile .v{font-size:1.95rem;font-weight:700;letter-spacing:-.02em;margin:2px 0}.tile .s{font-size:13px;color:#5b616b;line-height:1.35}
button[data-baseweb="tab"] p{font-size:15px;font-weight:600}
@media(max-width:800px){.tiles{grid-template-columns:repeat(2,1fr)}.hero h1{font-size:1.9rem}}
</style>""", unsafe_allow_html=True)

if not available():
    st.info('Run python scripts/luck_research.py first to create the results.')
    st.stop()

ev, S = data().ev, data().S
full, late = ev['profit']['guarded']['full'], ev['profit']['guarded']['holdout']
html('<div class="hero"><div class="k">BTP II · Neural Alpha Allocation Engine · Rai Krishna</div><h1>Is it skill, or just luck?</h1>'
     '<p>One backtest can look good by accident. This system runs every portfolio in 21 parallel versions, each rebalancing on a different day, '
     'then checks whether the result survives.</p></div>')
tiles = [('Profit engine + trust meter', pct(full['cagr']), f"a year, 2014–2025. Equal split: {pct(full['equal_cagr'])}"),
         ('On 2022–2025, kept apart', pct(late['cagr']), f"a year. It lost to equal split: {pct(late['equal_cagr'])}"),
         ('Luck found in the main policy', f"{S.luck['k05'] * 100:+.1f} pts", f"{pct(S.start1_cagr['k05'])} reported, {pct(S.mean_cagr['k05'])} on average"),
         ('Trading cut by the doubt charge', f"{ev['turnover_cut_min']:.0%}–{ev['turnover_cut_max']:.0%}", 'and it worked on all 21 starts')]
html('<div class="tiles">' + ''.join(f'<div class="tile"><div class="l">{a}</div><div class="v">{b}</div><div class="s">{c}</div></div>' for a, b, c in tiles) + '</div>')

luck_views(LIGHT)
st.caption('Historical simulation, 11 large US stocks that survived to today, 0.10% trading cost, no taxes. The stock choice flatters every portfolio here, including equal split. Research only, not investment advice.')
