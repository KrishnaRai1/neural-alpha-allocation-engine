from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
R=Path(__file__).resolve().parents[1]/'results';F=R/'figures'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#203650','text.color':'#203650','axes.titleweight':'bold','figure.facecolor':'white','savefig.facecolor':'white'})
colors=['#176b87','#d36539','#3c9176','#6b62a0','#c49230']
a=pd.read_csv(R/'robust_ledger.csv',parse_dates=['date']);p=a.pivot(index='date',columns='strategy',values='net')
def save(name):plt.savefig(F/(name+'.png'),dpi=190,bbox_inches='tight');plt.close()
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True,gridspec_kw={'height_ratios':[2,1]})
for name,col in zip(p,colors):
 n=(1+p[name]).cumprod();axs[0].plot(n,label=name,color=col,lw=1.4);axs[1].plot(n/n.cummax()-1,color=col,lw=1)
axs[0].set_ylabel('Growth of $1, net');axs[0].legend(ncol=3,fontsize=8,loc='upper left');axs[1].set_ylabel('Drawdown');axs[1].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1));fig.tight_layout();save('robust_paths')
s=pd.read_csv(R/'robust_summary.csv').query("period=='Full OOS'").set_index('strategy')
fig,axs=plt.subplots(1,3,figsize=(11,3.2));short=['High uncertainty','No uncertainty','Risk-only control','Robust 50bp','Robust allocation']
for ax,key,title in zip(axs,['cagr','max_drawdown','annual_turnover'],['Net CAGR','Maximum drawdown','Annual traded NAV']):
 ax.barh(short,s.loc[short,key],color=colors);ax.set_title(title,fontsize=11);ax.grid(axis='x',alpha=.15)
 if key!='annual_turnover':ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
 if ax!=axs[0]:ax.set_yticklabels([])
fig.tight_layout();save('robust_ablations')
d=pd.read_csv(R/'robust_decisions.csv',parse_dates=['date']);fig,axs=plt.subplots(2,1,figsize=(10,4.7),sharex=True)
for name,col in [('Robust allocation',colors[0]),('High uncertainty',colors[2]),('Risk-only control',colors[1])]:
 z=d[d.strategy==name];axs[0].plot(z.date,z.turnover,label=name,color=col,lw=1);axs[1].plot(z.date,z.volatility,color=col,lw=1)
axs[0].legend(ncol=3,fontsize=8);axs[0].set_ylabel('L1 traded NAV');axs[1].set_ylabel('Ex ante volatility');axs[1].axhline(.12,color='#777',ls=':',lw=1);axs[1].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1));fig.tight_layout();save('robust_decisions')
fig,ax=plt.subplots(figsize=(11,4.8));ax.axis('off');ax.set_xlim(0,12);ax.set_ylim(0,5)
labels=[('MARKET ARCHIVE','11 equities / 2010–2025\nAdjusted close + SHA-256'),('CAUSAL FEATURES','20-session return window\nInformation cutoff t−2'),('FORECAST MODELS','Ridge / LSTM / attention\nAnnual walk-forward refits'),('UNCERTAINTY','Matured forecast residuals\nReliability + box radius'),('CONSTRAINED ALLOCATION','Risk / active return / costs\nAsset, sector and vol limits'),('REVIEW AND EVIDENCE','Net ledger + matched controls\nTrade and decision exports')]
loc=[(.2,3),(4.2,3),(8.2,3),(8.2,.5),(4.2,.5),(.2,.5)]
for i,((title,body),(x,y)) in enumerate(zip(labels,loc)):
 ax.add_patch(FancyBboxPatch((x,y),3.5,1.35,boxstyle='round,pad=.03',fc='#e8f0f6',ec='#6c8da7',lw=1));ax.text(x+.16,y+1.03,title,fontsize=9.5,weight='bold');ax.text(x+.16,y+.53,body,fontsize=10,va='center',linespacing=1.65)
 if i:
  px,py=loc[i-1];start=(px+3.55,py+.67) if y==py and x>px else (px-.03,py+.67) if y==py else (px+1.75,py-.05);end=(x-.07,y+.67) if y==py and x>px else (x+3.6,y+.67) if y==py else (x+1.75,y+1.43)
  ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=15,color='#cc7946',lw=1.6))
