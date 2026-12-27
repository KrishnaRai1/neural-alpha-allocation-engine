import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import json
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dashboards import theme as T
from dashboards.workbench import workbench, architecture
from dashboards.conviction import conviction_lab
from dashboards import luck_lab as LK
from dashboards.math_content import MATH, LABELS
from analytics.performance_metrics import portfolio_metrics as metrics
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'results'
st.set_page_config(page_title='Neural Alpha | Research Terminal',page_icon='◈',layout='wide')
st.markdown(T.CSS,unsafe_allow_html=True)

@st.cache_data
def load(stamp):
    return (pd.read_csv(R/'ledger.csv',parse_dates=['date']),pd.read_csv(R/'summary.csv'),pd.read_csv(R/'diagnostics.csv',parse_dates=['date']),json.loads((R/'facts.json').read_text()))
if not (R/'facts.json').exists():
    st.info('Run python research/engine.py to create the dated research artifacts.'); st.stop()
ledger,summary,diag,facts=load((R/'facts.json').stat().st_mtime)
ledger=pd.concat([ledger,pd.read_csv(R/'robust_ledger.csv',parse_dates=['date'])],ignore_index=True)
summary=pd.concat([summary,pd.read_csv(R/'robust_summary.csv')],ignore_index=True)

# ---------------------------------------------------------------- sidebar
st.sidebar.markdown(
    "<div class='sb-brand-card'><div class='sb-brand-top'><div class='sb-brand-icon'>◈</div><div>"
    "<div class='sb-brand-title'>Neural Alpha Terminal</div><div class='sb-brand-sub'>Forecast-to-Decision Allocation</div></div></div>"
    "<div class='sb-status-strip'><div class='sb-live-pill'><span class='sb-pulse-dot'></span><span>Research archive</span></div>"
    "<div class='sb-ver-tag'>BTP II · 2026–27</div></div></div>",unsafe_allow_html=True)
st.sidebar.markdown("<div class='sb-sec-header'><span>WORKSPACES</span><span class='sb-sec-badge'>7 VIEWS</span></div>",unsafe_allow_html=True)
NAV={'Overview':'◉  Overview','Allocation desk':'⚖  Allocation Desk','Conviction lab':'🎯  Conviction Lab','Luck':'🎲  Luck & Profit','Mathematics':'∑  Mathematics','Models':'⚡  Models & Architecture','Evidence':'🔬  Evidence & Risk'}
page=st.sidebar.radio('Workspace',list(NAV),format_func=NAV.get,label_visibility='collapsed')
st.sidebar.markdown("<div class='sb-divider'></div>",unsafe_allow_html=True)
period=st.sidebar.selectbox('Evaluation window',['Full OOS','Development','Retrospective holdout'])
strategies=list(ledger.strategy.unique());selected=st.sidebar.selectbox('Portfolio',strategies,index=strategies.index('Conviction-gated'))
st.sidebar.markdown("<div class='sb-divider'></div>",unsafe_allow_html=True)
st.sidebar.markdown(
    "<div class='sb-sec-header'><span>AUDIT & CONTRACTS</span><span class='sb-sec-badge'>CAUSAL</span></div><div class='sb-spec-card'>"
    +''.join(f"<div class='sb-spec-row'><span class='sb-spec-k'>{k}</span><span class='sb-spec-v'>{v}</span></div>" for k,v in [('Universe','11 US large caps'),('OOS window',f"{facts['oos_start'][:4]} – {facts['oos_end'][:4]} ({facts['oos_days']:,} sessions)"),('Models','Ridge · LSTM · Transformer'),('Rebalance','Every 21 sessions'),('Costs','10 bp one-way'),('Fills','Adjusted close t−1')])
    +"<div class='sb-audit-badge'><span>✓</span> Features end t−2 · No look-ahead</div></div>"
    "<div style='margin-top:12px;font-size:11px;color:#898781'>IIT Kharagpur · Rai Krishna · 23CH3FP03<br/>Historical research · not a broker</div>",unsafe_allow_html=True)

d=ledger.copy()
if period=='Development':d=d[d.date<'2022-01-01']
elif period=='Retrospective holdout':d=d[d.date>='2022-01-01']
pivot=d.pivot(index='date',columns='strategy',values='net');chosen=d[d.strategy==selected];m=metrics(chosen.net)

def chart(fig,height=400,title=''):
    T.layout(fig,title=title,height=height);fig.update_layout(colorway=T.SERIES);st.plotly_chart(fig,width='stretch')
