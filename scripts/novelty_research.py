"""Conviction-friction audit: is forecast conviction informative, and does gating on it help?"""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,pandas as pd
from optimization.robust_allocator import allocate
from optimization.hurdle import conviction,gate_forecast
from analytics.performance_metrics import portfolio_metrics
R=Path(__file__).resolve().parents[1]/'results'
prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True);returns=prices.pct_change().dropna();assets=list(prices.columns)
f=np.load(R/'forecasts.npz');E=f['ensemble'];A=f['actual'];n=len(E);dates=pd.to_datetime(pd.read_csv(R/'diagnostics.csv').date)
H=21;K=.5;FEE=10
def trailing_q(j,cov):
    e=A[max(0,j-252):max(0,j-1)]-E[max(0,j-252):max(0,j-1)]
    return e.std(0)*np.sqrt(252) if len(e)>=60 else np.sqrt(np.diag(cov))
# 1. Conviction audit at every review date (forward 21-session active return in the direction of the tilt)
cs=np.cumsum(np.vstack([np.zeros(11),A]),0);rows=[]
for j in range(60,n-H):
    err=A[max(0,j-252):j-1]-E[max(0,j-252):j-1];q=err.std(0)*np.sqrt(252)
    mu=np.clip(E[j]*252,-.3,.3);act=mu-mu.mean();cr=conviction(mu,q,K,FEE)
    fw=cs[j+1+H]-cs[j+1];fa=fw-fw.mean()
    for i in range(11):rows.append((j,assets[i],cr[i],np.sign(act[i])*fa[i],float(np.sign(act[i])==np.sign(fa[i]))))
d=pd.DataFrame(rows,columns=['j','asset','cr','signed','hit'])
d['bucket']=pd.cut(d.cr,[0,.5,1,1.5,100],labels=['<0.5','0.5-1','1-1.5','>1.5'])
aud=d.groupby('bucket',observed=True).agg(n=('hit','size'),hit_rate=('hit','mean'),mean_signed_21d=('signed','mean')).reset_index()
rng=np.random.default_rng(42);byj=d.groupby('j');days=np.array(sorted(d.j.unique()))
lo=d[d.cr<1].groupby('j').signed.mean().reindex(days).fillna(0).to_numpy();hi=d[d.cr>=1].groupby('j').signed.mean().reindex(days).fillna(0).to_numpy()
diff=hi-lo;B=63;boots=[]
for _ in range(2000):
    s=rng.integers(0,len(diff)-B+1,size=int(np.ceil(len(diff)/B)));boots.append(diff[(s[:,None]+np.arange(B)).ravel()[:len(diff)]].mean())
ci=np.quantile(boots,[.025,.975]).tolist()
aud.to_csv(R/'conviction_audit.csv',index=False)
share=float((d.cr>=1).mean());corr=float(np.corrcoef(d.cr,d.signed)[0,1])
json.dump({'share_above_hurdle':share,'corr_conviction_vs_signed_return':corr,'hi_minus_lo_mean_21d':float(diff.mean()),'hi_minus_lo_ci95_63session_blocks':ci,'horizon_sessions':H,'kappa':K,'fee_bps':FEE},open(R/'conviction_evidence.json','w'),indent=2)
print(aud,share,corr,diff.mean(),ci)
# 2. Conviction-gated policy replay
old=np.zeros(11);rows=[];dec=[];wts=[];kept=[]
for j,date in enumerate(dates):
    cost=turn=0.
    if j%21==0:
        t=returns.index.get_loc(date);hist=returns.iloc[max(0,t-253):t-1].to_numpy()
        cov=np.cov(hist.T);cov=(.7*cov+.3*np.diag(np.diag(cov)))*252;q=trailing_q(j,cov)
        mu,keep=gate_forecast(np.clip(E[j]*252,-.3,.3),q,K,FEE);kept.append(keep.mean())
        r=allocate(mu,cov,q,old,assets,confidence=K,fee_bps=FEE);w=r['weights'];turn=np.abs(w-old).sum();cost=turn*FEE/10000
        if w.sum()+cost>1+1e-9:raise AssertionError('Fee funding failed')
        dec.append(dict(date=date,strategy='Conviction-gated',volatility=r['volatility'],improvement=r['improvement'],turnover=turn,cash=1-w.sum()-cost,uncertainty_penalty=r['uncertainty_penalty'],iterations=r['iterations']))
    else:w=old.copy()
    net=w@A[j]-cost;rows.append(dict(date=date,strategy='Conviction-gated',gross=w@A[j],net=net,cost=cost,turnover=turn,cash=1-w.sum()-cost))
    wts.append(dict(date=date,strategy='Conviction-gated',**dict(zip(assets,w))));old=w*(1+A[j])/(1+net)
L=pd.DataFrame(rows);L=L[L.strategy=='Conviction-gated']
base=pd.read_csv(R/'robust_ledger.csv',parse_dates=['date']);base=base[base.strategy!='Conviction-gated']
pd.concat([base,L]).to_csv(R/'robust_ledger.csv',index=False)
bd=pd.read_csv(R/'robust_decisions.csv',parse_dates=['date']);bd=bd[bd.strategy!='Conviction-gated'];pd.concat([bd,pd.DataFrame(dec)]).to_csv(R/'robust_decisions.csv',index=False)
bw=pd.read_csv(R/'robust_weights.csv',parse_dates=['date']);bw=bw[bw.strategy!='Conviction-gated'];pd.concat([bw,pd.DataFrame(wts)]).to_csv(R/'robust_weights.csv',index=False)
S=pd.read_csv(R/'robust_summary.csv');S=S[S.strategy!='Conviction-gated'];st=[]
for period,mask in [('Full OOS',L.date.notna()),('Development',L.date<'2022'),('Retrospective holdout',L.date>='2022')]:
    g=L[mask];st.append(dict(period=period,strategy='Conviction-gated',**portfolio_metrics(g.net),annual_turnover=g.turnover.mean()*252))
pd.concat([S,pd.DataFrame(st)]).to_csv(R/'robust_summary.csv',index=False)
print(pd.DataFrame(st).to_string(index=False),'mean share of assets passing hurdle',np.mean(kept))
ev=json.loads((R/'conviction_evidence.json').read_text());ev['gated_mean_share_active']=float(np.mean(kept));json.dump(ev,open(R/'conviction_evidence.json','w'),indent=2)
