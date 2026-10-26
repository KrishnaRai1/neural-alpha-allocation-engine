"""Additional BTP II report chapters: literature, mathematics, annual record, assets, sensitivity, terminal guide, appendices."""
import json,textwrap
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Preformatted,Spacer,PageBreak
from optimization.hurdle import conviction
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results';F=R/'figures'
SECT={'AAPL':'Technology','MSFT':'Technology','IBM':'Technology','AMZN':'Consumer discretionary','GOOGL':'Communication','JPM':'Financials','JNJ':'Healthcare','PG':'Consumer staples','WMT':'Consumer staples','XOM':'Energy','CVX':'Energy'}
POL=['Conviction-gated','Robust allocation','No uncertainty','High uncertainty','Risk-only control','Robust 50bp']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#203650','text.color':'#203650','axes.titleweight':'bold'})
C=['#176b87','#d36539','#3c9176','#6b62a0','#c49230']

def maxdd(r):
    n=np.r_[1.,np.cumprod(1+np.asarray(r))];return float((n/np.maximum.accumulate(n)-1).min())

import re
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
_fd=Path(matplotlib.get_data_path())/'fonts'/'ttf'
pdfmetrics.registerFont(TTFont('DJMono',str(_fd/'DejaVuSansMono.ttf')))
SUB=dict(zip('ᵢₜₙ₊₁','itn+1'));SUP=dict(zip('ᵀᵍⁿᴬᴮ⁻','TgnAB−'))
def fix(t):
    t=t.replace('10⁻⁷','1e-7')
    t=re.sub('['+''.join(SUB)+']+',lambda m:'<sub>'+''.join(SUB[c] for c in m.group())+'</sub>',t)
    t=re.sub('['+''.join(SUP)+']+',lambda m:'<super>'+''.join(SUP[c] for c in m.group())+'</super>',t)
    return t.replace('‖','||').replace('⊙','·').replace('10⁻⁷','1e-7').replace('⌈T/B⌉','ceil(T/B)')

