"""Causal neural allocation research. All decisions use information before the return earned."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from torch import nn
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ['AAPL','MSFT','AMZN','GOOGL','JPM','JNJ','PG','XOM','CVX','WMT','IBM']

class SequenceNet(nn.Module):
    def __init__(self, assets, kind):
        super().__init__(); self.kind=kind
        self.embed=nn.Linear(assets,24)
        if kind=='LSTM': self.body=nn.LSTM(assets,24,batch_first=True)
        else:
            self.body=nn.TransformerEncoder(nn.TransformerEncoderLayer(24,4,48,dropout=0.0,batch_first=True),1)
            self.position=nn.Parameter(torch.randn(1,20,24)*0.01)
        self.head=nn.Linear(24,assets)
    def forward(self,x):
        z=self.body(x)[0] if self.kind=='LSTM' else self.body(self.embed(x)+self.position)
        return self.head(z[:,-1])

def metrics(r):
    r=np.asarray(r); nav=np.r_[1.,np.cumprod(1+r)]; vol=r.std(ddof=1)*np.sqrt(252)
    return dict(cagr=float(nav[-1]**(252/len(r))-1),volatility=float(vol),sharpe=float(r.mean()*252/vol) if vol else 0.,max_drawdown=float((nav/np.maximum.accumulate(nav)-1).min()),total_return=float(nav[-1]-1))

def capped_weights(score, cap=.20):
    score=np.asarray(score,dtype=float)
    if score.ndim!=1 or not len(score) or not np.isfinite(score).all():
        raise ValueError('Expected a finite nonempty score vector')
    if cap<=0 or cap>1 or len(score)*cap<1-1e-12:
        raise ValueError('Infeasible allocation cap')
    score=np.maximum(score,1e-12); w=np.zeros(len(score)); active=np.ones(len(score),bool)
    while active.any():
        z=score[active]/score[active].sum()*(1-w.sum())
        hit=z>cap+1e-12
        if not hit.any(): w[active]=z; break
        ix=np.flatnonzero(active)[hit]; w[ix]=cap; active[ix]=False
    return w

def load_data(source):
    frames={}; manifest=[]
    for ticker in ASSETS:
        p=Path(source)/f'{ticker}.csv'
        if not p.exists(): continue
        d=pd.read_csv(p,index_col='Date',parse_dates=True)
        frames[ticker]=d['Adj Close']
        manifest.append(dict(asset=ticker,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),rows=len(d),source=str(p)))
    prices=pd.DataFrame(frames).sort_index().loc[:'2025-12-31'].dropna()
    if prices.shape[1]<8: raise ValueError('At least eight dated assets required')
    if prices.index.duplicated().any() or (prices<=0).any().any(): raise ValueError('Invalid prices')
    return prices,manifest

def make_sequences(a):
    return np.array([a[t-21:t-1] for t in range(21,len(a))]),a[21:]

def run(source, epochs=12):
    torch.set_num_threads(2); torch.manual_seed(42); np.random.seed(42)
    out=ROOT/'results'; out.mkdir(exist_ok=True)
    prices,manifest=load_data(source); prices.to_csv(out/'prices.csv')
    returns=prices.pct_change().dropna(); a=returns.to_numpy(dtype=np.float32); dates=returns.index; n=a.shape[1]
    # x at index t contains returns through t-2; target is return t.
    x,y=make_sequences(a); ds=dates[21:]
    forecasts={k:np.full_like(y,np.nan) for k in ['Ridge','LSTM','Transformer']}; lineage=[]
    for year in range(2014,2026):
        test=np.flatnonzero(ds.year==year)
        if not len(test): continue
        # Embargo the prior session label: first annual signal is formed at t-2.
        train=np.flatnonzero((ds.year<year)&(np.arange(len(ds))<test[0]-1))[-1260:]
        train=train[-1260:]; scaler=StandardScaler().fit(x[train].reshape(-1,n))
        xt=scaler.transform(x[train].reshape(-1,n)).reshape(-1,20,n).astype('float32')
        xv=scaler.transform(x[test].reshape(-1,n)).reshape(-1,20,n).astype('float32')
        target=y[train]*100
        ridge=Ridge(alpha=100).fit(xt.reshape(len(xt),-1),target)
        forecasts['Ridge'][test]=ridge.predict(xv.reshape(len(xv),-1))/100
        for kind in ['LSTM','Transformer']:
            torch.manual_seed(42); model=SequenceNet(n,kind); optim=torch.optim.Adam(model.parameters(),lr=.001,weight_decay=.01)
            tx=torch.from_numpy(xt); ty=torch.from_numpy(target)
            model.train()
            for _ in range(epochs):
                for b in range(0,len(tx),128):
                    optim.zero_grad(); loss=((model(tx[b:b+128])-ty[b:b+128])**2).mean(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(),1); optim.step()
            model.eval()
            with torch.no_grad(): forecasts[kind][test]=model(torch.from_numpy(xv)).numpy()/100
            torch.save(model.state_dict(),out/f'{kind.lower()}_{year}.pt')
        lineage.append(dict(test_year=year,train_start=str(ds[train[0]].date()),train_end=str(ds[train[-1]].date()),test_start=str(ds[test[0]].date()),test_end=str(ds[test[-1]].date()),train_rows=len(train)))
        print('Trained',year,flush=True)
    valid=np.isfinite(forecasts['Ridge']).all(axis=1); ids=np.flatnonzero(valid)
    ensemble=np.mean([forecasts[k] for k in forecasts],axis=0)
    strategies=['Equal weight','Inverse volatility','Momentum','Ridge','LSTM','Transformer','Neural ensemble','Uncertainty gate','Gate no costs','Gate no vol target','Vol target inverse','Gate matched inverse']
    prev={k:np.zeros(n) for k in strategies}; rows=[]; weights=[]; diagnostics=[]
    for j in ids:
        t=j+21; hist=a[max(0,t-253):t-1]; vol=np.maximum(hist.std(axis=0),.003); cov=np.cov(hist.T); cov=.7*cov+.3*np.diag(np.diag(cov))
        past=ids[(ids<j-1)&(ids>=j-252)]
        errors=np.abs(y[past]-ensemble[past]); q=np.quantile(errors,.8,axis=0) if len(past)>=60 else np.full(n,.03)
        # Reliability compares realized squared errors against a zero-return forecast.
        mse=np.mean((y[past]-ensemble[past])**2) if len(past)>=60 else np.inf
        zero=np.mean(y[past]**2) if len(past)>=60 else 1
        reliability=float(np.clip(1-mse/zero,0,1))
        confidence=1/(1+np.mean(q/vol)); gate=.25+.75*confidence
        for name in strategies:
            old=prev[name]
            if (j-ids[0])%21==0:
                if name=='Equal weight': target=np.ones(n)/n
                elif name in ['Inverse volatility','Vol target inverse','Gate matched inverse']: target=capped_weights(1/vol)
                elif name=='Momentum': target=capped_weights(np.exp(np.clip(hist[-126:].sum(axis=0)/vol/10,-3,3))/vol)
                else:
                    mu=forecasts[name][j] if name in forecasts else ensemble[j]
                    strength=reliability if name.startswith('Gate') or name=='Uncertainty gate' else 1.
                    target=capped_weights(np.exp(np.clip(strength*mu/vol,-2,2))/vol)
                if name in ['Uncertainty gate','Gate no costs','Gate no vol target','Vol target inverse','Gate matched inverse']:
                    exposure=1. if name=='Vol target inverse' else gate
                    if name!='Gate no vol target': exposure*=min(1.,.12/np.sqrt(target@cov@target*252))
                    target*=exposure
                # deadband and partial adjustment reduce unnecessary transactions
                if name in ['Uncertainty gate','Gate no costs','Gate no vol target','Vol target inverse','Gate matched inverse'] and old.sum()>0:
                    target=.5*old+.5*target
                    if np.abs(target-old).sum()<.03: target=old.copy()
            else: target=old.copy()
            fee=0 if name=='Gate no costs' else .001
            desired=target.copy(); cost=0.
            for _ in range(8):
                target=desired*min(1.,(1-cost)/max(desired.sum(),1e-12))
                turnover=float(np.abs(target-old).sum()); cost=turnover*fee
            gross=float(target@y[j]); net=gross-cost
            # Self-financing pretrade weights drift with realized asset returns and paid costs.
            prev[name]=target*(1+y[j])/(1+net)
            rows.append(dict(date=str(ds[j].date()),strategy=name,gross=gross,net=net,turnover=turnover,cost=cost,cash=1-target.sum()-cost))
            if name=='Uncertainty gate': weights.append(dict(date=str(ds[j].date()),**dict(zip(prices.columns,target)),cash=1-target.sum()-cost))
        diagnostics.append(dict(date=str(ds[j].date()),reliability=reliability,interval_width=float(q.mean()),coverage=float((np.abs(y[j]-ensemble[j])<=q).mean()),gate=gate))
    ledger=pd.DataFrame(rows); ledger.to_csv(out/'ledger.csv',index=False); pd.DataFrame(weights).to_csv(out/'weights.csv',index=False); pd.DataFrame(diagnostics).to_csv(out/'diagnostics.csv',index=False)
    summaries=[]
    for period,mask in [('Full OOS',ledger.date>='2014'),('Development',ledger.date<'2022'),('Retrospective holdout',ledger.date>='2022')]:
        for name,g in ledger[mask].groupby('strategy'):
            summaries.append(dict(period=period,strategy=name,**metrics(g.net),annual_turnover=g.turnover.mean()*252,cost_drag=g.cost.mean()*252))
    pd.DataFrame(summaries).to_csv(out/'summary.csv',index=False); pd.DataFrame(lineage).to_csv(out/'lineage.csv',index=False)
    predrows=[]
    for name,pred in forecasts.items():
        predrows.append(dict(model=name,rmse=float(np.sqrt(np.mean((pred[valid]-y[valid])**2))),directional_accuracy=float(((pred[valid]>0)==(y[valid]>0)).mean())))
    predrows.append(dict(model='Zero forecast',rmse=float(np.sqrt(np.mean(y[valid]**2))),directional_accuracy=None))
    pd.DataFrame(predrows).to_csv(out/'forecast_metrics.csv',index=False)
    np.savez_compressed(out/'forecasts.npz', actual=y[valid], ensemble=ensemble[valid], **{k:v[valid] for k,v in forecasts.items()})
    # Paired moving block bootstrap: uncertainty, not independent daily samples.
    pivot=ledger.pivot(index='date',columns='strategy',values='net'); diff=(pivot['Uncertainty gate']-pivot['Inverse volatility']).to_numpy(); rng=np.random.default_rng(42)
    boot=[]
    for _ in range(1000):
        starts=rng.integers(0,len(diff)-20,size=int(np.ceil(len(diff)/21))); sample=np.concatenate([diff[s:s+21] for s in starts])[:len(diff)]; boot.append(sample.mean()*252)
    facts=dict(seed=42,epochs=epochs,assets=list(prices.columns),data_start=str(prices.index[0].date()),data_end=str(prices.index[-1].date()),oos_start=str(ds[ids[0]].date()),oos_end=str(ds[ids[-1]].date()),oos_days=len(ids),cost_bps=10,rebalance_days=21,cap=.20,target_vol=.12,bootstrap_annual_mean_difference_ci=np.quantile(boot,[.025,.975]).tolist(),manifest=manifest,limitations=['Retrospective split, not a sealed or prospective holdout','Fixed surviving US large-cap universe introduces selection and survivorship bias','Adjusted-close proxy fills with one full session information lag; no executable open-price simulation','Cash earns zero; no taxes, market impact or FX','Rolling empirical 80% intervals have no conditional coverage guarantee','No timestamp-verified sentiment used; no claim of global methodological novelty'])
    (out/'facts.json').write_text(json.dumps(facts,indent=2)); print(pd.read_csv(out/'summary.csv').query("period=='Full OOS'").to_string(index=False))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--source',default=str(ROOT/'datasets'/'market')); p.add_argument('--epochs',type=int,default=12); args=p.parse_args(); run(args.source,args.epochs)