def tiles_for(m,label):
    st.markdown(T.tiles([('Net CAGR',f"{m['cagr']:.2%}",label,T.SERIES[0]),('Volatility',f"{m['volatility']:.2%}",'annualized',T.SERIES[2]),('Sharpe',f"{m['sharpe']:.2f}",'risk-free 0',T.SERIES[3]),('Max drawdown',f"{m['max_drawdown']:.1%}",'peak to trough',T.SERIES[1])]),unsafe_allow_html=True)

# ---------------------------------------------------------------- pages
if page=='Overview':
    S=summary[summary.period=='Full OOS'].set_index('strategy');g,b,rc=S.loc['Conviction-gated'],S.loc['Robust allocation'],S.loc['Risk-only control']
    st.markdown(T.hero('BTP II · Neural Alpha Allocation Engine','When is a forecast worth trading?','Causal neural forecasts feed a robust, cost-aware optimizer under asset, sector and volatility limits. Every forecast must clear an alpha hurdle before it can move the book, and every result is compared with a matched control.'),unsafe_allow_html=True)
    if LK.available():
        q=LK.data();gd,late,avg=q.ev['profit']['guarded']['full'],q.ev['profit']['guarded']['holdout'],q.S.mean_cagr
        new26=''
        if LK.has_2026():
            y26=LK.data_2026().S.mean_return;new26=f" In a locked test on 2026 prices it had never seen, it made <b>{y26['guarded']:.2%}</b> against <b>{y26['equal']:.2%}</b> for equal split."
        st.markdown(T.head('Average of 21 start days','net return a year, 2014–2025, after costs'),unsafe_allow_html=True)
        st.markdown(T.tiles([('Profit engine · new',f"{gd['cagr']:.2%}",f"{(gd['cagr']-gd['equal_cagr'])*100:+.1f} points vs equal split",T.SERIES[2]),('Equal split',f"{gd['equal_cagr']:.2%}",'same money in all 11 stocks',T.SERIES[3]),('Risk-only control',f"{avg['control']:.2%}",'no predictions used',T.SERIES[1]),('Robust base',f"{avg['k05']:.2%}",f"{q.S.start1_cagr['k05']:.2%} in the single test",T.SERIES[0])]),unsafe_allow_html=True)
        st.markdown(T.callout('info',f"<b>Read this with the profit number.</b> The profit engine took more risk (worst fall {gd['drawdown']:.1%} against {gd['equal_drawdown']:.1%} for equal split), and in 2022–2025 it earned {late['cagr']:.2%} a year against {late['equal_cagr']:.2%}. Its extra profit is not proven.{new26} Open <b>Luck &amp; Profit</b> in the menu for the details."),unsafe_allow_html=True)
        st.markdown(T.head('Single test, one start day','the first published results'),unsafe_allow_html=True)
    st.markdown(T.tiles([('Conviction-gated CAGR',f'{g.cagr:.2%}',f'{g.cagr-b.cagr:+.2%} vs robust base',T.SERIES[2]),('Robust base CAGR',f'{b.cagr:.2%}',f'turnover {b.annual_turnover:.1f}× NAV',T.SERIES[0]),('Risk-only control',f'{rc.cagr:.2%}','same optimizer, zero alpha',T.SERIES[1]),('Turnover cut κ 0→1','37.7%','9.32× → 5.81× NAV',T.SERIES[3])]),unsafe_allow_html=True)
    st.markdown(T.callout('warn','<b>Verdict.</b> Uncertainty restraint reliably cuts trading. Larger forecasts were <i>not</i> more reliable, so gating weak ideas helps a little; but the matched risk-only control still has the highest CAGR and neural alpha is not proven.'),unsafe_allow_html=True)
    st.markdown(T.head('Capital growth after costs',f'{period} · selected: {selected}'),unsafe_allow_html=True)
    compare=st.multiselect('Compare portfolios',strategies,default=list(dict.fromkeys([selected,'Robust allocation','Risk-only control','Equal weight'])))or[selected]
    nav=(1+pivot[compare]).cumprod();chart(px.line(nav,labels={'value':'Growth of $1','date':'','variable':''}),430)
    tiles_for(m,selected)
    c1,c2=st.columns(2)
    with c1:
        st.markdown(T.head('Drawdown'),unsafe_allow_html=True);chart(px.line(nav/nav.cummax()-1,labels={'value':'Drawdown','date':'','variable':''}),300)
    with c2:
        st.markdown(T.head('Return and risk','each point is one portfolio'),unsafe_allow_html=True)
        z=summary[summary.period==period];fig=px.scatter(z,x='volatility',y='cagr',hover_name='strategy',color='sharpe',color_continuous_scale='Teal');fig.update_traces(marker_size=13);fig.update_xaxes(tickformat='.0%');fig.update_yaxes(tickformat='.0%');chart(fig,300)
    st.markdown(T.head('Calendar returns'),unsafe_allow_html=True)
    annual=(1+pivot[compare]).resample('YE').prod()-1;annual.index=annual.index.year.astype(str)
    chart(px.imshow(annual.T,text_auto='.0%',color_continuous_scale='RdBu',color_continuous_midpoint=0,aspect='auto'),280)
