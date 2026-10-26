"""Frozen-design replay of robust allocation and matched controls."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from optimization.robust_allocator import allocate
from analytics.performance_metrics import portfolio_metrics
R=Path(__file__).resolve().parents[1]/'results'
prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True)
returns=prices.pct_change().dropna(); assets=list(prices.columns)
f=np.load(R/'forecasts.npz'); dates=pd.to_datetime(pd.read_csv(R/'diagnostics.csv').date)
forecasts=f['ensemble']; actual=f['actual']
variants={'Robust allocation':(.5,True,10),'No uncertainty':(0,True,10),
          'Risk-only control':(.5,False,10),'High uncertainty':(1,True,10),
          'Robust 50bp':(.5,True,50)}
rows=[]; decisions=[]; holdings=[]
for name,(k,use_alpha,fee) in variants.items():
    old=np.zeros(len(assets))
    for j,date in enumerate(dates):
        cost=0.;turnover=0.
        if j%21==0:
            t=returns.index.get_loc(date); hist=returns.iloc[max(0,t-253):t-1].to_numpy()
            covariance=np.cov(hist.T); covariance=(.7*covariance+.3*np.diag(np.diag(covariance)))*252
            # Annualized single-session forecasts. Bounds fixed before this replay.
            mu=np.clip(forecasts[j]*252,-.30,.30) if use_alpha else np.zeros(len(assets))
            errors=actual[max(0,j-252):max(0,j-1)]-forecasts[max(0,j-252):max(0,j-1)]
            q=errors.std(axis=0)*np.sqrt(252) if len(errors)>=60 else np.sqrt(np.diag(covariance))
            result=allocate(mu,covariance,q,old,assets,confidence=k,fee_bps=fee)
            w=result['weights'];turnover=np.abs(w-old).sum();cost=turnover*fee/10000
            if w.sum()+cost>1+1e-9:raise AssertionError('Fee funding failed')
            decisions.append(dict(date=date,strategy=name,volatility=result['volatility'],
                improvement=result['improvement'],turnover=turnover,cash=1-w.sum()-cost,
                uncertainty_penalty=result['uncertainty_penalty'],iterations=result['iterations']))
        else:w=old.copy()
        gross=w@actual[j];net=gross-cost
        rows.append(dict(date=date,strategy=name,gross=gross,net=net,cost=cost,turnover=turnover,cash=1-w.sum()-cost))
        holdings.append(dict(date=date,strategy=name,**dict(zip(assets,w))))
        old=w*(1+actual[j])/(1+net)
    print(name,flush=True)
ledger=pd.DataFrame(rows);ledger.to_csv(R/'robust_ledger.csv',index=False)
pd.DataFrame(decisions).to_csv(R/'robust_decisions.csv',index=False)
pd.DataFrame(holdings).to_csv(R/'robust_weights.csv',index=False)
stats=[]
for period,mask in [('Full OOS',ledger.date.notna()),('Development',ledger.date<'2022'),('Retrospective holdout',ledger.date>='2022')]:
    for name,g in ledger[mask].groupby('strategy'):
        stats.append(dict(period=period,strategy=name,**portfolio_metrics(g.net),annual_turnover=g.turnover.mean()*252))
pd.DataFrame(stats).to_csv(R/'robust_summary.csv',index=False)
pivot=ledger.pivot(index='date',columns='strategy',values='net');delta=(pivot['Robust allocation']-pivot['Risk-only control']).to_numpy()
rng=np.random.default_rng(42);samples=[]
for _ in range(2000):
    starts=rng.integers(0,len(delta)-21+1,size=int(np.ceil(len(delta)/21)))
    idx=(starts[:,None]+np.arange(21)).ravel()[:len(delta)];samples.append(delta[idx].mean()*252)
json.dump({'design':'Retrospective extension, fixed settings, no hyperparameter search',
 'uncertainty':'252 times standard error of daily residual mean, approximately residual std * sqrt(252); heuristic box radius',
 'annual_active_mean':float(delta.mean()*252),'paired_block_95_ci':np.quantile(samples,[.025,.975]).tolist(),
 'block_sessions':21,'replicates':2000,'asset_cap':.2,'sector_cap':.4,'target_volatility':.12,
 'confidence':.5,'risk_aversion':3,'tracking':.5,'forecast_clip_annual':.3},open(R/'robust_evidence.json','w'),indent=2)
print(pd.DataFrame(stats).to_string(index=False))
