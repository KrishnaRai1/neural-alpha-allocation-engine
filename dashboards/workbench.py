"""Decision workbench and diagnostic visualizations shared by the terminal."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from optimization.robust_allocator import allocate, SECTORS
R=Path(__file__).resolve().parents[1]/'results'

@st.cache_data
def inputs():
    prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True)
    f=np.load(R/'forecasts.npz')
    return prices,dict(f),pd.to_datetime(pd.read_csv(R/'diagnostics.csv').date)

def workbench(chart):
    prices,f,dates=inputs();assets=list(prices.columns)
    st.subheader('Rebalance workbench')
    st.caption('Recomputes a constrained portfolio at a historical decision cutoff. Hypothetical proposals use adjusted-price notionals, not executable share orders.')
    a,b,c,d=st.columns(4)
    with a:day=st.select_slider('Decision return date',options=dates.dt.strftime('%Y-%m-%d').tolist(),value=str(dates.iloc[-1].date()))
    with b:capital=st.number_input('Portfolio NAV · USD',1000.,100000000.,100000.,10000.)
    with c:vol=st.slider('Volatility ceiling',6,25,12)/100
    with d:confidence=st.slider('Uncertainty penalty',0.,2.,.5,.1)
    a,b,c,d=st.columns(4)
    with a:fee=st.slider('One-way cost · bp',0,100,10)
    with b:cap=st.slider('Asset limit',10,40,20)/100
    with c:sectorcap=st.slider('Sector limit',20,70,40)/100
    with d:start=st.selectbox('Current portfolio',['Equal weight','Historical gate','Cash'])
    j=int(np.flatnonzero(dates==pd.Timestamp(day))[0]);ret=prices.pct_change().dropna();t=ret.index.get_loc(day)
    hist=ret.iloc[max(0,t-253):t-1];cov=hist.cov().to_numpy();cov=(.7*cov+.3*np.diag(np.diag(cov)))*252
    mu=np.clip(f['ensemble'][j]*252,-.3,.3)
    errors=f['actual'][max(0,j-252):max(0,j-1)]-f['ensemble'][max(0,j-252):max(0,j-1)]
    q=errors.std(axis=0)*np.sqrt(252) if len(errors)>=60 else np.sqrt(np.diag(cov))
    old=np.full(len(assets),1/len(assets)) if start=='Equal weight' else np.zeros(len(assets))
    if start=='Historical gate':
        old=pd.read_csv(R/'weights.csv').iloc[max(0,j-1)][assets].to_numpy(dtype=float) if j else np.zeros(len(assets))
        if j:old=old*(1+f['actual'][j-1])/(1+float(pd.read_csv(R/'ledger.csv').query("strategy == 'Uncertainty gate'").iloc[j-1].net))
    try:sol=allocate(mu,cov,q,old,assets,confidence=confidence,fee_bps=fee,volatility=vol,asset_cap=cap,sector_cap=sectorcap)
    except (ValueError,RuntimeError) as e:st.error(str(e));return
    w=sol['weights'];trade=w-old;cost=np.abs(trade).sum()*fee/10000
    cols=st.columns(4)
    for col,label,value in zip(cols,['Ex ante volatility','Traded NAV','Estimated fees','Cash after fees'],[f'{sol["volatility"]:.1%}',f'{sol["turnover"]:.1%}',f'${cost*capital:,.0f}',f'{1-w.sum()-cost:.1%}']):col.metric(label,value)
    left,right=st.columns([1.4,1])
    with left:
        fig=go.Figure();fig.add_bar(x=assets,y=old,name='Current',marker_color='#718096');fig.add_bar(x=assets,y=w,name='Proposed',marker_color='#4ed6b6')
        fig.update_layout(title='Position changes',barmode='group',yaxis_tickformat='.0%');chart(fig,340)
    with right:
        sectors=pd.DataFrame({'Sector':list(sol['sector_exposure']),'Weight':list(sol['sector_exposure'].values())})
        fig=px.bar(sectors,x='Weight',y='Sector',orientation='h',title='Sector exposure and mandate')
        fig.add_vline(x=sectorcap,line_dash='dot',line_color='#e9b765');fig.update_xaxes(tickformat='.0%',range=[0,max(.45,sectorcap+.05)]);chart(fig,340)
    left,right=st.columns(2)
    variance=w@cov@w;rc=w*(cov@w)/max(variance,1e-12)
    with left:
        fig=px.bar(x=assets,y=rc,title='Contribution to portfolio variance',labels={'x':'','y':'Risk share'});fig.update_yaxes(tickformat='.0%');chart(fig,330)
    with right:
        shocks={'Equities −10%':np.full(len(w),-.1),'Technology −20%':np.array([-.2 if SECTORS[a]=='Technology' else -.05 for a in assets]),'Energy −25%':np.array([-.25 if SECTORS[a]=='Energy' else -.03 for a in assets]),'Historical worst day':hist.loc[(hist@w).idxmin()].to_numpy()}
        stress=pd.DataFrame({'Scenario':list(shocks),'Current':[old@s for s in shocks.values()],'Proposed':[w@s for s in shocks.values()]})
        fig=px.bar(stress,x='Scenario',y=['Current','Proposed'],barmode='group',title='Instantaneous stress loss · cash unchanged');fig.update_yaxes(tickformat='.0%');chart(fig,330)
    with st.expander('Trade blotter and decision certificate',expanded=True):
        table=pd.DataFrame({'Asset':assets,'Sector':[SECTORS[a] for a in assets],'Current':old,'Proposed':w,'Trade USD':trade*capital,'Fee USD':abs(trade)*capital*fee/10000,'Action':np.where(trade>1e-5,'BUY',np.where(trade< -1e-5,'SELL','HOLD'))})
        st.dataframe(table.style.format({'Current':'{:.2%}','Proposed':'{:.2%}','Trade USD':'${:,.0f}','Fee USD':'${:,.2f}'}),hide_index=True,width='stretch')
        st.download_button('Download proposed trades',table.to_csv(index=False),'proposed_trades.csv')
        passport={'return_date':day,'information_cutoff':str(hist.index[-1].date()),'proxy_fill':str(ret.index[t-1].date()),'nav_usd':capital,'mandate':{'volatility':vol,'asset_cap':cap,'sector_cap':sectorcap,'uncertainty':confidence,'fee_bps':fee},'solver':{'minimum_slack':sol['constraint_slack'],'iterations':sol['iterations'],'objective_improvement_over_feasible_anchor':sol['improvement']},'positions':table.to_dict('records'),'status':'HYPOTHETICAL HISTORICAL PROPOSAL'}
        st.download_button('Download decision certificate',json.dumps(passport,indent=2),'rebalance_certificate.json')
        st.caption(f"Information cutoff {passport['information_cutoff']} · proxy fill {passport['proxy_fill']} · solver iterations {sol['iterations']} · minimum constraint slack {sol['constraint_slack']:.2e}. Objective improvement is modeled utility, not a profit forecast.")
    st.subheader('Why the optimizer chooses these positions')
    labels=['Risk penalty','Tracking penalty','Forecast reward','Uncertainty penalty','Annualized trade penalty']
    fig=go.Figure(go.Waterfall(x=labels,y=sol['objective_terms'],measure=['relative']*5,connector={'line':{'color':'#758395'}}));fig.update_layout(title='Objective decomposition · smaller total is preferred');chart(fig,320)
    st.latex(r'\min_{w\geq0}\ \frac{\gamma}{2}w^\top\Sigma w+\frac{\tau}{2}\|w-b\|_2^2-\mu^\top(w-b)+\kappa q^\top|w-b|+12c\|w-w^-\|_1')
    st.caption('Reference b: 90% inverse-volatility portfolio. Forecasts are clipped to ±30% annualized. The box uncertainty radius is a heuristic residual scale. Cash earns zero; risk estimates can be wrong.')

def architecture(chart):
    st.subheader('From market observation to a reviewable trade')
    nodes=[('Archive','Adjusted closes\n11 equities · common calendar'),('Causal features','20-session sequence\nlast observation t−2'),('Forecast models','Ridge · LSTM · Transformer\nannual training-only scaling'),('Uncertainty','Matured residuals\nbox radius and reliability'),('Decision optimizer','Risk + active return + costs\nasset / sector / volatility limits'),('Execution ledger','Proxy fill t−1\nfees, cash and holdings drift'),('Evidence','Matched controls · ablations\npaired block bootstrap'),('Analyst terminal','Trade proposals · stress tests\nexportable decision certificate')]
    fig=go.Figure()
    locations=[(0,2),(1,2),(2,2),(3,2),(3,0),(2,0),(1,0),(0,0)]
    for i,((title,body),(x,y)) in enumerate(zip(nodes,locations)):
        fig.add_shape(type='rect',x0=x-.43,x1=x+.43,y0=y-.55,y1=y+.55,line_color='#3b5872',fillcolor='#172b3d')
        fig.add_annotation(x=x,y=y+.20,text=f'<b>{i+1:02d} · {title}</b>',showarrow=False,font=dict(size=14,color='#4ed6b6'))
        fig.add_annotation(x=x,y=y-.15,text=body.replace('\n','<br>'),showarrow=False,font=dict(size=11,color='#c3d0e3'))
        if i:
            px_,py_=locations[i-1];fig.add_annotation(x=x-(.45 if x>px_ else -.45 if x<px_ else 0),y=y+(.58 if y<py_ else 0),ax=px_+(.45 if x>px_ else -.45 if x<px_ else 0),ay=py_-(.58 if y<py_ else 0),xref='x',yref='y',axref='x',ayref='y',showarrow=True,arrowhead=2,arrowcolor='#e9b765',text='')
    fig.update_xaxes(visible=False,range=[-.55,3.55]);fig.update_yaxes(visible=False,range=[-.8,2.8]);chart(fig,430)
    stage=st.selectbox('Inspect a stage',[n[0] for n in nodes])
    details={'Archive':('datasets/market/*.csv','Input hashes and row counts identify the archive. The fixed surviving-stock universe creates selection bias.'),'Causal features':('research/engine.py · make_sequences','For return t, the window ends at t−2. The annual training boundary excludes the t−1 label.'),'Forecast models':('research/engine.py · SequenceNet','LSTM state dimension 24; Transformer four attention heads, one encoder layer; Ridge regularization 100. Twelve epochs and seed 42.'),'Uncertainty':('optimization/robust_allocator.py','The support function of a box uncertainty set adds kappa times q-weighted absolute active positions. This is robust optimization with a heuristic radius, not a coverage theorem.'),'Decision optimizer':('optimization/robust_allocator.py · allocate','Convex quadratic objective with epigraph variables for absolute values. SLSQP solves long-only constraints, 98% invested ceiling, asset and sector caps, and quadratic volatility ceiling.'),'Execution ledger':('scripts/run_robust_research.py','Review every 21 sessions; actual L1 turnover incurs fees. Positions drift with realized returns. Two percent budget reserve funds fees.'),'Evidence':('results/robust_evidence.json','Compare with the same optimizer and zero alpha. Remove uncertainty, double its penalty, and increase fees to 50 bp. All tests are retrospective.'),'Analyst terminal':('dashboards/workbench.py','User changes mandate, costs and current holdings. The optimizer reruns and emits a dated certificate with constraints, proposed trades and solver status.')}
    path,body=details[stage];st.code(path);st.write(body)