elif page=='Allocation desk':
    st.markdown(T.hero('Decision workbench','Allocation desk','Pick a historical date and a mandate. The optimizer reruns and returns proposed trades, risk attribution, stress losses, the reason for each position and a dated decision certificate.'),unsafe_allow_html=True)
    workbench(chart)
elif page=='Conviction lab':
    st.markdown(T.hero('New contribution','Conviction lab','Every forecast must clear an alpha hurdle, the trading charge plus the uncertainty charge. See which forecasts clear it, whether high conviction predicted better outcomes, and what happens when only those forecasts are traded.'),unsafe_allow_html=True)
    conviction_lab(chart)
elif page=='Luck':
    st.markdown(T.hero('New contribution','Is it skill, or just luck?','One backtest can look good by accident. Every portfolio is run 21 times, each starting on a different day, to see what survives. The profit engine then trusts a model only as far as it has earned.'),unsafe_allow_html=True)
    if LK.available():
        q=LK.data();full,late=q.ev['profit']['guarded']['full'],q.ev['profit']['guarded']['holdout']
        t26=[]
        if LK.has_2026():
            y26=LK.data_2026().S.mean_return;t26=[('Profit engine · 2026 test',f"{y26['guarded']:.2%}",f"behind equal split {y26['equal']:.2%}",T.SERIES[1])]
        st.markdown(T.tiles([('Profit engine · 2014–2025',f"{full['cagr']:.2%}",f"a year · equal split {full['equal_cagr']:.2%}",T.SERIES[0]),('Profit engine · 2022–2025',f"{late['cagr']:.2%}",f"behind equal split {late['equal_cagr']:.2%}",T.SERIES[1])]+t26+[('Luck in the main policy',f"{q.S.luck['k05']*100:+.1f} pts",f"{q.S.start1_cagr['k05']:.2%} shown, {q.S.mean_cagr['k05']:.2%} on average",T.SERIES[3]),('Turnover cut κ 0→1',f"{q.ev['turnover_cut_min']:.0%}–{q.ev['turnover_cut_max']:.0%}",'on all 21 start days',T.SERIES[2])],4+len(t26)).replace(f'repeat({4+len(t26)},1fr)','repeat(auto-fit,minmax(168px,1fr))'),unsafe_allow_html=True)
        LK.luck_views(LK.DARK)
        st.caption('This page always uses all 21 start days and the full 2014–2025 period (the 2026 test has its own tab), so the sidebar window and portfolio do not change it. The 11 stocks were chosen in hindsight, which flatters every portfolio here.')
    else:st.info('Run python scripts/luck_research.py to create the luck results.')
elif page=='Mathematics':
    st.markdown(T.hero('Formal specification','Mathematics','The complete model, stated so it can be checked line by line. Each equation carries the reason it is there and defines every symbol it uses.'),unsafe_allow_html=True)
    for tab,key in zip(st.tabs([f'  {LABELS[k]}  ' for k in MATH]),MATH):
        mm=MATH[key]
        with tab:
            st.markdown(f"<div style='font-size:1.22rem;font-weight:650;color:{T.INK};margin:10px 0 8px 0'>{mm['title']}</div><div class='mathlead'>{mm['intro']}</div>",unsafe_allow_html=True)
            for i,(latex,cap,vs) in enumerate(mm['blocks'],1):
                st.markdown(f"<div class='eq-header'><span class='eq-title'>EQUATION ({i})</span></div>",unsafe_allow_html=True);st.latex(latex)
                st.markdown(f"<div class='eqcap'>{cap}</div>",unsafe_allow_html=True)
                if vs:st.markdown("<div class='var-box'><div class='var-header'><span class='var-pill'>VARIABLE DEFINITIONS & NOTATION</span></div><div class='var-table'>"+''.join(f"<div class='var-row'><span class='var-sym'>{v}</span><span class='var-desc'>{t}</span></div>" for v,t in vs)+"</div></div>",unsafe_allow_html=True)