save('architecture_v2')
fig,ax=plt.subplots(figsize=(10,2.8));ax.axis('off');ax.set_xlim(0,10);ax.set_ylim(0,3)
for x,title,body in [(0.2,'t−2: observe','Last feature return\nTraining labels matured'),(3.6,'t−1: rebalance','Adjusted-close proxy fill\nDebit proportional costs'),(7,'t: account','Realized asset return\nUpdate NAV and drift')]:
 ax.add_patch(FancyBboxPatch((x,.65),2.8,1.65,boxstyle='square,pad=.03',fc='#e8f0f6',ec='none'));ax.text(x+.15,1.9,title,weight='bold',fontsize=12);ax.text(x+.15,1.25,body,fontsize=10,linespacing=1.8)
 if x<7:ax.annotate('',xy=(x+3.25,1.45),xytext=(x+2.9,1.45),arrowprops={'arrowstyle':'->','color':'#cc7946','lw':2})
save('clock_v2')
# A compact mathematical specification rendered cleanly for both PDF formats.
formulas=[r'$\min_w\quad \frac{\gamma}{2}w^\top\Sigma w+\frac{\tau}{2}\|w-b\|_2^2-\hat\mu^\top(w-b)$',r'$\qquad +\kappa\sum_i q_i|w_i-b_i|+12c\sum_i|w_i-w_i^-|$',r'$0\leq w_i\leq0.20,\quad \mathbf{1}^\top w\leq0.98,\quad Gw\leq0.40,\quad w^\top\Sigma w\leq0.12^2$']
fig,ax=plt.subplots(figsize=(11,2.4));ax.axis('off')
for y,t in zip([.79,.43,.07],formulas):ax.text(.02,y,t,fontsize=17)
save('robust_equation')
print('Research figures rendered')
# Model computation graph, shared with the model laboratory.
fig,ax=plt.subplots(figsize=(11,4));ax.axis('off');ax.set_xlim(0,11);ax.set_ylim(0,4)
blocks=[(.1,1.25,2.1,1.35,'INPUT TENSOR','20 × 11 returns\nTrain-only scaling'),(3,2.7,3.1,1,'RIDGE','Flatten 220 features\nL2 penalty = 100'),(3,1.4,3.1,1,'LSTM','24 recurrent states\nFinal-state projection'),(3,.1,3.1,1,'TRANSFORMER','24 embeddings / 4 heads\nPosition + attention + FFN'),(7.1,1.25,3.4,1.35,'ENSEMBLE OUTPUT','Three-model arithmetic mean\n11 next-return forecasts')]
for x,y,w,h,title,body in blocks:
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='square,pad=.03',fc='#e8f0f6',ec='#b6c8d6'));ax.text(x+.12,y+h-.25,title,weight='bold',fontsize=11);ax.text(x+.12,y+h-.45,body,fontsize=9.8,linespacing=1.5,va='top')
for y in [3.2,1.9,.6]:
 ax.annotate('',xy=(2.95,y),xytext=(2.25,1.9),arrowprops={'arrowstyle':'->','color':'#cc7946','lw':1.4})
 ax.annotate('',xy=(7.05,1.9),xytext=(6.15,y),arrowprops={'arrowstyle':'->','color':'#cc7946','lw':1.4})
save('models_v2')

# Legended comparison avoids overlapping labels among nearly identical policies.
sum0=pd.read_csv(R/'summary.csv').query("period=='Full OOS'").set_index('strategy')
fig,ax=plt.subplots(figsize=(8,4.5))
for i,name in enumerate(['Equal weight','Inverse volatility','Neural ensemble','Uncertainty gate','Vol target inverse','Momentum']):
 z=sum0.loc[name];ax.scatter(z.volatility,z.cagr,s=65,color=colors[i%5],marker=['o','s','^','D','v','P'][i],label=name,edgecolor='white',linewidth=.5)
ax.set_xlabel('Annualized volatility');ax.set_ylabel('Net CAGR');ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1));ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1));ax.legend(loc='upper left',fontsize=8,frameon=False);ax.grid(alpha=.15);fig.tight_layout();save('frontier')