def build(para,tbl,figure,callout,kpi_row):
    _p=para;para=lambda t,k='body':_p(fix(t),k)
    prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True);ret=prices.pct_change().dropna();assets=list(prices.columns)
    f=np.load(R/'forecasts.npz');E=f['ensemble'];A=f['actual'];dates=pd.to_datetime(pd.read_csv(R/'diagnostics.csv').date)
    L=pd.read_csv(R/'robust_ledger.csv',parse_dates=['date']);net=L.pivot(index='date',columns='strategy',values='net');turn=L.pivot(index='date',columns='strategy',values='turnover')
    sens=pd.read_csv(R/'sensitivity.csv');ev=json.loads((R/'conviction_evidence.json').read_text())
    pc=lambda x:f'{x:.2%}'
    out={}
    # ---------------- literature ----------------
    lit=[PageBreak(),para('6. Extended literature review','h1'),
     para('This chapter places the project against five bodies of work: neural forecasting of returns, portfolio construction under estimation error, robust optimization, transaction-cost-aware trading, and the statistics of backtest evaluation. The aim is to separate what is established from what this project adds.'),
     para('6.1 Neural forecasting of returns','h2'),
     para('Recurrent networks with gating [1] and self-attention models [2] are effective on sequences with strong, repeatable structure. Daily equity returns have a very low signal-to-noise ratio, so apparent in-sample skill rarely survives. Gu, Kelly and Xiu [10] compare machine-learning methods for return prediction on a broad cross-section and find that gains are concentrated in regularized and nonlinear methods but remain small relative to noise. The present project is consistent with that picture: directional accuracy of the LSTM is 51.8% and the Transformer 50.7%, and no neural model beats the zero forecast by more than a rounding error in root-mean-square error.'),
     para('The practical implication is that forecast evaluation and portfolio evaluation must be separated. A model can have a statistically detectable edge in rank correlation and still lose money after costs, while a model with no detectable edge can look profitable in a rising market simply because the portfolio is long equities. This project therefore compares every neural policy with a matched control that uses the same optimizer and the same mandate.'),
     para('6.2 Portfolio construction under estimation error','h2'),
     para('Markowitz [11] formalized the mean-variance trade-off. Michaud [12] observed that unconstrained optimizers amplify estimation error in expected returns, producing extreme and unstable weights. DeMiguel, Garlappi and Uppal [13] showed that, out of sample, the naive equal-weight portfolio is hard to beat for a range of estimated-moment optimizers. These results motivate three design choices here: a reference portfolio that the optimizer is charged for leaving, a shrunk covariance matrix [3], and box constraints on assets and sectors.'),
     para('Covariance shrinkage toward a structured target improves conditioning and out-of-sample risk estimates [3]. The implementation uses a fixed 70/30 blend of the sample covariance and its diagonal rather than the estimated Ledoit–Wolf coefficient. This choice is documented as a simplification: it was fixed before experiments and not tuned.'),
     para('6.3 Robust optimization','h2'),
     para('Robust optimization replaces uncertain parameters with an uncertainty set and optimizes against the worst case [9]. For a box set around the expected return vector, the worst-case value of a linear objective is the nominal value minus a weighted L1 norm of the position, which is a convex penalty. Goldfarb and Iyengar [14] developed robust portfolio selection for ellipsoidal and factor-model uncertainty sets. The box set used here is the simplest member of the family and has the advantage of an interpretable per-asset radius.'),
     para('The project does not claim a new robust formulation. The radius, however, is heuristic: it is the standard deviation of matured forecast residuals annualized, which resembles a standard error but is not a calibrated confidence bound. Distribution-free alternatives such as adaptive conformal inference [4] would provide coverage guarantees under stated conditions and are listed as future work.'),
     para('6.4 Transaction costs and dynamic trading','h2'),
     para('Lobo, Fazel and Boyd [6] show that portfolio optimization with linear and fixed transaction costs can be handled with convex methods. Boyd et al. [7] extend the framework to multi-period trading with forecasts, costs and risk. Garleanu and Pedersen [15] derive optimal dynamic trading with predictable returns and costs, in which the optimal policy partially adjusts toward a target rather than jumping to it. Uziel and El-Yaniv [8] study forecasting for portfolio selection when costs are explicit. These works establish that the correct unit of evaluation for a forecast is the cost-adjusted portfolio decision. The L1 trading term in this project’s objective is a direct instance of that idea, and the partial adjustment it induces is visible in the reduction of turnover as κ rises.'),
     para('6.5 Evaluation, overfitting and dependence','h2'),
     para('Bailey, Borwein, López de Prado and Zhu [16] warn that testing many configurations on one history inflates the best observed performance. López de Prado [17] provides methods for purged validation and for reporting the number of trials. This project reduces that risk by fixing every setting before replay and by reporting all variants, including unfavorable ones. For inference on dependent return series, block resampling [5] and the stationary bootstrap [18] preserve serial dependence that independent resampling would destroy; the 21-session blocks here approximate one monthly review interval.'),
     *callout('<b>What is and is not new.</b> Established: LSTM and attention models, shrunk covariance, robust box uncertainty, L1 cost regularization, block bootstrap. Added here: the alpha-hurdle diagnostic, the conviction audit of forecast magnitude, a hurdle-gated policy, and an analyst terminal that exports a dated decision certificate. No theorem or priority claim is made.')]
    out['lit']=lit
    # ---------------- mathematics ----------------
    note=pd.DataFrame([['w, w_prev','Proposed and current drifted risky weights (n = 11)'],['b','Reference: 90% inverse-volatility portfolio'],['μ','Annualized ensemble forecast, clipped to ±30%'],['Σ','Annualized covariance: 70% sample + 30% diagonal'],['q','Annualized residual standard deviation (uncertainty radius)'],['κ','Uncertainty penalty coefficient (base 0.5)'],['γ, τ','Risk aversion (3) and tracking weight (0.5)'],['c','One-way proportional cost (10 bp = 0.001)'],['G','Sector aggregation matrix'],['h, CR','Alpha hurdle and conviction ratio']],columns=['Symbol','Meaning'])
    mth=[PageBreak(),para('7. Mathematical foundations','h1'),
     para('This chapter states the optimization problem exactly, derives the robust penalty, derives the alpha hurdle, and defines the accounting and inference used in the experiments.'),
     para('7.1 Notation','h2'),tbl(['Symbol','Meaning'],note.values.tolist()),Spacer(1,8),
     para('7.2 The allocation problem','h2'),
     para('Let a = w − b be the active position and d = w − w⁻ the trade. The program solved at each review is'),
     Preformatted('   minimize   (γ/2) wᵀΣw + (τ/2)‖w − b‖² − μᵀ(w − b) + κ Σ qᵢ|wᵢ − bᵢ| + 12c Σ|wᵢ − wᵢ⁻|\n   subject to 0 ≤ wᵢ ≤ 0.20,  1ᵀw ≤ 0.98,  Gw ≤ 0.40,  wᵀΣw ≤ 0.12²',ParagraphStyle('eq',fontName='DJMono',fontSize=7.4,leading=11,leftIndent=14,textColor=colors.HexColor('#17243a'),backColor=colors.HexColor('#eef3f8'),borderPadding=6,spaceAfter=10)),
     para('The first two terms control risk and keep the book near the reference. The third rewards forecast-aligned active return. The fourth and fifth are non-smooth: they are L1 penalties on active positions and on trades. The factor 12 annualizes a one-off rebalance cost, consistent with a roughly monthly review. The problem is convex: the objective is a sum of a positive-definite quadratic, linear terms and L1 norms, and every constraint is linear except the variance ceiling, which is a convex quadratic.'),
     para('7.3 Epigraph reformulation','h2'),
     para('Each absolute value is replaced by an auxiliary variable. Introduce uᵢ ≥ |wᵢ − bᵢ| and vᵢ ≥ |wᵢ − wᵢ⁻| through the four linear inequalities uᵢ ≥ wᵢ − bᵢ, uᵢ ≥ bᵢ − wᵢ, vᵢ ≥ wᵢ − wᵢ⁻ and vᵢ ≥ wᵢ⁻ − wᵢ. At the optimum the inequalities bind because the objective increases in uᵢ and vᵢ. The reformulated problem has 3n = 33 variables and a smooth objective with an analytic gradient, so a sequential quadratic programming method (SLSQP) applies with exact Jacobians for all 4n + 9 = 53 inequality constraints. The solver is rejected, and the review fails loudly, if it does not converge or if any constraint is violated beyond 10⁻⁷.'),
     para('7.4 Why the uncertainty term has the form κ Σ qᵢ|aᵢ|','h2'),
     para('Suppose the true expected return is μ + δ with the box-set uncertainty |δᵢ| ≤ κqᵢ. The worst-case reward of the active position is'),
     Preformatted('   min over δ of (μ + δ)ᵀa  =  μᵀa + min over δ of δᵀa  =  μᵀa − κ Σ qᵢ|aᵢ|,',ParagraphStyle('eq2',fontName='DJMono',fontSize=7.4,leading=11,leftIndent=14,backColor=colors.HexColor('#eef3f8'),borderPadding=6,spaceAfter=10)),
     para('because the minimum is attained at δᵢ = −κqᵢ·sign(aᵢ). Maximizing the worst-case reward is therefore equivalent to subtracting κ Σ qᵢ|aᵢ| from the nominal reward. This is the support-function result for a box set and is standard in robust optimization [9, 14]. Larger κ widens the box, makes every active deviation more expensive, and pulls the solution toward the reference. When κ is large and costs are positive, the optimizer rarely trades.'),
     para('7.5 Derivation of the alpha hurdle','h2'),
     para('Consider asset i and suppose the reference and current holding coincide, bᵢ = wᵢ⁻. Let gᵢ = γ(Σw)ᵢ + τ(wᵢ − bᵢ) − μᵢ be the gradient of the smooth part. At wᵢ = bᵢ both L1 kinks sit at the same point, so the combined subdifferential of the non-smooth part is the interval [−(κqᵢ + 12c), +(κqᵢ + 12c)]. The first-order optimality condition for remaining at wᵢ = bᵢ is |gᵢ| ≤ κqᵢ + 12c. This defines the alpha hurdle hᵢ = 12c + κqᵢ: a forecast whose net marginal benefit is smaller than hᵢ leaves the position unchanged.'),
     para('The conviction ratio CRᵢ = |μᵢ − mean(μ)| / hᵢ replaces gᵢ by the cross-sectionally demeaned forecast. This ignores the risk and tracking contributions to gᵢ and ignores the case bᵢ ≠ wᵢ⁻ in which the two kinks are at different points. CR is therefore a diagnostic heuristic rather than an exact trade trigger, which is why the project validates it empirically (Chapter 5) instead of asserting it.'),
     para('7.6 Accounting identities','h2'),
     para('At each session t, the gross return is rₜᵍ = wₜᵀRₜ where Rₜ is the realized asset return vector. The net return is rₜⁿ = rₜᵍ − cost_t, with cost_t = (c)‖wₜ − wₜ⁻‖₁ on rebalance sessions and zero otherwise. Holdings drift as wₜ₊₁⁻ = wₜ ⊙ (1 + Rₜ) / (1 + rₜⁿ). Cash earns zero and equals 1 − 1ᵀw − cost_t. The review budget of 98% reserves two percent of NAV to fund trading cost, and the code asserts that weights plus cost never exceed one.'),
     para('7.7 Performance statistics','h2'),
     para('For daily net returns rₜ over T sessions, NAV is the cumulative product of (1 + rₜ). CAGR is NAV_T^(252/T) − 1. Volatility is the sample standard deviation times √252. Sharpe is the annualized mean divided by volatility with a zero risk-free rate. Maximum drawdown is the minimum of NAV divided by its running maximum minus one. Annual traded NAV is the mean daily L1 turnover times 252. All statistics are computed from the same ledger by one function, so the app, report and deck cannot disagree.'),
     para('7.8 Block bootstrap','h2'),
     para('To compare two policies, form the daily difference dₜ = rₜᴬ − rₜᴮ. Resample ⌈T/B⌉ blocks of B consecutive sessions with replacement, concatenate and truncate to length T, and record 252 times the mean. Repeat 2,000 times and take the 2.5% and 97.5% quantiles. Blocks of 21 sessions preserve one month of serial dependence for the policy comparison; 63-session blocks are used for the conviction audit because forward windows overlap by up to 21 sessions. The procedure is descriptive and does not correct for specification search.')]
    out['math']=mth
    # ---------------- annual record ----------------
    yrs=sorted(net.index.year.unique());ann=[PageBreak(),para('8. Year-by-year out-of-sample record','h1'),
     para('This chapter reports each of the twelve out-of-sample years separately. For each year the table shows net return, volatility, maximum drawdown and annual traded NAV for the six robust policies; the figure shows the wealth paths of the original uncertainty-gate experiment for the same year. The commentary reads only what is in the tables.')]
    for y in yrs:
        m=net.index.year==y;rows=[]
        for n in POL:
            r=net.loc[m,n].to_numpy();rows.append([n,pc(np.prod(1+r)-1),pc(r.std(ddof=1)*np.sqrt(252)),pc(maxdd(r)),f'{turn.loc[m,n].mean()*252:.2f}×'])
        best=max(rows,key=lambda z:float(z[1].strip('%')));worst=min(rows,key=lambda z:float(z[1].strip('%')))
        j=np.flatnonzero(dates.dt.year==y);acc=float((np.sign(E[j])==np.sign(A[j])).mean());rm=float(np.sqrt(((E[j]-A[j])**2).mean()));rz=float(np.sqrt((A[j]**2).mean()))
        ctx={2020:' The year contains the pandemic sell-off, which tests every volatility ceiling.',2022:' The year was a broad equity decline, so policies that stay invested are tested.',2014:' This is the first out-of-sample year; the first model is trained on 983 rows.'}.get(y,'')
        sect=[para(f'8.{yrs.index(y)+1} {y}','h2'),tbl(['Policy','Net return','Volatility','Max drawdown','Traded NAV'],rows),Spacer(1,5),
          para(f'In {y} the best of the six policies was {best[0]} ({best[1]}) and the weakest was {worst[0]} ({worst[1]}). The ensemble forecast had directional accuracy {acc:.1%} and root-mean-square error {rm:.4f} against {rz:.4f} for a zero forecast across the eleven assets.{ctx}')]
        if (F/f'year_{y}.png').exists():sect+=figure(f'year_{y}',f'Figure {y}. Wealth paths in {y} for the original gate experiment.',150)
        ann+=sect
    out['years']=ann
    # ---------------- assets ----------------
    ac=[PageBreak(),para('9. Asset-level data and diagnostics','h1'),para('The archive contains eleven fixed US equities. This chapter summarizes each asset over the full sample, shows its normalized price path and drawdown, and reports how well the ensemble forecasts it and how often its forecast clears the alpha hurdle.'),*figure('correlation','Figure 9.0. Return correlation across the eleven assets. Energy and technology form visible clusters.',230)]
    oo=ret.loc[dates.iloc[0]:];rows=[];ci=[]
    cr_all=[]
    for j in range(60,len(E)):
        e=A[max(0,j-252):j-1]-E[max(0,j-252):j-1];q=e.std(0)*np.sqrt(252);cr_all.append(conviction(np.clip(E[j]*252,-.3,.3),q))
    cr_all=np.array(cr_all)
    for i,a in enumerate(assets):
        r=ret[a];n=(1+r).cumprod();dd=float((n/n.cummax()-1).min());acc=float((np.sign(E[:,i])==np.sign(A[:,i])).mean())
        rm=float(np.sqrt(((E[:,i]-A[:,i])**2).mean()));rz=float(np.sqrt((A[:,i]**2).mean()))
        rows.append([a,SECT[a],pc((1+r).prod()**(252/len(r))-1),pc(r.std()*np.sqrt(252)),pc(dd),f'{acc:.1%}',f'{rm/rz-1:+.2%}',f'{(cr_all[:,i]>=1).mean():.0%}'])
    ac+=[para('9.1 Summary table','h2'),tbl(['Asset','Sector','CAGR','Vol.','Max DD','Dir. acc.','RMSE vs zero','Above hurdle'],rows),Spacer(1,6),
         para('Directional accuracy is the share of sessions in which the ensemble forecast has the sign of the realized return. RMSE vs zero is the ensemble RMSE divided by the RMSE of a zero forecast, minus one; a negative value would mean the forecast beats zero. The last column is the share of review-eligible sessions in which the asset’s conviction ratio is at least one at κ = 0.5 and 10 bp.')]
    for k,r in enumerate(rows):
        a=r[0];ac+=[para(f'9.{k+2} {a}','h2'),para(f'{a} is a {r[1].lower()} stock. Over the full archive it compounds at {r[2]} with annualized volatility {r[3]} and a maximum drawdown of {r[4]}. The ensemble predicts the sign of its daily return {r[5]} of the time and has RMSE {r[6]} relative to a zero forecast. Its forecast clears the alpha hurdle in {r[7]} of eligible sessions.')]
        if (F/f'asset_{a}.png').exists():ac+=figure(f'asset_{a}',f'Figure 9.{k+1}. {a}: normalized price (top) and drawdown (bottom).',170)
    out['assets']=ac
    # ---------------- sensitivity ----------------
    ks=sens[sens.sweep=='kappa'];ts=sens[sens.sweep=='threshold']
    fig,ax=plt.subplots(1,3,figsize=(10.5,3.1))
    ax[0].plot(ks.value,ks.annual_turnover,'o-',color=C[0]);ax[0].set_title('Annual traded NAV vs κ');ax[0].set_xlabel('κ')
    ax[1].plot(ks.value,ks.max_drawdown,'o-',color=C[1]);ax[1].set_title('Maximum drawdown vs κ');ax[1].set_xlabel('κ');ax[1].yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    ax[2].plot(ks.value,ks.sharpe,'o-',color=C[2]);ax[2].set_title('Sharpe vs κ');ax[2].set_xlabel('κ')
    fig.tight_layout();fig.savefig(F/'sens_kappa.png',dpi=170);plt.close()
    fig,ax=plt.subplots(1,3,figsize=(10.5,3.1))
    ax[0].plot(ts.value,ts.cagr,'o-',color=C[0]);ax[0].axhline(ks[ks.value==.5].cagr.iloc[0],color='#777',ls=':');ax[0].set_title('Net CAGR vs gate threshold');ax[0].yaxis.set_major_formatter(PercentFormatter(1,decimals=1))
    ax[1].plot(ts.value,ts.sharpe,'o-',color=C[2]);ax[1].axhline(ks[ks.value==.5].sharpe.iloc[0],color='#777',ls=':');ax[1].set_title('Sharpe vs gate threshold')
    ax[2].plot(ts.value,ts.annual_turnover,'o-',color=C[1]);ax[2].set_title('Annual traded NAV vs threshold')
    for x in ax:x.set_xlabel('CR threshold')
    fig.tight_layout();fig.savefig(F/'sens_threshold.png',dpi=170);plt.close()
    cs=pd.read_csv(R/'cost_sensitivity.csv');pick=cs[cs.strategy.isin(['Equal weight','Neural ensemble','Uncertainty gate','Inverse volatility'])]
    sn=[para('10. Sensitivity analyses','h1'),para('The headline numbers depend on a handful of fixed settings. This chapter varies the two settings that matter most for the contribution, the uncertainty penalty κ and the conviction-gate threshold, and then revisits trading-cost stress. All replays use the identical forecasts, dates, constraints and execution convention as the base study; only the named parameter changes.'),
      para('10.1 Uncertainty penalty κ','h2'),
      tbl(['κ','Net CAGR','Volatility','Sharpe','Max DD','Traded NAV'],[[f'{r.value:.2f}',pc(r.cagr),pc(r.volatility),f'{r.sharpe:.3f}',pc(r.max_drawdown),f'{r.annual_turnover:.2f}×'] for r in ks.itertuples()]),Spacer(1,6),
      *figure('sens_kappa','Figure 10.1. Effect of the uncertainty penalty on turnover, drawdown and Sharpe.',165),
      para(f'Annual traded NAV falls monotonically from {ks.annual_turnover.iloc[0]:.2f}× at κ = 0 to {ks.annual_turnover.iloc[-1]:.2f}× at κ = 2, a fall of {1-ks.annual_turnover.iloc[-1]/ks.annual_turnover.iloc[0]:.0%}. This is the most robust finding of the project: raising the uncertainty penalty makes the optimizer trade less, with the relationship holding across the whole range. Return and risk are not monotonic. Sharpe peaks at κ = 1 ({ks[ks.value==1].sharpe.iloc[0]:.3f}) and the lowest drawdown also occurs there ({pc(ks[ks.value==1].max_drawdown.iloc[0])}), but at κ = 1.5 and 2 the portfolio drifts toward the reference, takes more equity risk and the drawdown deepens to {pc(ks[ks.value==2].max_drawdown.iloc[0])}. The non-monotonic pattern is a reminder that a single optimal κ is not identified by one retrospective history.'),
      para('10.2 Conviction-gate threshold','h2'),
      tbl(['Threshold','Net CAGR','Sharpe','Max DD','Traded NAV'],[[f'{r.value:.2f}',pc(r.cagr),f'{r.sharpe:.3f}',pc(r.max_drawdown),f'{r.annual_turnover:.2f}×'] for r in ts.itertuples()]),Spacer(1,6),
      *figure('sens_threshold','Figure 10.2. Gate threshold sweep at κ = 0.5. The dotted line marks the ungated base policy.',165),
      para(f'The threshold of one, which follows from the definition of the hurdle, gives CAGR {pc(ts[ts.value==1].cagr.iloc[0])} and Sharpe {ts[ts.value==1].sharpe.iloc[0]:.3f}, above the ungated {pc(ts[ts.value==0].cagr.iloc[0])} and {ts[ts.value==0].sharpe.iloc[0]:.3f}. Thresholds of 0.5 and 0.75 are indistinguishable from the ungated policy. Thresholds of 1.25 and 1.5 are also above it, and 1.5 is higher still, but a threshold of 2 falls back to {pc(ts[ts.value==2].cagr.iloc[0])}. Turnover declines steadily with the threshold, from {ts.annual_turnover.iloc[0]:.2f}× to {ts.annual_turnover.iloc[-1]:.2f}×.'),
      *callout('<b>Honest reading.</b> The gain from gating is not a smooth function of the threshold, and the differences between thresholds are of the order of the noise in a single history. The reduction in turnover is systematic; the improvement in CAGR is suggestive but unproven. The gated policy is therefore presented as a hypothesis for a sealed forward test, not as a result.',ORANGE_C,'#fdf1ea'),
      para('10.3 Trading-cost stress on fixed holdings','h2'),
      para('The original gate experiment also reports a static-path cost sensitivity: holdings are held fixed and the cost per unit of turnover is raised. It answers how much a given path would lose if friction were higher, not how a re-optimized portfolio would adapt. The re-optimized 50 bp experiment in Chapter 4 answers the second question.'),
      tbl(['Strategy','Cost (bp)','CAGR','Sharpe','Max DD'],[[r.strategy,int(r.bps),pc(r.cagr),f'{r.sharpe:.3f}',pc(r.max_drawdown)] for r in pick[pick.bps.isin([0,25,100])].itertuples()]),Spacer(1,6),
      para('The difference between the static and re-optimized stress is itself informative. The robust policy at 50 bp re-optimizes, trades less and loses 2.6 percentage points of CAGR (from 10.57% to 7.94%). That loss is the cost that adaptation cannot remove.')]
    out['sens']=sn
    # ---------------- terminal guide ----------------
    gd=[PageBreak(),para('11. Using the research terminal','h1'),para('The Streamlit terminal reads saved artifacts, so it opens without training or downloading data. This chapter is a task-oriented guide for an analyst. Nine workspaces are available from the sidebar; the evaluation window and the selected portfolio apply across the performance pages.'),
      tbl(['Workspace','Question it answers','Main controls'],[['Executive brief','What is the verdict and how do key metrics compare?','None; headline, KPI strip, wealth path'],['Overview','How did portfolios grow, draw down and vary in risk?','Compare portfolios, evaluation window'],['Allocation desk','What trades does a mandate imply on a given date?','Date, NAV, volatility ceiling, κ, cost, asset and sector caps, starting portfolio'],['Conviction lab','Which forecasts clear the hurdle, and was conviction informative?','Date, κ, cost, restraint frontier'],['Model laboratory','How good are the forecasts, and how reliable?','Read-only diagnostics'],['Risk and costs','How fragile is a path to higher costs?','Cost slider, correlation map'],['Research evidence','What do the matched experiments show?','Downloads of ledger and manifest'],['Architecture','Where is each stage implemented?','Stage selector'],['Documents','Where are the report and slides?','Downloads']]),Spacer(1,8),
      para('11.1 Producing a rebalance proposal','h2'),para('Open the Allocation desk, choose a historical decision date and enter the portfolio value. Set the mandate with the volatility ceiling, asset limit and sector limit, choose the uncertainty penalty and the one-way cost, and select the current portfolio: equal weight, the historical gate holdings, or cash. The optimizer reruns on every change. The page then shows the current and proposed weights, the dollar trades and estimated fees, the sector exposures against their limit, each asset’s contribution to variance, and stress losses for equity, technology and energy shocks and for the worst historical day.'),
      para('The objective decomposition explains the choice: risk penalty, tracking penalty, forecast reward, uncertainty penalty and annualized trade penalty are shown as a waterfall. The trade blotter and the certificate can be downloaded. The certificate records the information cutoff, the proxy-fill date, the mandate, the solver slack and iterations, and every position, and it is labelled as a hypothetical historical proposal.'),
      para('11.2 Using the conviction lab','h2'),para('The first tab plots each asset’s absolute active forecast against its hurdle. Bars that clear the hurdle are highlighted; moving κ or the cost slider shifts the hurdle immediately. The second tab shows the audit: hit rate and signed return by conviction bucket with the block-bootstrap interval. The third compares the gated policy with the base and controls. The fourth re-solves the problem from cash across a range of κ for the chosen date and plots how far the portfolio departs from the reference.'),
      para('11.3 Reading the limits','h2'),para('Every workspace carries the same cautions: the archive ends on 2025-12-30; proposals are hypothetical and use adjusted-price notionals rather than executable share orders; no connection to a broker exists; the universe is a fixed set of surviving stocks. The terminal is a decision-review and research tool.')]
    out['guide']=gd
    # ---------------- appendices ----------------
    code=lambda path:Preformatted('\n'.join(l for raw in (ROOT/path).read_text(encoding='utf-8').split('\n') for l in (textwrap.wrap(raw,118,subsequent_indent='      ',replace_whitespace=False,drop_whitespace=False) or [''])),ParagraphStyle('code',fontName='DJMono',fontSize=5.9,leading=7.6,textColor=colors.HexColor('#17243a'),backColor=colors.HexColor('#f4f7fa'),borderPadding=5))
    s=pd.read_csv(R/'robust_summary.csv')
    app=[PageBreak(),para('Appendix C. Allocator source','h1'),para('The complete convex allocator, reproduced from optimization/robust_allocator.py. Inputs are validated, the program is solved with analytic gradients and Jacobians, and a failed or infeasible solution raises an error.'),code('optimization/robust_allocator.py'),
         para('Appendix D. Hurdle module and tests','h1'),code('optimization/hurdle.py'),Spacer(1,8),code('tests/test_hurdle.py'),
         para('Appendix E. Full results by evaluation window','h1')]
    for period in ['Full OOS','Development','Retrospective holdout']:
        z=s[s.period==period];app+=[para(period,'h2'),tbl(['Policy','CAGR','Vol.','Sharpe','Max DD','Traded NAV'],[[r.strategy,pc(r.cagr),pc(r.volatility),f'{r.sharpe:.3f}',pc(r.max_drawdown),f'{r.annual_turnover:.2f}×'] for r in z.itertuples()]),Spacer(1,6)]
    app+=[para('Appendix F. Reproducibility checklist','h1'),tbl(['Item','Status'],[['Random seed','42, fixed for all neural training'],['Training scale','Annual refit, up to 1,260 matured targets, training-only scaler'],['Information cutoff','Feature window ends at t−2; proxy fill at t−1; return t accounted'],['Constraints','20% asset, 40% sector, 98% invested, 12% estimated volatility'],['Settings frozen','All parameters fixed before replay; no hyperparameter search'],['Solver acceptance','Failure or constraint violation beyond 1e-7 raises an error'],['Tests','16 automated tests covering accounting, optimizer and hurdle'],['Outputs','Ledgers, weights, decisions, audit and sensitivity CSVs in results/'],['Software','Python 3.11, PyTorch, SciPy, Streamlit, Plotly, ReportLab, python-pptx']]),Spacer(1,8),
         para('Appendix G. Glossary','h1'),tbl(['Term','Definition'],[['Alpha hurdle','Minimum annualized active forecast that can pay for the trading and uncertainty charges of an asset'],['Conviction ratio','Absolute active forecast divided by the alpha hurdle'],['Gate','Policy that removes the active tilt of assets whose conviction ratio is below a threshold'],['Active position','Weight minus the 90% inverse-volatility reference'],['Turnover / traded NAV','Sum of absolute weight changes as a fraction of NAV'],['Proxy fill','Adjusted close at t−1 used as a stand-in for an executable price'],['Matched control','Policy using the same optimizer and constraints with zero expected alpha'],['Block bootstrap','Resampling of consecutive-session blocks to preserve dependence'],['Retrospective','Analysis whose settings were chosen after the data were known']])]
    out['app']=app
    return out
ORANGE_C='#b45e37'