elif page=='Models':
    st.markdown(T.hero('Pipeline and forecasters','Models & architecture','From market observation to a reviewable trade, and how good the forecasts actually are out of sample.'),unsafe_allow_html=True)
    t1,t2=st.tabs(['  System architecture  ','  Forecast laboratory  '])
    with t1:architecture(chart)
    with t2:
        st.image(str(R/'figures'/'models_v2.png'),caption='Implemented model computation graph',width='stretch')
        fm=pd.read_csv(R/'forecast_metrics.csv');st.dataframe(fm,width='stretch',hide_index=True)
        st.markdown(T.callout('info','Directional accuracy is measured on daily return signs. A zero forecast is a hard noise baseline: no model beats it by more than a rounding error.'),unsafe_allow_html=True)
        c1,c2=st.columns(2)
        with c1:chart(px.line(diag,x='date',y='reliability'),300,'Trailing skill vs zero forecast')
        with c2:chart(px.line(diag.assign(coverage=diag.coverage.rolling(63).mean()),x='date',y='coverage'),300,'63-session interval coverage')
        st.dataframe(pd.read_csv(R/'lineage.csv'),width='stretch',hide_index=True)
else:
    st.markdown(T.hero('Matched experiments','Evidence & risk','Ablations, matched controls, paired inference, cost stress and every downloadable artifact.'),unsafe_allow_html=True)
    t1,t2,t3=st.tabs(['  Experiments  ','  Costs & correlation  ','  Downloads  '])
    with t1:
        z=pd.read_csv(R/'robust_summary.csv');z=z[z.period==period]
        fig=px.bar(z,x='strategy',y='cagr',color='strategy');fig.update_yaxes(tickformat='.0%');chart(fig,320,'Net CAGR by policy')
        st.dataframe(z.drop(columns='period').set_index('strategy').style.format('{:.4f}'),width='stretch')
        ev=json.loads((R/'robust_evidence.json').read_text());lo,hi=ev['paired_block_95_ci']
        st.markdown(T.tiles([('Robust − risk-only',f"{ev['annual_active_mean']:+.2%}",'annual mean',T.SERIES[1]),('95% block interval',f'[{lo:+.1%}, {hi:+.1%}]','spans zero',T.SERIES[1]),('Blocks · replicates','21 · 2,000','paired',T.SERIES[0])],3),unsafe_allow_html=True)
        sens=R/'sensitivity.csv'
        if sens.exists():
            s=pd.read_csv(sens);c1,c2=st.columns(2)
            with c1:k=s[s.sweep=='kappa'];chart(px.line(k,x='value',y='annual_turnover',markers=True,labels={'value':'κ','annual_turnover':'Annual traded NAV'}),300,'Turnover vs uncertainty penalty κ')
            with c2:t=s[s.sweep=='threshold'];fig=px.line(t,x='value',y='cagr',markers=True,labels={'value':'CR threshold','cagr':'Net CAGR'});fig.update_yaxes(tickformat='.1%');chart(fig,300,'CAGR vs conviction-gate threshold')
        for item in facts['limitations']:st.markdown('• '+item)
    with t2:
        tiles_for(m,selected);cost=st.slider('One-way proportional trading cost (bp)',0,100,10)
        shocked=chosen.gross-chosen.turnover*cost/10000;sm=metrics(shocked)
        st.metric('Static-path stressed CAGR',f'{sm["cagr"]:.2%}',f'{sm["cagr"]-m["cagr"]:.2%}')
        chart(px.line(pd.DataFrame({'Base net':(1+chosen.set_index('date').net).cumprod(),'Cost scenario':pd.Series((1+shocked).cumprod().values,index=chosen.date)})),340)
        st.caption('Holds the original holdings path fixed; it does not re-optimize or model market impact.')
        chart(px.imshow(pivot.corr(),zmin=-1,zmax=1,color_continuous_scale='RdBu_r'),480,'Return correlation between portfolios')
    with t3:
        for name,label in [('Krishna_Rai_BTP2_Report.pdf','BTP II report (PDF)'),('Krishna_Rai_BTP2_Presentation.pdf','Presentation (PDF)'),('Krishna_Rai_BTP2_Presentation.pptx','Presentation (PPTX)'),('Krishna_Rai_BTP2_Presentation_Simple.pptx','Simple presentation with luck and profit results (PPTX)')]:
            p=ROOT/'docs'/name
            if p.exists():st.download_button(label,p.read_bytes(),name)
        st.download_button('Full ledger (CSV)',(R/'ledger.csv').read_bytes(),'ledger.csv')
        if LK.available():st.download_button('Luck and profit summary (CSV)',(LK.R/'summary.csv').read_bytes(),'luck_summary.csv')
        if LK.has_2026():st.download_button('2026 test summary (CSV)',(LK.T26/'summary.csv').read_bytes(),'test_2026_summary.csv')
        st.download_button('Provenance manifest (JSON)',(R/'facts.json').read_bytes(),'facts.json')
st.caption('NEURAL ALPHA · reproducible research · historical adjusted-close proxy execution · snapshot ends '+facts['data_end'])
