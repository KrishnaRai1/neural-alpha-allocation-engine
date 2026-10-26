"""Conviction lab: alpha hurdles, the conviction audit and a live uncertainty-restraint frontier."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from optimization.robust_allocator import allocate
from optimization.hurdle import hurdle, conviction
from dashboards.workbench import inputs
from dashboards import theme as T
R=Path(__file__).resolve().parents[1]/'results'


def _state(day):
    prices,f,dates=inputs();assets=list(prices.columns);ret=prices.pct_change().dropna()
    j=int(np.flatnonzero(dates==pd.Timestamp(day))[0]);t=ret.index.get_loc(pd.Timestamp(day))
    hist=ret.iloc[max(0,t-253):t-1];cov=hist.cov().to_numpy();cov=(.7*cov+.3*np.diag(np.diag(cov)))*252
    mu=np.clip(f['ensemble'][j]*252,-.3,.3)
    e=f['actual'][max(0,j-252):max(0,j-1)]-f['ensemble'][max(0,j-252):max(0,j-1)]
    q=e.std(axis=0)*np.sqrt(252) if len(e)>=60 else np.sqrt(np.diag(cov))
    return assets,mu,cov,q


def conviction_lab(chart):
    prices,f,dates=inputs()
    ev=json.loads((R/'conviction_evidence.json').read_text());aud=pd.read_csv(R/'conviction_audit.csv')
    options=dates.dt.strftime('%Y-%m-%d').tolist()
    st.markdown(T.callout('info','<b>New in this project.</b> Every forecast must clear an <b>alpha hurdle</b> before it can justify a trade: the trading cost plus the uncertainty charge. The <b>conviction ratio</b> measures how far a forecast clears it. We audited whether high conviction actually predicts better outcomes, then built a policy that trades only on forecasts that clear the hurdle.'),unsafe_allow_html=True)
    t1,t2,t3,t4=st.tabs(['① Alpha hurdle map','② Conviction audit','③ Conviction-gated policy','④ Restraint frontier'])
    with t1:
        a,b,c=st.columns(3)
        day=a.select_slider('Decision date',options=options,value=options[-1],key='cl_day')
        kappa=b.slider('Uncertainty penalty κ',0.,2.,.5,.1,key='cl_k');fee=c.slider('One-way cost · bp',0,100,10,key='cl_f')
        assets,mu,cov,q=_state(day);h=hurdle(q,kappa,fee);act=mu-mu.mean();cr=conviction(mu,q,kappa,fee)
        fig=go.Figure();fig.add_bar(x=assets,y=np.abs(act),name='|Active forecast|',marker_color=['#59c9bc' if v>=1 else '#4a5a70' for v in cr])
        fig.add_scatter(x=assets,y=h,mode='markers',name='Alpha hurdle  12c + κq',marker=dict(symbol='line-ew',size=34,line=dict(width=3,color='#e9b765')))
        fig.update_yaxes(tickformat='.0%',title='Annualized');chart(fig,360)
        tbl=pd.DataFrame({'Asset':assets,'Active forecast':act,'Hurdle':h,'Conviction':cr,'Verdict':np.where(cr>=1,'Clears hurdle','Below hurdle')})
        st.dataframe(tbl.style.format({'Active forecast':'{:+.1%}','Hurdle':'{:.1%}','Conviction':'{:.2f}×'}),hide_index=True,width='stretch')
        st.caption(f'{int((cr>=1).sum())} of {len(assets)} assets clear the hurdle. Green bars exceed it. Raising κ or costs moves the hurdle up and shrinks the set of tradable ideas.')
        st.latex(r'h_i = 12c + \kappa q_i \qquad CR_i=\frac{|\hat\mu_i-\bar{\hat\mu}|}{h_i}')
    with t2:
        c=st.columns(4)
        lo,hi=ev['hi_minus_lo_ci95_63session_blocks']
        c[0].metric('Forecasts above hurdle',f'{ev["share_above_hurdle"]:.0%}');c[1].metric('Corr. conviction vs outcome',f'{ev["corr_conviction_vs_signed_return"]:+.3f}')
        c[2].metric('High − low conviction, 21d',f'{ev["hi_minus_lo_mean_21d"]:+.2%}');c[3].metric('95% block interval',f'[{lo:+.2%}, {hi:+.2%}]')
        fig=px.bar(aud,x='bucket',y='mean_signed_21d',color='mean_signed_21d',color_continuous_scale='RdYlGn',color_continuous_midpoint=0,labels={'bucket':'Conviction ratio bucket','mean_signed_21d':'Mean tilt-signed 21-session active return'});fig.update_yaxes(tickformat='.2%');chart(fig,340)
        st.dataframe(aud.rename(columns={'bucket':'Conviction','n':'Forecasts','hit_rate':'Hit rate','mean_signed_21d':'Mean signed 21d'}).style.format({'Hit rate':'{:.1%}','Mean signed 21d':'{:+.3%}'}),hide_index=True,width='stretch')
        st.warning('Finding: larger forecasts were not more reliable. The most confident bucket has the lowest hit rate, and the high-minus-low interval excludes zero on the negative side. In this archive, forecast magnitude is overconfident, which supports restraint rather than amplification. Retrospective; one neural seed.')
    with t3:
        S=pd.read_csv(R/'robust_summary.csv');S=S[S.period=='Full OOS'].set_index('strategy')
        names=['Conviction-gated','Robust allocation','No uncertainty','Risk-only control']
        for col,n in zip(st.columns(4),names):col.metric(n,f'{S.loc[n,"cagr"]:.2%}',f'Sharpe {S.loc[n,"sharpe"]:.2f} · turnover {S.loc[n,"annual_turnover"]:.1f}×',delta_color='off')
        L=pd.read_csv(R/'robust_ledger.csv',parse_dates=['date']).pivot(index='date',columns='strategy',values='net')[names]
        chart(px.line((1+L).cumprod(),labels={'value':'Growth of $1','variable':'Policy'}),420)
        st.info('Gating zeroes the active tilt of any asset whose conviction ratio is below 1 and re-solves the same constrained problem. Net CAGR rises versus the base robust policy while traded NAV falls. This is a single retrospective run, so it is evidence for the idea, not proof of alpha.')
    with t4:
        day=st.select_slider('Decision date',options=options,value=options[-1],key='fr_day')
        assets,mu,cov,q=_state(day);prior=np.zeros(len(assets));rows=[]
        for k in np.linspace(0,2,9):
            try:
                r=allocate(mu,cov,q,prior,assets,confidence=k,fee_bps=10)
                rows.append(dict(kappa=k,active=float(np.abs(r['weights']-r['prior']).sum()),expected_active=r['expected_active_return']))
            except RuntimeError:pass
        z=pd.DataFrame(rows)
        fig=go.Figure();fig.add_scatter(x=z.kappa,y=z.active,name='Active position vs reference',mode='lines+markers');fig.add_scatter(x=z.kappa,y=z.expected_active,name='Expected active return',mode='lines+markers',yaxis='y2')
        fig.update_layout(yaxis=dict(title='L1 active position',tickformat='.0%'),yaxis2=dict(title='Expected active return',overlaying='y',side='right',tickformat='.1%'),xaxis_title='Uncertainty penalty κ');chart(fig,380)
        st.caption('Re-solved live from cash for the chosen date. Higher κ reduces how far the portfolio departs from its reference, giving up forecast reward in return.')
