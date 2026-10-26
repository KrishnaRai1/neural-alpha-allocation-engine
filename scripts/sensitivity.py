"""Sensitivity replays: uncertainty penalty kappa and conviction-gate threshold, same protocol as the base study."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,pandas as pd
from optimization.robust_allocator import allocate
from optimization.hurdle import gate_forecast
from analytics.performance_metrics import portfolio_metrics
R=Path(__file__).resolve().parents[1]/'results'
prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True);returns=prices.pct_change().dropna();assets=list(prices.columns)
f=np.load(R/'forecasts.npz');E=f['ensemble'];A=f['actual'];dates=pd.to_datetime(pd.read_csv(R/'diagnostics.csv').date)

def replay(kappa,threshold=None,fee=10):
    old=np.zeros(len(assets));net=[];turn=[]
    for j,date in enumerate(dates):
        cost=t=0.
        if j%21==0:
            i=returns.index.get_loc(date);hist=returns.iloc[max(0,i-253):i-1].to_numpy()
            cov=np.cov(hist.T);cov=(.7*cov+.3*np.diag(np.diag(cov)))*252
            e=A[max(0,j-252):max(0,j-1)]-E[max(0,j-252):max(0,j-1)]
            q=e.std(0)*np.sqrt(252) if len(e)>=60 else np.sqrt(np.diag(cov))
            mu=np.clip(E[j]*252,-.3,.3)
            if threshold is not None:mu,_=gate_forecast(mu,q,kappa,fee,threshold)
            w=allocate(mu,cov,q,old,assets,confidence=kappa,fee_bps=fee)['weights'];t=np.abs(w-old).sum();cost=t*fee/10000
        else:w=old.copy()
        r=w@A[j]-cost;net.append(r);turn.append(t);old=w*(1+A[j])/(1+r)
    m=portfolio_metrics(net);m['annual_turnover']=float(np.mean(turn)*252);return m

rows=[]
for k in [0,.25,.5,.75,1,1.5,2]:
    rows.append(dict(sweep='kappa',value=k,**replay(k)));print('kappa',k,flush=True)
for th in [0,.5,.75,1,1.25,1.5,2]:
    rows.append(dict(sweep='threshold',value=th,**replay(.5,th)));print('threshold',th,flush=True)
pd.DataFrame(rows).to_csv(R/'sensitivity.csv',index=False)
print(pd.DataFrame(rows).round(4).to_string(index=False))
