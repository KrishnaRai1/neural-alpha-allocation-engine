from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from optimization.hurdle import hurdle
R=Path(__file__).resolve().parents[1]/'results';F=R/'figures'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#203650','text.color':'#203650','axes.titleweight':'bold'})
C=['#176b87','#d36539','#3c9176','#6b62a0','#c49230']
a=pd.read_csv(R/'conviction_audit.csv')
fig,ax=plt.subplots(1,2,figsize=(10,3.4))
ax[0].bar(a.bucket,a.hit_rate,color=C[0]);ax[0].axhline(.5,color='#777',ls=':');ax[0].set_ylim(.48,.52);ax[0].set_title('Directional hit rate, next 21 sessions');ax[0].set_xlabel('Conviction ratio |active μ| / hurdle');ax[0].yaxis.set_major_formatter(PercentFormatter(1,decimals=1))
ax[1].bar(a.bucket,a.mean_signed_21d,color=[C[2] if v>0 else C[1] for v in a.mean_signed_21d]);ax[1].axhline(0,color='#777',lw=1);ax[1].set_title('Mean tilt-signed active return, 21 sessions');ax[1].set_xlabel('Conviction ratio |active μ| / hurdle');ax[1].yaxis.set_major_formatter(PercentFormatter(1,decimals=2))
fig.tight_layout();fig.savefig(F/'conviction_audit.png',dpi=190);plt.close()
L=pd.read_csv(R/'robust_ledger.csv',parse_dates=['date']).pivot(index='date',columns='strategy',values='net')
fig,ax=plt.subplots(figsize=(10,3.8))
for name,c,lw in [('Conviction-gated',C[2],2),('Robust allocation',C[0],1.4),('Risk-only control',C[1],1.2),('No uncertainty',C[4],1)]:
    ax.plot((1+L[name]).cumprod(),label=name,color=c,lw=lw)
ax.set_ylabel('Growth of $1, net');ax.legend(ncol=4,fontsize=8,loc='upper left');fig.tight_layout();fig.savefig(F/'gated_paths.png',dpi=190);plt.close()
# hurdle map on the final session
f=np.load(R/'forecasts.npz');E=f['ensemble'];A=f['actual'];assets=list(pd.read_csv(R/'prices.csv',index_col=0,nrows=1).columns)
j=len(E)-1;err=A[j-252:j-1]-E[j-252:j-1];q=err.std(0)*np.sqrt(252);mu=np.clip(E[j]*252,-.3,.3);act=np.abs(mu-mu.mean());h=hurdle(q)
fig,ax=plt.subplots(figsize=(10,3.4));x=np.arange(11)
ax.bar(x,act,color=[C[2] if v>=t else '#b8c4d0' for v,t in zip(act,h)],label='|active forecast|');ax.plot(x,h,'_',color=C[1],ms=28,mew=3,label='Alpha hurdle 12c + κq')
ax.set_xticks(x);ax.set_xticklabels(assets);ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0));ax.set_ylabel('Annualized');ax.legend(fontsize=8);ax.set_title('Alpha hurdle map, final session (2025-12-30)');fig.tight_layout();fig.savefig(F/'hurdle_map.png',dpi=190);plt.close()
ev=__import__('json').loads((R/'robust_evidence.json').read_text());cv=__import__('json').loads((R/'conviction_evidence.json').read_text())
fig,ax=plt.subplots(figsize=(6.4,3.6))
rows=[('Robust − risk-only\n(annual mean active return)',ev['annual_active_mean'],*ev['paired_block_95_ci']),('High − low conviction\n(21-session signed return)',cv['hi_minus_lo_mean_21d'],*cv['hi_minus_lo_ci95_63session_blocks'])]
for i,(n,m,lo,hi) in enumerate(rows):
    ax.plot([lo,hi],[i,i],color=C[1] if hi<0 else C[0],lw=5,solid_capstyle='round');ax.plot(m,i,'o',color='#203650',ms=8)
ax.axvline(0,color='#777',ls=':');ax.set_yticks([0,1]);ax.set_yticklabels([r[0] for r in rows],fontsize=9);ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=1));ax.set_title('Block-bootstrap 95% intervals');ax.set_ylim(-.6,1.6)
fig.tight_layout();fig.savefig(F/'bootstrap_ci.png',dpi=190);plt.close()
