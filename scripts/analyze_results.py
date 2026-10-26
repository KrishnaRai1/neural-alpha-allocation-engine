"""Artifact-derived diagnostics, chart assets, risk-matched tests and annual tables."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'results'; O=R/'figures';O.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Segoe UI','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#334155','axes.titleweight':'bold','figure.facecolor':'white','axes.grid':True,'grid.alpha':.18,'savefig.dpi':170})
COL=['#247f9e','#c26c39','#5d69af','#2e8b70','#9f536d','#d0a22d']
def save(name):
    plt.tight_layout();plt.savefig(O/(name+'.png'),bbox_inches='tight');plt.close()
def main():
    l=pd.read_csv(R/'ledger.csv',parse_dates=['date']); w=pd.read_csv(R/'weights.csv',parse_dates=['date']); d=pd.read_csv(R/'diagnostics.csv',parse_dates=['date']); p=l.pivot(index='date',columns='strategy',values='net'); prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True); ret=prices.pct_change().dropna(); s=pd.read_csv(R/'summary.csv'); f=json.loads((R/'facts.json').read_text())
    names=['Equal weight','Inverse volatility','Neural ensemble','Uncertainty gate','Gate matched inverse']; nav=(1+p[names]).cumprod()
    fig,ax=plt.subplots(figsize=(9,4));nav.plot(ax=ax,color=COL,linewidth=1.5); ax.set_ylabel('Growth of USD 1');ax.set_xlabel('');save('equity')
    fig,ax=plt.subplots(figsize=(9,3.6));(nav/nav.cummax()-1).plot(ax=ax,color=COL,linewidth=1);ax.set_ylabel('Drawdown');save('drawdown')
    fig,ax=plt.subplots(figsize=(9,4));w.set_index('date').plot.area(ax=ax,linewidth=0,colormap='tab20');ax.legend(loc='upper left',bbox_to_anchor=(1,1));ax.set_ylabel('Fraction of NAV');save('weights')
    fig,ax=plt.subplots(figsize=(9,3.8)); d.set_index('date')[['gate','reliability']].plot(ax=ax,color=COL[:2]);ax.set_ylim(-.02,1.02);save('gate')
    fig,ax=plt.subplots(figsize=(9,3.5));ax.plot(d.date,d.coverage.rolling(63).mean(),color=COL[0]);ax.axhline(.8,color=COL[1],ls='--',label='Nominal 80%');ax.set_ylabel('63-session coverage');ax.legend();save('coverage')
    full=s[s.period=='Full OOS'].set_index('strategy');fig,ax=plt.subplots(figsize=(9,4));ax.scatter(full.volatility,full.cagr,color=COL[0]);
    for name,row in full.iterrows(): ax.annotate(name,(row.volatility,row.cagr),fontsize=7,xytext=(4,3),textcoords='offset points')
    ax.set_xlabel('Annual volatility');ax.set_ylabel('Net CAGR');save('frontier')
    annual=(1+p).resample('YE').prod()-1;annual.index=annual.index.year;annual.to_csv(R/'annual_returns.csv')
    fig,ax=plt.subplots(figsize=(9,4));im=ax.imshow(annual[names].T,aspect='auto',cmap='RdYlGn',vmin=-.3,vmax=.4);ax.set_xticks(range(len(annual)),annual.index,rotation=45);ax.set_yticks(range(len(names)),names);fig.colorbar(im,ax=ax,label='Calendar return');save('annual')
    fig,ax=plt.subplots(figsize=(8,5)); im=ax.imshow(ret.corr(),cmap='RdBu_r',vmin=-1,vmax=1);ax.set_xticks(range(len(ret.columns)),ret.columns,rotation=60);ax.set_yticks(range(len(ret.columns)),ret.columns);fig.colorbar(im,ax=ax);save('correlation')
    costrows=[]
    from research.engine import metrics
    for name,g in l.groupby('strategy'):
        for bps in [0,5,10,25,50,100]: costrows.append(dict(strategy=name,bps=bps,**metrics(g.gross-g.turnover*bps/10000)))
    costs=pd.DataFrame(costrows);costs.to_csv(R/'cost_sensitivity.csv',index=False)
    fig,ax=plt.subplots(figsize=(9,3.6))
    for i,name in enumerate(['Uncertainty gate','Neural ensemble','Ridge','Momentum']):
        g=costs[costs.strategy==name];ax.plot(g.bps,g.cagr,label=name,color=COL[i])
    ax.set_xlabel('One-way cost, basis points');ax.set_ylabel('Static-path CAGR');ax.legend();save('costs')
    rng=np.random.default_rng(42); boot=[]
    for control in ['Inverse volatility','Gate matched inverse','Equal weight']:
        delta=(p['Uncertainty gate']-p[control]).to_numpy(); vals=[]
        for _ in range(2000):
            starts=rng.integers(0,len(delta)-21+1,int(np.ceil(len(delta)/21))); vals.append(np.concatenate([delta[k:k+21] for k in starts])[:len(delta)].mean()*252)
        boot.append(dict(control=control,annual_mean_difference=delta.mean()*252,ci_lower=np.quantile(vals,.025),ci_upper=np.quantile(vals,.975),replicates=2000,block_days=21))
    pd.DataFrame(boot).to_csv(R/'bootstrap.csv',index=False)
    exposures=[]
    for name in p:
        beta=np.cov(p[name],p['Equal weight'])[0,1]/p['Equal weight'].var(); exposures.append(dict(strategy=name,beta_equal_weight=beta,mean_cash=l[l.strategy==name].cash.mean(),daily_expected_shortfall_95=p[name][p[name]<=p[name].quantile(.05)].mean()))
    pd.DataFrame(exposures).to_csv(R/'risk_attribution.csv',index=False)
    for year in annual.index:
        g=(1+p[p.index.year==year][names]).cumprod();fig,ax=plt.subplots(figsize=(9,3.5));g.plot(ax=ax,color=COL);ax.set_title(f'{year} calendar path');ax.set_ylabel('Growth from year start');save(f'year_{year}')
    for ticker in prices:
        fig,axes=plt.subplots(2,1,figsize=(9,4),sharex=True);(prices[ticker]/prices[ticker].iloc[0]).plot(ax=axes[0],color=COL[0]);axes[0].set_ylabel('Indexed price');(ret[ticker].rolling(63).std()*np.sqrt(252)).plot(ax=axes[1],color=COL[1]);axes[1].set_ylabel('63d volatility');save('asset_'+ticker)
    (R/'research_findings.md').write_text('# Measured findings\n\n'+full.to_csv()+'\n\n## Paired moving-block intervals\n\n'+pd.DataFrame(boot).to_csv(index=False)+'\n\nThe risk-matched comparison is the appropriate test of incremental forecast value. Risk reduction is not evidence of alpha.\n')
if __name__=='__main__':
    import sys;sys.path.insert(0,str(ROOT));main()
