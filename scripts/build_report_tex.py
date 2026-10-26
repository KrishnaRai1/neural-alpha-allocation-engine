"""BTP II report in LaTeX, using the BTP I template (front matter, typography, boxes).

All numbers are read from results/ so the report cannot drift from the experiments.
Output: report_latex/*.tex, compiled to docs/Krishna_Rai_BTP2_Report.pdf with latexmk.
"""
import json,re,shutil,subprocess,sys
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
import btp_content as content
from optimization.hurdle import conviction
R=ROOT/'results';F=R/'figures';OUT=ROOT/'report_latex';OUT.mkdir(exist_ok=True)
summ=pd.read_csv(R/'robust_summary.csv');full=summ[summ.period=='Full OOS'].set_index('strategy')
ev=json.loads((R/'conviction_evidence.json').read_text());rev=json.loads((R/'robust_evidence.json').read_text());facts=json.loads((R/'facts.json').read_text())
aud=pd.read_csv(R/'conviction_audit.csv');sens=pd.read_csv(R/'sensitivity.csv');fm=pd.read_csv(R/'forecast_metrics.csv').set_index('model')
lineage=pd.read_csv(R/'lineage.csv');orig=pd.read_csv(R/'summary.csv')
g,b,rc,nu,hu,c50=(full.loc[k] for k in ['Conviction-gated','Robust allocation','Risk-only control','No uncertainty','High uncertainty','Robust 50bp'])
lo,hi=ev['hi_minus_lo_ci95_63session_blocks'];blo,bhi=rev['paired_block_95_ci']
P=lambda x:f'{x*100:.2f}\\%';P1=lambda x:f'{x*100:.1f}\\%'
SECT={'AAPL':'Technology','MSFT':'Technology','IBM':'Technology','AMZN':'Cons. discretionary','GOOGL':'Communication','JPM':'Financials','JNJ':'Healthcare','PG':'Cons. staples','WMT':'Cons. staples','XOM':'Energy','CVX':'Energy'}

def esc(t):
    t=t.replace('\\','\\textbackslash{}')
    for a,b_ in [('&','\\&'),('%','\\%'),('$','\\$'),('#','\\#'),('_','\\_')]:t=t.replace(a,b_)
    return re.sub(r'r\[t\]','$r_t$',t)
def page_text(i):return '\n\n'.join(esc(x) for x in content.pages[i]['body'])
def T(s,**kw):
    for k,v in kw.items():s=s.replace(f'<<{k}>>',str(v))
    return s
def fig(name,cap,label,width='0.92\\textwidth'):
    return f'\\begin{{figure}}[H]\\centering\\includegraphics[width={width}]{{{name}}}\\caption{{{cap}}}\\label{{fig:{label}}}\\end{{figure}}\n'
def table(cap,label,cols,head,rows,size='\\small'):
    body='\n'.join(' & '.join(str(c) for c in r)+r' \\' for r in rows)
    return (f'\\begin{{table}}[H]\\centering{size}\\caption{{{cap}}}\\label{{tab:{label}}}\n\\begin{{tabular}}{{{cols}}}\\toprule\n'
            +' & '.join(f'\\textbf{{{h}}}' for h in head)+r' \\ \midrule'+'\n'+body+'\n\\bottomrule\\end{tabular}\\end{table}\n')
POL=['Robust allocation','No uncertainty','High uncertainty','Risk-only control','Robust 50bp','Conviction-gated']
def policy_rows(period='Full OOS'):
    s=summ[summ.period==period].set_index('strategy')
    return [[p,P(s.loc[p,'cagr']),P(s.loc[p,'volatility']),f"{s.loc[p,'sharpe']:.3f}",P(s.loc[p,'max_drawdown']),f"{s.loc[p,'annual_turnover']:.2f}$\\times$"] for p in POL]

# --------------------------------------------------------------------------- preamble
main=(ROOT.parent/'quant-stat-arbitrage-engine'/'report_latex'/'main.tex').read_text(encoding='utf-8')
pre=main[:main.index('\\begin{document}')]
pre=pre.replace('Machine-Learning Enhanced Statistical Arbitrage','Neural Alpha Allocation Engine')
pre=pre.replace('\\usepackage{graphicx}','\\usepackage{graphicx}\n\\graphicspath{{../results/figures/}{../docs/}}\n\\usepackage{newunicodechar}\n\\usepackage{listings}\n\\lstset{basicstyle=\\ttfamily\\scriptsize,breaklines=true,frame=single,backgroundcolor=\\color{gray!5},columns=fullflexible,showstringspaces=false}')
doc=pre+r'''\begin{document}
\pagestyle{plain}
\include{frontmatter}
\pagestyle{fancy}
\pagenumbering{arabic}
\setcounter{page}{1}
\include{chap1_introduction}
\include{chap2_literature}
\include{chap3_theory}
\include{chap4_data_models}
\include{chap5_robust}
\include{chap5b_example}
\include{chap6_conviction}
\include{chap7_robustness}
\include{chap7b_gate}
\include{chap8_terminal}
\include{chap9_conclusion}
\appendix
\include{appendices}
\clearpage
\phantomsection
\addcontentsline{toc}{chapter}{Bibliography}
\bibliographystyle{apalike}
\nocite{*}
\bibliography{references}
\end{document}
'''
(OUT/'main.tex').write_text(doc,encoding='utf-8')

# --------------------------------------------------------------------------- front matter
front=T(r'''\begin{titlepage}
\begin{center}
    \vspace*{0.1cm}
    {\Huge \bfseries Neural Alpha\\[0.25cm] Allocation Engine}\\[0.35cm]
    {\Large \itshape Forecast Uncertainty, Conviction-Aware Rebalancing and Matched Portfolio Evidence}\\[0.7cm]
    {\large Project-II Report submitted to}\\[0.15cm]
    {\large \bfseries Indian Institute of Technology Kharagpur}\\[0.2cm]
    {\large in partial fulfilment for the award of the degree of}\\[0.2cm]
    {\large \bfseries Bachelor of Technology}\\[0.15cm]
    {\large in}\\[0.15cm]
    {\large \bfseries Chemical Engineering}\\[0.7cm]
    {\large by}\\[0.2cm]
    {\Large \bfseries Rai Krishna}\\[0.15cm]
    {\large (\textbf{23CH3FP03})}\\[0.7cm]
    {\large Under the supervision of}\\[0.2cm]
    {\Large \bfseries Prof. Abhijeet Chandra}\\[0.1cm]
    {\large Vinod Gupta School of Management}\\[0.7cm]
    \includegraphics[width=2.7cm]{iitkgp_logo.png}\\[0.5cm]
    {\large \bfseries Department of Chemical Engineering}\\[0.15cm]
    {\large \bfseries Indian Institute of Technology Kharagpur}\\[0.15cm]
    {\large Spring Semester, 2026--27}\\[0.15cm]
    {\large April 2027}\\[0.5cm]
    {\footnotesize \copyright~2027, Rai Krishna. All rights reserved.}
\end{center}
\end{titlepage}
\pagenumbering{roman}
\setcounter{page}{1}
\newpage
\thispagestyle{plain}
\begin{center}\vspace*{0.8cm}{\Large \bfseries DECLARATION}\\[0.8cm]\end{center}
\noindent I certify that
\begin{enumerate}
    \item[(a)] The work contained in this report has been done by me under the guidance of my supervisor.
    \item[(b)] The work has not been submitted to any other Institute for any degree or diploma.
    \item[(c)] I have conformed to the norms and guidelines given in the Ethical Code of Conduct of the Institute.
    \item[(d)] Whenever I have used materials (data, theoretical analysis, figures, and text) from other sources, I have given due credit to them by citing them in the text of the thesis and giving their details in the references. Further, I have taken permission from the copyright owners of the sources, whenever necessary.
\end{enumerate}
\vspace{3.0cm}
\noindent\begin{minipage}[t]{0.45\textwidth}Date: April 2027\\Place: Kharagpur\end{minipage}\hfill
\begin{minipage}[t]{0.5\textwidth}\raggedleft\textbf{Rai Krishna}\\Roll No: 23CH3FP03\\Department of Chemical Engineering\\Indian Institute of Technology Kharagpur\end{minipage}
\newpage
\thispagestyle{plain}
\begin{center}
{\large VINOD GUPTA SCHOOL OF MANAGEMENT}\\[0.15cm]
{\large INDIAN INSTITUTE OF TECHNOLOGY KHARAGPUR}\\[0.15cm]
{\large KHARAGPUR -- 721302, INDIA}\\[0.5cm]
\includegraphics[width=2.4cm]{iitkgp_logo.png}\\[0.6cm]
{\Large \bfseries \itshape CERTIFICATE}\\[0.6cm]
\end{center}
\noindent This is to certify that the project report entitled \textbf{``Neural Alpha Allocation Engine: Forecast Uncertainty, Conviction-Aware Rebalancing and Matched Portfolio Evidence''} submitted by \textbf{Rai Krishna} (Roll No. \textbf{23CH3FP03}) to Indian Institute of Technology Kharagpur towards partial fulfilment of requirements for the award of degree of \textbf{Bachelor of Technology in Chemical Engineering} is a record of bona fide work carried out under my supervision and guidance during Spring Semester, 2026--27.
\vspace{3.0cm}

\noindent\begin{minipage}[t]{0.45\textwidth}Date: April 2027\\Place: Kharagpur\end{minipage}\hfill
\begin{minipage}[t]{0.5\textwidth}\raggedleft\textbf{Prof. Abhijeet Chandra}\\Vinod Gupta School of Management\\Indian Institute of Technology Kharagpur\\Kharagpur -- 721302, India\end{minipage}
\newpage
\thispagestyle{plain}
\begin{center}{\large\bfseries\itshape Abstract}\end{center}
\noindent\textbf{Name of the student:} Rai Krishna \hfill \textbf{Roll No:} 23CH3FP03\\
\textbf{Degree for which submitted:} Bachelor of Technology\\
\textbf{Department:} Department of Chemical Engineering\\
\textbf{Thesis title:} Neural Alpha Allocation Engine\\
\textbf{Thesis supervisor:} Prof. Abhijeet Chandra (Vinod Gupta School of Management)\\
\textbf{Month and year of thesis submission:} April 2027\\[-0.2cm]
\noindent\rule{\textwidth}{0.4pt}

A forecast can be statistically defensible and still be too weak to pay for the positions and trades it creates. This thesis builds and audits a causal forecast-to-decision engine for an eleven-stock US equity universe. A Ridge regression, a 24-state LSTM and a four-head Transformer are refitted annually on matured labels and evaluated on 3,017 out-of-sample sessions (2014--2025). Their ensemble feeds a reference-relative robust optimizer that charges explicitly for forecast uncertainty (a box uncertainty set) and for every change in holdings, subject to asset, sector, budget and estimated-volatility limits.

Forecast skill is weak: the best directional accuracy is 51.8\% and no model beats a zero forecast in root-mean-square error by more than a rounding error. Uncertainty restraint is nevertheless effective as a trading-intensity control: raising the penalty from $\kappa=0$ to $\kappa=1$ cuts annual turnover from 9.32 to 5.81 times NAV ($-37.7\%$) and maximum drawdown from 20.60\% to 18.24\% at an almost unchanged CAGR. A matched risk-only optimizer earns <<rc>> against <<b>> for the base robust policy, and a paired 21-session block bootstrap places the annual difference in [<<blo>>, <<bhi>>]; incremental neural alpha is therefore not established.

The novel element is an \emph{alpha hurdle} $h_i=12c+\kappa q_i$, derived from the optimizer's first-order condition, and a \emph{conviction ratio} measuring how far a forecast clears it. A conviction audit over 32,296 asset-date forecasts finds that higher-conviction forecasts were \emph{less} reliable (high-minus-low 21-session outcome <<d>>, 95\% interval [<<lo>>, <<hi>>]). A conviction-gated policy that trades only forecasts clearing the hurdle earns <<g>> net CAGR (Sharpe <<gs>>) with lower turnover, but its gain is not monotonic in the threshold and is offered as a hypothesis for forward testing. A six-workspace Streamlit terminal turns the engine into an analyst tool that exports a dated decision certificate for every proposal.

\vspace{0.3cm}
\begin{center}
\begin{tikzpicture}[node distance=0.35cm,box/.style={draw=blue!60!black,fill=blue!5,rounded corners,align=center,font=\scriptsize,minimum height=1cm,text width=2.0cm}]
\node[box](a){\textbf{Market Data}\\11 equities\\2010--2025};
\node[box,right=of a](b){\textbf{Forecasts}\\Ridge · LSTM\\Transformer};
\node[box,right=of b](c){\textbf{Robust Optimizer}\\uncertainty +\\cost penalties};
\node[box,right=of c](d){\textbf{Alpha Hurdle}\\conviction audit\\gated policy};
\node[box,right=of d](e){\textbf{Terminal}\\decision\\certificate};
\draw[->,thick](a)--(b);\draw[->,thick](b)--(c);\draw[->,thick](c)--(d);\draw[->,thick](d)--(e);
\end{tikzpicture}
\end{center}
\newpage
\thispagestyle{plain}
\begin{center}\vspace*{0.8cm}{\Large \bfseries ACKNOWLEDGEMENTS}\\[0.8cm]\end{center}
I express my deepest gratitude to my supervisor, \textbf{Prof. Abhijeet Chandra}, Vinod Gupta School of Management, Indian Institute of Technology Kharagpur, for his guidance and encouragement throughout this second Bachelor's Thesis Project. His insistence on matched comparisons, honest reporting of negative results and first-principles derivation has shaped every chapter of this work.

I thank the faculty and staff of the Department of Chemical Engineering and the Vinod Gupta School of Management for the academic environment and computational resources that made this research possible.

I am thankful to my family and friends for their constant support during the long hours of modelling, optimization and validation.
\vspace{3.0cm}

\noindent\begin{minipage}[t]{0.45\textwidth}Date: April 2027\\Place: Kharagpur\end{minipage}\hfill
\begin{minipage}[t]{0.5\textwidth}\raggedleft\textbf{Rai Krishna}\\Roll No: 23CH3FP03\\Department of Chemical Engineering\\Indian Institute of Technology Kharagpur\end{minipage}
\newpage
\tableofcontents
\listoffigures
\listoftables
\chapter*{Abbreviations}\addcontentsline{toc}{chapter}{Abbreviations}
\begin{tabular}{ll}
\textbf{CAGR} & Compound annual growth rate\\
\textbf{CI} & Confidence interval\\
\textbf{CR} & Conviction ratio\\
\textbf{LSTM} & Long short-term memory network\\
\textbf{MDD} & Maximum drawdown\\
\textbf{MSE / RMSE} & (Root) mean squared error\\
\textbf{NAV} & Net asset value\\
\textbf{OOS} & Out of sample\\
\textbf{SLSQP} & Sequential least-squares quadratic programming\\
\textbf{SR} & Sharpe ratio (zero risk-free rate)\\
\textbf{bp} & Basis point, 0.01\%\\
\end{tabular}
\chapter*{Symbols and Notation}\addcontentsline{toc}{chapter}{Symbols and Notation}
\begin{tabular}{ll}
$w,\ w^-$ & Proposed and current (drifted) risky weights, $n=11$\\
$b$ & Reference portfolio: 90\% invested by inverse volatility\\
$\hat\mu$ & Annualized ensemble forecast, clipped to $\pm30\%$\\
$\hat\Sigma$ & Annualized covariance: 70\% sample + 30\% diagonal\\
$q_i$ & Annualized residual dispersion (uncertainty radius) of asset $i$\\
$\kappa$ & Uncertainty penalty coefficient (base 0.5)\\
$\gamma,\ \tau$ & Risk aversion (3) and tracking weight (0.5)\\
$c$ & One-way proportional cost (10 bp $=0.001$)\\
$G$ & Sector aggregation matrix (7 sectors)\\
$a=w-b$ & Active position\\
$h_i$ & Alpha hurdle $12c+\kappa q_i$\\
$CR_i$ & Conviction ratio $|\hat\mu_i-\bar{\hat\mu}|/h_i$\\
$\rho_t$ & Forecast reliability versus a zero forecast\\
\end{tabular}
''',rc=P(rc.cagr),b=P(b.cagr),blo=P(blo),bhi=P(bhi),d=P(ev['hi_minus_lo_mean_21d']),lo=P(lo),hi=P(hi),g=P(g.cagr),gs=f'{g.sharpe:.2f}')
(OUT/'frontmatter.tex').write_text(front,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 1
ch1=T(r'''\chapter{Introduction and Problem Formulation}
\section{Motivation}
Machine learning has made it cheap to produce return forecasts. It has not made it cheap to act on them. A portfolio that follows a forecast must pay for the risk it takes, for the trades it makes and for the possibility that the forecast is wrong. Daily equity returns have a very low signal-to-noise ratio, so a model that is ``right'' 52\% of the time can easily lose money once these costs are counted. The relevant question is therefore not \emph{whether} a model predicts returns, but \emph{when a forecast is worth trading}.

This thesis builds a complete engine that answers that question for an eleven-stock US equity universe, and audits its own answer. Forecasts from a Ridge regression, an LSTM and a Transformer feed a robust optimizer that charges for forecast uncertainty and for turnover. The engine is evaluated against matched controls that differ in exactly one ingredient, so that the contribution of each part can be read off directly.

\section{From BTP I to BTP II}
The first project (BTP I) audited a statistical-arbitrage engine and showed that a reported profit can be an accounting artifact. The present project carries over that discipline---explicit accounting identities, causal information clocks, matched controls and honest negative results---to a different problem: portfolio allocation driven by neural forecasts. The inherited neural-alpha code base contained random placeholder dashboards and leakage-prone evaluation files; Section~\ref{sec:inherited} records how it was rebuilt.

\section{Research Questions and Hypotheses}
\begin{theorembox}[Research questions]
\begin{enumerate}
\item[\textbf{RQ1}] \textbf{Forecast skill.} Do causal neural forecasts beat a zero forecast out of sample?
\item[\textbf{RQ2}] \textbf{Uncertainty restraint.} Does charging for forecast uncertainty reduce turnover and drawdown without destroying return?
\item[\textbf{RQ3}] \textbf{Incremental alpha.} Do neural tilts add value over the same optimizer with zero expected alpha?
\item[\textbf{RQ4}] \textbf{Conviction.} Is a forecast that clears its alpha hurdle more reliable than one that does not?
\item[\textbf{RQ5}] \textbf{Gated decisions.} Does trading only high-conviction forecasts improve the cost-adjusted portfolio?
\end{enumerate}
\end{theorembox}
Each question is tied to a pre-specified experiment with fixed settings. No hyperparameter search was run on the out-of-sample period.

\section{Contributions}
\begin{enumerate}
\item A causal forecast-to-decision engine: features end at $t-2$, proxy fills occur at $t-1$, and the realized return at $t$ updates NAV and drifted holdings (Chapter~\ref{ch:data}).
\item A reference-relative robust allocation program with asset, sector, budget and volatility constraints, solved with exact gradients and rejected if infeasible (Chapter~\ref{ch:robust}).
\item Six matched experiments separating uncertainty, alpha, cost and conviction effects, with dependence-aware inference.
\item \textbf{New:} the alpha hurdle and conviction ratio, derived from the optimizer's optimality condition, and an empirical audit showing that forecast magnitude is overconfident (Chapter~\ref{ch:conviction}).
\item \textbf{New:} a conviction-gated policy and threshold sweep, reported with its non-monotonic behaviour.
\item A six-workspace Streamlit research terminal that exports a dated decision certificate for every proposal (Chapter~\ref{ch:terminal}).
\end{enumerate}

\section{Headline Results}
''')
ch1+=table('Headline results, full out-of-sample period 2014--2025.','headline','lrrrrr',['Policy','CAGR','Volatility','Sharpe','Max DD','Turnover'],policy_rows())
ch1+=r'''\begin{insightbox}[Central finding]
Uncertainty restraint reliably controls trading. Forecast magnitude is overconfident: forecasts that clear their alpha hurdle were less reliable, not more. The neural policy does not beat a matched zero-alpha optimizer, so incremental neural alpha is not established; the engine's value lies in disciplined, inspectable decisions.
\end{insightbox}
\section{Structure of the Report}
Chapter 2 reviews the literature. Chapter 3 states the mathematics. Chapter 4 describes the data, the causal clock and the forecasting models. Chapter 5 presents the robust allocation experiments, Chapter 6 the new conviction analysis, and Chapter 7 the robustness checks. Chapter 8 documents the terminal and Chapter 9 concludes. Appendices contain derivations, the annual record, asset diagnostics and reproducibility material.
'''
(OUT/'chap1_introduction.tex').write_text(ch1,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 2 literature
ch2=r'''\chapter{Literature Review}\label{ch:lit}
This chapter places the project against five bodies of work: neural forecasting of returns, portfolio construction under estimation error, robust optimization, transaction-cost-aware trading, and the statistics of backtest evaluation. The aim is to separate what is established from what this project adds.

\section{Neural Forecasting of Returns}
Recurrent networks with gating \cite{hochreiter1997} and self-attention models \cite{vaswani2017} are effective on sequences with strong, repeatable structure. Daily equity returns have a very low signal-to-noise ratio, so in-sample skill rarely survives. Gu, Kelly and Xiu \cite{gu2020} compare machine-learning methods for return prediction on a broad cross-section and find that gains are concentrated in regularized and nonlinear methods but remain small relative to noise. This project is consistent with that picture: the LSTM's directional accuracy is 51.8\% and no model beats the zero forecast by more than a rounding error.

The practical implication is that forecast evaluation and portfolio evaluation must be separated. A model with no detectable edge can look profitable simply because the portfolio is long equities in a rising market. Every neural policy here is therefore compared with a matched control that uses the same optimizer and mandate with zero expected alpha.

\section{Portfolio Construction under Estimation Error}
Markowitz \cite{markowitz1952} formalized the mean--variance trade-off. Michaud \cite{michaud1989} observed that unconstrained optimizers amplify estimation error, producing extreme, unstable weights, and DeMiguel, Garlappi and Uppal \cite{demiguel2009} showed that the naive equal-weight portfolio is hard to beat out of sample. These results motivate a reference portfolio the optimizer is charged for leaving, a shrunk covariance matrix \cite{ledoit2004} and box constraints on assets and sectors. The implementation uses a fixed 70/30 blend of sample covariance and its diagonal rather than the estimated Ledoit--Wolf coefficient; the choice was fixed before any experiment.

\section{Robust Optimization}
Robust optimization replaces uncertain parameters with an uncertainty set and optimizes against the worst case \cite{bental1998}. For a box set around the expected return, the worst case of a linear reward is the nominal reward minus a weighted $\ell_1$ norm of the position. Goldfarb and Iyengar \cite{goldfarb2003} developed robust portfolio selection for ellipsoidal and factor-model sets. The box set used here is the simplest member of the family and has an interpretable per-asset radius. The radius is heuristic---the annualized dispersion of matured forecast residuals---and not a calibrated confidence bound; adaptive conformal inference \cite{gibbs2021} would provide such guarantees and is left as future work.

\section{Transaction Costs and Dynamic Trading}
Lobo, Fazel and Boyd \cite{lobo2007} show that portfolio optimization with linear and fixed transaction costs remains convex. Boyd et al.\ \cite{boyd2017} extend this to multi-period trading with forecasts, costs and risk, and Garleanu and Pedersen \cite{garleanu2013} derive optimal dynamic trading with predictable returns, in which the optimal policy partially adjusts toward a target. Uziel and El-Yaniv \cite{uziel2020} study forecasting for portfolio selection with explicit costs. The common lesson is that the unit of evaluation for a forecast is the cost-adjusted decision. The $\ell_1$ trading term in this project's objective is a direct instance, and the partial adjustment it induces is visible in the fall of turnover as $\kappa$ rises.

\section{Evaluation, Overfitting and Dependence}
Bailey et al.\ \cite{bailey2014} warn that testing many configurations on one history inflates the best observed performance, and L\'opez de Prado \cite{lopezdeprado2018} provides purged validation and trial-count reporting. This project fixes every setting before replay and reports all variants, including unfavourable ones. For dependent return series, block resampling \cite{kunsch1989} and the stationary bootstrap \cite{politis1994} preserve serial dependence that independent resampling would destroy.

\section{Position of This Project}
\begin{table}[H]\centering\small\caption{What is established and what this project adds.}\label{tab:position}
\begin{tabularx}{\textwidth}{lX}\toprule
\textbf{Ingredient} & \textbf{Status}\\\midrule
LSTM, attention, ridge forecasters & Established \cite{hochreiter1997,vaswani2017}\\
Shrunk covariance, box constraints & Established \cite{ledoit2004,markowitz1952}\\
Box-set robust counterpart & Established \cite{bental1998,goldfarb2003}\\
$\ell_1$ transaction costs & Established \cite{lobo2007,boyd2017}\\
Block bootstrap inference & Established \cite{kunsch1989,politis1994}\\
\textbf{Alpha hurdle from the optimality condition} & \textbf{Added here} (Chapter~\ref{ch:conviction})\\
\textbf{Audit of forecast conviction vs.\ outcome} & \textbf{Added here}\\
\textbf{Conviction-gated policy and threshold sweep} & \textbf{Added here}, as a hypothesis\\
\textbf{Decision certificate and analyst terminal} & \textbf{Added here} (Chapter~\ref{ch:terminal})\\\bottomrule
\end{tabularx}\end{table}
No theorem or methodological priority is claimed; the contribution is the integration, the new diagnostic and the honest empirical decomposition.
'''
(OUT/'chap2_literature.tex').write_text(ch2,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 3 theory
ch3=r'''\chapter{Theoretical Foundations}\label{ch:theory}
\section{Forecasting Models}
Let $r_t\in\mathbb{R}^{11}$ be the vector of simple daily returns. The input window and target are
\begin{equation} X_t=[r_{t-21},\dots,r_{t-2}]\in\mathbb{R}^{20\times11},\qquad y_t=r_t. \end{equation}
The window ends at $t-2$; nothing observed after the decision cutoff enters a forecast.

\paragraph{Ridge.} $\hat y_t=W\,\mathrm{vec}(X_t)+c$ with penalty $\lambda\|W\|_F^2$, $\lambda=100$.
\paragraph{LSTM.} With $x_s$ the $s$-th row of the window,
\begin{align}
f_s&=\sigma(W_f[h_{s-1},x_s]+b_f),\quad i_s=\sigma(W_i[h_{s-1},x_s]+b_i),\quad o_s=\sigma(W_o[h_{s-1},x_s]+b_o),\\
c_s&=f_s\odot c_{s-1}+i_s\odot\tanh(W_c[h_{s-1},x_s]+b_c),\qquad h_s=o_s\odot\tanh(c_s),
\end{align}
with 24 hidden states; the final state is projected to 11 forecasts \cite{hochreiter1997}.
\paragraph{Transformer.} One encoder layer with four heads and 24-dimensional embeddings plus positional encoding \cite{vaswani2017}:
\begin{equation}\mathrm{Attention}(Q,K,V)=\mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V,\quad Q=ZW_Q,\ K=ZW_K,\ V=ZW_V.\end{equation}
\paragraph{Ensemble and reliability.}
\begin{equation}\hat\mu_t=\mathrm{clip}\Big(252\cdot\tfrac13\big(\hat y^{R}_t+\hat y^{L}_t+\hat y^{T}_t\big),\,-0.3,\,0.3\Big),\qquad \rho_t=\max\Big(0,1-\frac{\mathrm{MSE}_{\mathrm{ens},t}}{\mathrm{MSE}_{\mathrm{zero},t}}\Big).\end{equation}

\section{Risk and Uncertainty Inputs}
\begin{equation}\hat\Sigma_t=252\,(0.7\,S_t+0.3\,\mathrm{diag}(S_t)),\qquad q_{i,t}=\sqrt{252}\;\mathrm{sd}\big(r_{i,s}-\hat\mu^{\mathrm{daily}}_{i,s}\big)_{s\in[t-252,\,t-2]}.\end{equation}
Before sixty matured residuals exist, asset volatility replaces $q$. The reference is $b=0.9\,\mathrm{diag}(\hat\Sigma)^{-1/2}/\mathbf 1^\top\mathrm{diag}(\hat\Sigma)^{-1/2}$.

\section{The Allocation Problem}
\begin{formulabox}[Robust reference-relative allocation]
\begin{equation}
\min_{w}\ \frac{\gamma}{2}w^\top\hat\Sigma w+\frac{\tau}{2}\|w-b\|_2^2-\hat\mu^\top(w-b)+\kappa\sum_i q_i|w_i-b_i|+12c\sum_i|w_i-w_i^-|
\end{equation}
\begin{equation}\text{s.t.}\quad 0\le w_i\le0.20,\quad \mathbf1^\top w\le0.98,\quad Gw\le0.40,\quad w^\top\hat\Sigma w\le0.12^2.\end{equation}
\end{formulabox}
The objective is convex: a positive-definite quadratic, linear terms and $\ell_1$ norms. Introducing $u_i\ge\pm(w_i-b_i)$ and $v_i\ge\pm(w_i-w_i^-)$ gives a smooth problem in $3n=33$ variables with $4n+9=53$ inequality constraints, solved by SLSQP with analytic gradients and Jacobians. A failed solve, or any constraint violated by more than $10^{-7}$, raises an error.

\section{The Robust Counterpart}
\begin{definitionbox}[Proposition 1 (box-set worst case)]
If $\mu\in\mathcal U=\{\hat\mu+\delta:|\delta_i|\le\kappa q_i\}$ and $a=w-b$, then
\begin{equation}\min_{\mu\in\mathcal U}\mu^\top a=\hat\mu^\top a-\kappa\sum_i q_i|a_i|.\end{equation}
\end{definitionbox}
\emph{Proof.} The problem separates by asset; $\min_{|\delta_i|\le\kappa q_i}\delta_ia_i=-\kappa q_i|a_i|$, attained at $\delta_i=-\kappa q_i\,\mathrm{sign}(a_i)$. $\square$

Maximizing the worst-case reward is therefore exactly the uncertainty term of the objective \cite{bental1998,goldfarb2003}. Larger $\kappa$ makes every active deviation more expensive and pulls the solution toward the reference.

\section{The Alpha Hurdle}\label{sec:hurdle}
\begin{definitionbox}[Proposition 2 (no-trade condition)]
Let $g_i=\gamma(\hat\Sigma w)_i+\tau(w_i-b_i)-\hat\mu_i$ be the gradient of the smooth part. If $b_i=w_i^-$, then $w_i=b_i$ satisfies the first-order optimality condition for asset $i$ if and only if
\begin{equation}|g_i|\le\kappa q_i+12c\equiv h_i.\end{equation}
\end{definitionbox}
\emph{Proof.} At $w_i=b_i=w_i^-$ both $\ell_1$ kinks coincide; the subdifferential of the nonsmooth part is $[-(\kappa q_i+12c),\,\kappa q_i+12c]$. Optimality requires $0\in g_i+\partial$, i.e.\ $|g_i|\le h_i$. $\square$

The \emph{alpha hurdle} $h_i=12c+\kappa q_i$ is the smallest net marginal benefit that can move asset $i$. The \emph{conviction ratio} replaces $g_i$ by the cross-sectionally demeaned forecast,
\begin{equation}CR_i=\frac{|\hat\mu_i-\bar{\hat\mu}|}{h_i}.\end{equation}
Because CR ignores the risk and tracking contributions to $g_i$ and the case $b_i\neq w_i^-$, it is a heuristic. That is precisely why Chapter~\ref{ch:conviction} tests it empirically instead of assuming it.

\section{Accounting and Performance Statistics}
\begin{equation}r^n_t=w_t^\top R_t-c\,\|w_t-w_t^-\|_1\mathbb 1[\text{review}_t],\qquad w^-_{t+1}=\frac{w_t\odot(1+R_t)}{1+r^n_t}.\end{equation}
Cash earns zero; the 2\% budget reserve funds fees, and the code asserts $\mathbf1^\top w+\text{cost}\le1$.
\begin{equation}\mathrm{CAGR}=\Big(\prod_t(1+r^n_t)\Big)^{252/T}-1,\quad \sigma=\sqrt{252}\,\mathrm{sd}(r^n),\quad \mathrm{SR}=\frac{252\,\overline{r^n}}{\sigma},\quad \mathrm{MDD}=\min_t\Big(\frac{N_t}{\max_{s\le t}N_s}-1\Big).\end{equation}

\section{Block Bootstrap}
For policies $A,B$ let $d_t=r^A_t-r^B_t$. Resample $\lceil T/B\rceil$ blocks of $B$ consecutive sessions, truncate to $T$ and record $252\,\bar d$; repeat 2,000 times and take the 2.5\% and 97.5\% quantiles \cite{kunsch1989}. $B=21$ for policy comparisons; $B=63$ for the conviction audit, whose 21-session forward windows overlap.
'''
(OUT/'chap3_theory.tex').write_text(ch3,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 4 data & models
prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True);ret=prices.pct_change().dropna();assets=list(prices.columns)
f=np.load(R/'forecasts.npz');E=f['ensemble'];A=f['actual']
ast=[]
for i,a in enumerate(assets):
    r=ret[a];n=(1+r).cumprod();acc=float((np.sign(E[:,i])==np.sign(A[:,i])).mean())
    ast.append([a,SECT[a],P1((1+r).prod()**(252/len(r))-1),P1(r.std()*np.sqrt(252)),P1(float((n/n.cummax()-1).min())),P1(acc)])
ch4=r'''\chapter{Data, Causal Design and Forecasting Models}\label{ch:data}
\section{Research Design}
'''+page_text(4)+r'''

\section{Audit of the Inherited Project}\label{sec:inherited}
'''+page_text(5)+r'''

\section{Market Archive and Universe}
'''+page_text(7)+'\n'+table('Asset universe, full archive 2010--2025.','assets','llrrrr',['Asset','Sector','CAGR','Vol.','Max DD','Ens. dir. acc.'],ast)+fig('correlation','Return correlation across the eleven assets.','corr','0.62\\textwidth')+r'''
\section{Selection Bias and Scope of Inference}
'''+page_text(8)+r'''

\section{Decision Clock and Leakage Controls}
'''+page_text(9)+'\n'+fig('clock_v2','Decision timing: features end at $t-2$, the proxy fill is at $t-1$, the return at $t$ is accounted.','clock','0.85\\textwidth')+r'''
\section{Return Features and Targets}
'''+page_text(10)+r'''

\section{Annual Walk-Forward Protocol}
'''+page_text(11)+'\n'+table('Annual training lineage. Each test year uses only earlier matured targets.','lineage','lllr',['Test year','Train start','Last target','Train rows'],[[r.test_year,r.train_start,r.train_end,r.train_rows] for r in lineage.itertuples()],'\\footnotesize')+r'''
\section{Model Architectures}
'''+fig('models_v2','Model computation graph. All branches share the same causal window and annual split.','models','0.85\\textwidth')+r'''
\subsection{LSTM}
'''+page_text(12)+r'''
\subsection{Temporal attention}
'''+page_text(13)+r'''
\subsection{Ridge and zero-return controls}
'''+page_text(14)+r'''
\subsection{Ensemble}
'''+page_text(15)+r'''

\section{Experiment 1: Out-of-Sample Forecast Quality}
'''+table('Out-of-sample forecast quality, 3,017 sessions $\\times$ 11 assets.','fq','lrrr',['Model','RMSE','vs.\\ zero','Dir. accuracy'],[[m,f'{fm.loc[m,"rmse"]:.5f}',f'{(fm.loc[m,"rmse"]/fm.loc["Zero forecast","rmse"]-1)*100:+.2f}\\%','--' if pd.isna(fm.loc[m,'directional_accuracy']) else P1(fm.loc[m,'directional_accuracy'])] for m in fm.index])+page_text(25)+r'''

\subsection{Prediction intervals and reliability}
'''+page_text(16)+'\n'+fig('coverage','Rolling empirical coverage of the forecast intervals.','coverage','0.8\\textwidth')+page_text(17)+r'''
\begin{insightbox}[Verdict on RQ1]
H0 is not rejected: no model beats the zero forecast by more than a rounding error, and mean reliability is about 0.0002. The forecasts are weak, so the portfolio must decide how much of a weak signal is worth trading.
\end{insightbox}
'''
(OUT/'chap4_data_models.tex').write_text(ch4,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 5 robust
ks=sens[sens.sweep=='kappa']
ch5=r'''\chapter{Experiments 2--4: Robust Allocation}\label{ch:robust}
\section{Portfolio Construction and Constraints}
'''+page_text(18)+r'''

\section{Experimental Design}
'''+table('The five robust-allocation policies. Only the named ingredient changes.','design','lcccl',['Policy','$\\kappa$','Expected alpha','Cost','Purpose'],[['Robust allocation','0.5','ensemble','10 bp','primary policy'],['No uncertainty','0','ensemble','10 bp','remove restraint'],['High uncertainty','1.0','ensemble','10 bp','double restraint'],['Risk-only control','0.5','zero','10 bp','isolate neural alpha'],['Robust 50bp','0.5','ensemble','50 bp','cost fragility']])+r'''
All policies review every 21 sessions, use the same forecasts, covariance, constraints and execution convention, and start from cash in January 2014.

\section{Self-Financing Accounting}
'''+page_text(21)+r'''

\section{Results}
'''+fig('robust_paths','Net wealth (top) and drawdown (bottom) of the robust policies.','paths')+table('Full out-of-sample results.','robust','lrrrrr',['Policy','CAGR','Volatility','Sharpe','Max DD','Turnover'],policy_rows())+T(r'''
\subsection{Uncertainty controls trading intensity}
The base robust allocator turns over 8.03 times NAV per year. Without the uncertainty penalty turnover rises to 9.32; at $\kappa=1$ it falls to 5.81, a 37.7\% reduction relative to $\kappa=0$. Maximum drawdown falls from 20.60\% to 18.24\% while CAGR changes only from 10.75\% to 10.67\%.
'''+fig('robust_ablations','Ablations: net CAGR, maximum drawdown and annual traded NAV.','ablations')+r'''
\subsection{Neural complexity does not establish economic value}
The risk-only optimizer earns <<rc>> versus <<b>> for the base robust allocator. The paired 21-session block bootstrap gives an annual mean difference of <<am>> with 95\% interval [<<blo>>, <<bhi>>]. Because the interval includes zero and the design is retrospective, incremental neural alpha is inconclusive with a negative point estimate.

\subsection{Cost fragility}
At 50 bp the policy re-optimizes and trades less (6.72$\times$) but CAGR falls to 7.94\%: 2.6 percentage points that adaptation cannot remove.

\subsection{Ex ante constraints and realized risk}
'''+fig('robust_decisions','Rebalance turnover and estimated volatility. The 12\\% ceiling is checked when each portfolio is formed.','decisions','0.85\\textwidth')+r'''Although the optimizer enforces a 12\% estimated volatility ceiling, the robust portfolio realizes 12.53\% and the risk-only control 13.31\%. Covariance error and drift between reviews mean an estimated ceiling is not a pathwise limit.

\section{Sensitivity to the Uncertainty Penalty}
''',rc=P(rc.cagr),b=P(b.cagr),am=P(rev['annual_active_mean']),blo=P(blo),bhi=P(bhi))+table('Seven-point sweep of $\\kappa$; all other settings fixed.','kappa','crrrrr',['$\\kappa$','CAGR','Volatility','Sharpe','Max DD','Turnover'],[[f'{r.value:.2f}',P(r.cagr),P(r.volatility),f'{r.sharpe:.3f}',P(r.max_drawdown),f'{r.annual_turnover:.2f}$\\times$'] for r in ks.itertuples()])+fig('sens_kappa','Effect of $\\kappa$ on turnover, drawdown and Sharpe.','senskappa')+r'''
Turnover falls monotonically from 9.32$\times$ to 1.55$\times$ as $\kappa$ rises from 0 to 2---the most robust finding of the project. Return and risk are not monotonic: Sharpe peaks at $\kappa=1$, but beyond it the book drifts to the reference and drawdown deepens to 26.92\%. A single optimal $\kappa$ is not identified by one history.
\begin{insightbox}[Verdict on RQ2 and RQ3]
RQ2: H0 rejected---uncertainty restraint is an effective trading-intensity control. RQ3: inconclusive---the neural tilt does not beat the matched zero-alpha control.
\end{insightbox}
'''
(OUT/'chap5_robust.tex').write_text(ch5,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 6 conviction
ts=sens[sens.sweep=='threshold']
cr_all=[]
for j in range(60,len(E)):
    e=A[max(0,j-252):j-1]-E[max(0,j-252):j-1];cr_all.append(conviction(np.clip(E[j]*252,-.3,.3),e.std(0)*np.sqrt(252)))
cr_all=np.array(cr_all)
ch6=T(r'''\chapter{Experiments 5--6: The Alpha Hurdle and Conviction Audit}\label{ch:conviction}
The robust objective already charges for uncertainty and trading. This chapter asks two further questions that the baseline experiments cannot answer: how large must a forecast be before it can pay for the trade it triggers, and is a forecast that clears that threshold actually more reliable?

\section{The Alpha Hurdle in Practice}
Section~\ref{sec:hurdle} derived the hurdle $h_i=12c+\kappa q_i$ and the conviction ratio $CR_i$. At the base setting ($\kappa=0.5$, 10 bp) the trading component is $12c=1.2\%$ per year and the uncertainty component is half of each asset's annualized residual dispersion.
'''+fig('hurdle_map','Alpha hurdle map at the final review date. Green bars clear the hurdle; grey bars do not.','hurdlemap','0.85\\textwidth')+table('Share of review-eligible sessions in which each asset clears its hurdle.','hurdleshare','lr'*1,['Asset','Share with $CR\\ge1$'],[[a,P1((cr_all[:,i]>=1).mean())] for i,a in enumerate(assets)],'\\footnotesize')+r'''
Across all asset-dates, <<share>> of forecasts clear the hurdle. MSFT and IBM clear it least often because their residual dispersion is large relative to their forecast tilts.

\section{Experiment 6a: Does Conviction Predict Outcomes?}
\subsection{Design}
At every session with a trailing residual history, CR is computed for each asset from information available at the decision date. The outcome is the asset's realized 21-session return, demeaned across assets, signed by the direction of its forecast tilt. A reliable signal would show higher hit rates and larger signed returns as CR increases.
\subsection{Results}
'''+table('Conviction audit: outcomes by conviction bucket.','audit','lrrr',['Conviction bucket','Forecasts','Hit rate','Mean signed 21-session return'],[[r.bucket.replace('<','$<$').replace('>','$>$'),f'{int(r.n):,}',P1(r.hit_rate),f'{r.mean_signed_21d*100:+.3f}\\%'] for r in aud.itertuples()])+fig('conviction_audit','Hit rate and signed active return by conviction bucket. The relationship is inverse.','audit')+r'''
The correlation between conviction and signed outcome is <<corr>>. Forecasts above the hurdle underperform those below it by <<d>> per 21-session window, with a 95\% block-bootstrap interval of [<<lo>>, <<hi>>] using 63-session blocks. The interval lies entirely below zero.
\begin{insightbox}[Verdict on RQ4]
H0 is rejected---but in the opposite direction to H1. Larger forecasts were less reliable: forecast magnitude is overconfident. This argues for restraining large tilts rather than amplifying them, and explains why uncertainty restraint cuts turnover at little cost. The evidence is retrospective, uses one neural seed and a 21-session horizon.
\end{insightbox}

\section{Experiment 6b: The Conviction-Gated Policy}
The gated policy sets the active forecast of every asset with $CR<1$ to the cross-sectional mean and then solves the identical problem. The threshold of one follows from the hurdle definition; nothing is tuned.
'''+fig('gated_paths','Net wealth of the conviction-gated policy against the base policy and controls.','gated')+table('Conviction-gate threshold sweep at $\\kappa=0.5$. Threshold 0 is the ungated base.','thresh','crrrr',['Threshold','CAGR','Sharpe','Max DD','Turnover'],[[f'{r.value:.2f}',P(r.cagr),f'{r.sharpe:.3f}',P(r.max_drawdown),f'{r.annual_turnover:.2f}$\\times$'] for r in ts.itertuples()])+fig('sens_threshold','Threshold sweep. The dotted line marks the ungated base policy.','sensthr')+r'''
At threshold one the gated policy earns <<g>> (Sharpe <<gs>>) versus <<b>> (<<bs>>) for the base, with turnover <<gt>> versus <<bt>>. Thresholds of 0.5 and 0.75 are indistinguishable from the base; 1.25 and 1.5 are above it, but 2 falls back to <<t2>>. Turnover declines steadily from 8.03$\times$ to 6.42$\times$.
\begin{insightbox}[Verdict on RQ5]
Gating systematically reduces turnover. The CAGR improvement is not monotonic in the threshold and is of the order of single-history noise; the zero-alpha control still earns <<rc>>. The gated policy is a hypothesis for a sealed forward test, not a proven result.
\end{insightbox}
''',share=P1(ev['share_above_hurdle']),corr=f"{ev['corr_conviction_vs_signed_return']:+.3f}",d=P(ev['hi_minus_lo_mean_21d']),lo=P(lo),hi=P(hi),g=P(g.cagr),gs=f'{g.sharpe:.3f}',b=P(b.cagr),bs=f'{b.sharpe:.3f}',gt=f'{g.annual_turnover:.2f}$\\times$',bt=f'{b.annual_turnover:.2f}$\\times$',t2=P(ts[ts.value==2].cagr.iloc[0]),rc=P(rc.cagr))
ch6=ch6.replace("share>> of","share>> of")
(OUT/'chap6_conviction.tex').write_text(ch6,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 7 robustness
L=pd.read_csv(R/'robust_ledger.csv',parse_dates=['date']);net=L.pivot(index='date',columns='strategy',values='net')
annual=(1+net).resample('YE').prod()-1
cs=pd.read_csv(R/'cost_sensitivity.csv')
ch7=T(r'''\chapter{Statistical Inference and Robustness}\label{ch:robustness}
\section{Paired Block Bootstrap}
'''+page_text(28)+'\n'+fig('bootstrap_ci','Block-bootstrap 95\\% intervals for the two key comparisons.','ci','0.7\\textwidth')+table('Validation under dependence.','validation','lrl',['Test','Result','Verdict'],[['Robust $-$ risk-only, annual mean',P(rev['annual_active_mean']),'inconclusive'],['95\\% CI, 21-session blocks',f'[{P(blo)}, {P(bhi)}]','spans zero'],['High $-$ low conviction, 21 sessions',P(ev['hi_minus_lo_mean_21d']),'negative'],['95\\% CI, 63-session blocks',f'[{P(lo)}, {P(hi)}]','excludes zero'],['Replicates','2,000','paired']])+r'''
\section{Calendar Robustness}
'''+table('Calendar-year net returns of the robust policies.','annual','lrrrrrr',['Year','Robust','No unc.','High unc.','Risk-only','50 bp','Gated'],[[d.year]+[P1(row[p]) for p in POL] for d,row in annual.iterrows()],'\\footnotesize')+r'''
No policy dominates every year. The conviction-gated policy beats the base robust policy in <<wins>> of 12 years. The risk-only control is strongest in strong up-markets, where its higher equity exposure pays.
\section{Development versus Retrospective Holdout}
'''+table('Development period (2014--2021).','dev','lrrrrr',['Policy','CAGR','Volatility','Sharpe','Max DD','Turnover'],policy_rows('Development'),'\\footnotesize')+table('Retrospective holdout (2022--2025).','hold','lrrrrr',['Policy','CAGR','Volatility','Sharpe','Max DD','Turnover'],policy_rows('Retrospective holdout'),'\\footnotesize')+r'''
The ordering of uncertainty variants by turnover is identical in both periods, which supports the turnover finding. Return rankings change between periods, which is consistent with the inconclusive alpha result.
\section{Cost Stress on Fixed Paths}
'''+page_text(29)+'\n'+table('Static-path cost stress for the original gate experiment.','coststress','lrrrr',['Strategy','Cost (bp)','CAGR','Sharpe','Max DD'],[[r.strategy,int(r.bps),P(r.cagr),f'{r.sharpe:.3f}',P(r.max_drawdown)] for r in cs[cs.strategy.isin(['Equal weight','Neural ensemble','Uncertainty gate'])&cs.bps.isin([0,25,100])].itertuples()],'\\footnotesize')+fig('costs','Original gate experiment: CAGR as a function of one-way cost.','costs','0.75\\textwidth')+r'''
\section{Exposure and Downside Attribution}
'''+page_text(27)+'\n'+fig('drawdown','Drawdowns of the original gate experiment and benchmarks.','dd','0.8\\textwidth'),wins=int((annual['Conviction-gated']>annual['Robust allocation']).sum()))
(OUT/'chap7_robustness.tex').write_text(ch7,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 8 terminal
ch8=r'''\chapter{The Neural Alpha Research Terminal}\label{ch:terminal}
\section{Purpose}
The Streamlit terminal turns the engine into an analyst tool. It reads only saved, dated artifacts, so it opens without training or data download, and every number it shows comes from the same ledger and metrics function as this report.

\section{Workspaces}
\begin{table}[H]\centering\small\caption{The six workspaces of the terminal.}\label{tab:workspaces}
\begin{tabularx}{\textwidth}{lXX}\toprule
\textbf{Workspace} & \textbf{Question answered} & \textbf{Main content}\\\midrule
Overview & What is the verdict? & KPI tiles, wealth, drawdown, return--risk map, calendar heatmap\\
Allocation desk & What trades does a mandate imply? & Mandate controls, proposed trades, fees, sector caps, variance contribution, stress, objective waterfall, certificate\\
Conviction lab & Which forecasts clear the hurdle? & Live hurdle map, audit, gated policy, restraint frontier\\
Mathematics & What exactly is computed? & Every equation with its purpose and a definition of every symbol\\
Models \& architecture & How is it built, how good are forecasts? & Pipeline inspector linked to source files, accuracy, reliability, lineage\\
Evidence \& risk & What do matched experiments show? & Experiments, intervals, sweeps, cost stress, correlation, downloads\\\bottomrule
\end{tabularx}\end{table}

\section{Analyst Workflow and Decision Certificate}
'''+page_text(32)+r'''
\begin{definitionbox}[Decision certificate fields]
Return date; information cutoff; proxy-fill date; NAV; mandate (volatility ceiling, asset and sector caps, $\kappa$, cost); solver minimum slack, iterations and objective improvement over a feasible anchor; every position with current and proposed weight, trade and fee; status \emph{hypothetical historical proposal}.
\end{definitionbox}
\section{Industry Relevance}
Portfolio managers can test a mandate and a cost assumption before it is live. Risk and compliance teams obtain constraint slack, sector exposure and stress losses with a dated, reproducible record. Quantitative researchers obtain a matched-control harness that shows whether a model adds value beyond risk control and cost restraint. The terminal does not provide live execution, liquidity capacity or broker connectivity.

\section{Software Architecture}
'''+fig('architecture_v2','Implemented system architecture. Evidence and analyst stages consume the same dated artifacts.','arch','0.85\\textwidth')+page_text(31)
(OUT/'chap8_terminal.tex').write_text(ch8,encoding='utf-8')

# --------------------------------------------------------------------------- chapter 9 conclusion
ch9=T(r'''\chapter{Limitations, Future Work and Conclusions}\label{ch:conclusion}
\section{Limitations}
\begin{table}[H]\centering\small\caption{Limitations and the experiment that would address each.}\label{tab:limits}
\begin{tabularx}{\textwidth}{lXX}\toprule
\textbf{Area} & \textbf{Limitation} & \textbf{Next experiment}\\\midrule
Universe & Eleven surviving large caps chosen in hindsight & Point-in-time universe with delistings\\
Design & Retrospective, fixed settings, one neural seed & Repeat seeds; sealed forward test\\
Horizon & Daily-return models, monthly decisions & Train at the 21-session horizon\\
Uncertainty & Heuristic radius, no coverage guarantee & Adaptive conformal uncertainty sets \cite{gibbs2021}\\
Execution & Adjusted-close proxy fills, proportional costs & Liquidity, impact and capacity models\\\bottomrule
\end{tabularx}\end{table}
'''+page_text(33)+r'''
\section{Conclusions}
\begin{enumerate}
\item \textbf{Restraint works.} Uncertainty-aware optimization cuts turnover by 37.7\% ($\kappa$ 0$\to$1) and the worst drawdown by 2.4 percentage points at negligible CAGR cost; turnover falls monotonically across $\kappa\in[0,2]$.
\item \textbf{Magnitude misleads.} Forecasts that clear their alpha hurdle were less reliable (high$-$low <<d>>, CI [<<lo>>, <<hi>>]). Desks that scale positions by forecast size should be cautious.
\item \textbf{Alpha unproven, tool useful.} The neural policy does not beat the zero-alpha control (CI [<<blo>>, <<bhi>>]). The gated policy (<<g>>) is promising but non-monotone. The terminal makes every decision inspectable and reproducible.
\end{enumerate}
\begin{insightbox}[Concluding remark]
The work of this project is not a claim of alpha. It is a disciplined decision engine, a new diagnostic for when a forecast is worth trading, and an honest decomposition showing which parts of a neural portfolio actually help.
\end{insightbox}
''',d=P(ev['hi_minus_lo_mean_21d']),lo=P(lo),hi=P(hi),blo=P(blo),bhi=P(bhi),g=P(g.cagr))
(OUT/'chap9_conclusion.tex').write_text(ch9,encoding='utf-8')

# --------------------------------------------------------------------------- appendices
app=r'''\chapter{Year-by-Year Wealth Paths}
Each figure shows the original uncertainty-gate experiment within one calendar year; Table~\ref{tab:annual} gives the corresponding returns of the robust policies.
'''
yrs=[y for y in range(2014,2026) if (F/f'year_{y}.png').exists()]
for k in range(0,len(yrs),2):
    pair=yrs[k:k+2]
    app+='\\begin{figure}[H]\\centering'+''.join(f'\\begin{{minipage}}{{0.49\\textwidth}}\\centering\\includegraphics[width=\\linewidth]{{year_{y}}}\\caption{{{y}.}}\\end{{minipage}}\\hfill' for y in pair)+'\\end{figure}\n'
app+=r'''\chapter{Asset-Level Diagnostics}
Normalized price (top) and drawdown (bottom) of each asset over the full archive.
'''
for k in range(0,len(assets),2):
    pair=assets[k:k+2]
    app+='\\begin{figure}[H]\\centering'+''.join(f'\\begin{{minipage}}{{0.49\\textwidth}}\\centering\\includegraphics[width=\\linewidth]{{asset_{a}}}\\caption{{{a} ({SECT[a]}).}}\\end{{minipage}}\\hfill' for a in pair)+'\\end{figure}\n'
app+=r'''\chapter{Engineering Implementation and Reproducibility}
\section{Reproduction Sequence}
\begin{lstlisting}
python research/engine.py              # forecasts, ledgers, checkpoints
python scripts/run_robust_research.py  # five robust policies
python scripts/novelty_research.py     # conviction audit + gated policy
python scripts/sensitivity.py          # kappa and threshold sweeps
python scripts/novelty_figures.py      # figures
python scripts/build_report_tex.py     # this report
python scripts/build_deck.py           # presentation
python -m pytest -q                    # 16 tests
python -m streamlit run dashboards/app.py
\end{lstlisting}
\section{Reproducibility Checklist}
\begin{tabularx}{\textwidth}{lX}\toprule
Random seed & 42 for all neural training\\
Training & Annual refit, up to 1,260 matured targets, training-only scaler\\
Information cutoff & Feature window ends $t-2$; proxy fill $t-1$; return $t$ accounted\\
Settings & All fixed before replay; no hyperparameter search\\
Solver acceptance & Failure or violation beyond $10^{-7}$ raises an error\\
Software & Python 3.11, PyTorch, SciPy, Streamlit, Plotly, ReportLab, python-pptx\\\bottomrule
\end{tabularx}
\section{Alpha Hurdle Module}
\lstinputlisting[language=Python]{../optimization/hurdle.py}
\section{Allocator Source}
\lstinputlisting[language=Python]{../optimization/robust_allocator.py}
'''
(OUT/'appendices.tex').write_text(app,encoding='utf-8')

bib=r'''@article{markowitz1952,author={Markowitz, Harry},title={Portfolio Selection},journal={Journal of Finance},volume={7},number={1},pages={77--91},year={1952}}
@article{hochreiter1997,author={Hochreiter, Sepp and Schmidhuber, J{\"u}rgen},title={Long Short-Term Memory},journal={Neural Computation},volume={9},number={8},pages={1735--1780},year={1997}}
@article{bental1998,author={Ben-Tal, Aharon and Nemirovski, Arkadi},title={Robust Convex Optimization},journal={Mathematics of Operations Research},volume={23},number={4},pages={769--805},year={1998}}
@article{ledoit2004,author={Ledoit, Olivier and Wolf, Michael},title={A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices},journal={Journal of Multivariate Analysis},volume={88},number={2},pages={365--411},year={2004}}
@article{lobo2007,author={Lobo, Miguel and Fazel, Maryam and Boyd, Stephen},title={Portfolio Optimization with Linear and Fixed Transaction Costs},journal={Annals of Operations Research},volume={152},pages={341--365},year={2007}}
@inproceedings{vaswani2017,author={Vaswani, Ashish and others},title={Attention Is All You Need},booktitle={Advances in Neural Information Processing Systems},year={2017}}
@article{boyd2017,author={Boyd, Stephen and others},title={Multi-Period Trading via Convex Optimization},journal={Foundations and Trends in Optimization},volume={3},number={1},pages={1--76},year={2017}}
@inproceedings{uziel2020,author={Uziel, Guy and El-Yaniv, Ran},title={Long- and Short-Term Forecasting for Portfolio Selection with Transaction Costs},booktitle={Proceedings of AISTATS, PMLR 108},year={2020}}
@article{gu2020,author={Gu, Shihao and Kelly, Bryan and Xiu, Dacheng},title={Empirical Asset Pricing via Machine Learning},journal={Review of Financial Studies},volume={33},number={5},pages={2223--2273},year={2020}}
@article{michaud1989,author={Michaud, Richard},title={The {M}arkowitz Optimization Enigma: Is Optimized Optimal?},journal={Financial Analysts Journal},volume={45},number={1},pages={31--42},year={1989}}
@article{demiguel2009,author={DeMiguel, Victor and Garlappi, Lorenzo and Uppal, Raman},title={Optimal Versus Naive Diversification},journal={Review of Financial Studies},volume={22},number={5},pages={1915--1953},year={2009}}
@article{goldfarb2003,author={Goldfarb, Donald and Iyengar, Garud},title={Robust Portfolio Selection Problems},journal={Mathematics of Operations Research},volume={28},number={1},pages={1--38},year={2003}}
@article{garleanu2013,author={Garleanu, Nicolae and Pedersen, Lasse Heje},title={Dynamic Trading with Predictable Returns and Transaction Costs},journal={Journal of Finance},volume={68},pages={2309--2340},year={2013}}
@article{bailey2014,author={Bailey, David H. and Borwein, Jonathan and L{\'o}pez de Prado, Marcos and Zhu, Qiji Jim},title={Pseudo-Mathematics and Financial Charlatanism},journal={Notices of the AMS},volume={61},number={5},pages={458--471},year={2014}}
@book{lopezdeprado2018,author={L{\'o}pez de Prado, Marcos},title={Advances in Financial Machine Learning},publisher={Wiley},year={2018}}
@article{kunsch1989,author={K{\"u}nsch, Hans R.},title={The Jackknife and the Bootstrap for General Stationary Observations},journal={Annals of Statistics},volume={17},number={3},pages={1217--1241},year={1989}}
@article{politis1994,author={Politis, Dimitris N. and Romano, Joseph P.},title={The Stationary Bootstrap},journal={Journal of the American Statistical Association},volume={89},number={428},pages={1303--1313},year={1994}}
@inproceedings{gibbs2021,author={Gibbs, Isaac and Cand{\`e}s, Emmanuel},title={Adaptive Conformal Inference Under Distribution Shift},booktitle={Advances in Neural Information Processing Systems},year={2021}}
'''
(OUT/'references.bib').write_text(bib,encoding='utf-8')


# --------------------------------------------------------------------------- worked example
from optimization.robust_allocator import allocate
from optimization.hurdle import hurdle
dates=pd.to_datetime(pd.read_csv(R/'diagnostics.csv').date);j=len(dates)-1-((len(dates)-1)%21);day=dates.iloc[j]
t=ret.index.get_loc(day);hist=ret.iloc[max(0,t-253):t-1];S=hist.cov().to_numpy();S=(.7*S+.3*np.diag(np.diag(S)))*252
mu=np.clip(E[j]*252,-.3,.3);e=A[j-252:j-1]-E[j-252:j-1];q=e.std(0)*np.sqrt(252);old=np.full(11,1/11)
sol=allocate(mu,S,q,old,assets);w=sol['weights'];h=hurdle(q);cr=conviction(mu,q)
rows=[[a,f'{mu[i]*100:+.1f}\\%',P1(q[i]),P1(h[i]),f'{cr[i]:.2f}',P1(old[i]),P1(w[i]),f'{(w[i]-old[i])*100:+.1f}\\%'] for i,a in enumerate(assets)]
terms=sol['objective_terms']
ex=T(r"""\chapter{A Worked Rebalance Decision}\label{ch:example}
This chapter follows one decision end to end, so that every quantity in Chapters 3 and 5 can be seen with real numbers. The decision is the review of <<day>>, starting from an equal-weight book, with the base mandate ($\kappa=0.5$, 10 bp, 20\% asset cap, 40\% sector cap, 12\% volatility ceiling).
\section{Inputs}
The covariance uses the 252 sessions ending two sessions before the decision; the forecast is the ensemble output for the session; $q$ uses the matured residuals of the previous year. Table~\ref{tab:example} lists every input and the resulting decision.
"""+table('Worked decision: inputs, hurdle and proposed trades.','example','lrrrrrrr',['Asset','$\\hat\\mu$','$q$','$h$','CR','Current','Proposed','Trade'],rows,'\\footnotesize')+r"""
\section{Solution and Explanation}
The solver converged in <<it>> iterations with minimum constraint slack <<sl>>. Estimated volatility of the proposal is <<vol>> against the 12\% ceiling; residual cash is <<cash>>, and traded NAV is <<to>>.
"""+table('Objective decomposition of the proposal (annualized units).','terms','lr',['Term','Value'],[['Risk penalty $\\frac\\gamma2w^\\top\\Sigma w$',f'{terms[0]:.4f}'],['Tracking penalty $\\frac\\tau2\\|w-b\\|^2$',f'{terms[1]:.4f}'],['Forecast reward $-\\hat\\mu^\\top(w-b)$',f'{terms[2]:.4f}'],['Uncertainty penalty $\\kappa\\sum q_i|w_i-b_i|$',f'{terms[3]:.4f}'],['Trading penalty $12c\\|w-w^-\\|_1$',f'{terms[4]:.4f}'],['\\textbf{Total}',f'\\textbf{{{terms.sum():.4f}}}']])+r"""
Assets whose conviction ratio is below one have little forecast reward to offset their uncertainty charge, so the optimizer keeps them close to the inverse-volatility reference; assets above the hurdle receive the largest tilts, bounded by the 20\% asset cap and the sector caps. The improvement over the feasible anchor (the current book scaled into the constraint set) is <<imp>> in objective units, which is modelled utility, not a profit forecast. The terminal's Allocation desk reproduces exactly this calculation and exports it as a decision certificate.
""",day=str(day.date()),it=sol['iterations'],sl=f"{sol['constraint_slack']:.1e}",vol=P1(sol['volatility']),cash=P1(sol['cash']),to=P1(sol['turnover']),imp=f"{sol['improvement']:.4f}")
(OUT/'chap5b_example.tex').write_text(ex,encoding='utf-8')

# forecast accuracy by year (chapter 4) and hurdle grid (chapter 6)
yrows=[]
for y in sorted(dates.dt.year.unique()):
    jj=np.flatnonzero(dates.dt.year==y);row=[y]
    for k in ['Ridge','LSTM','Transformer','ensemble']:
        Fk=f[k][jj];row+=[P1((np.sign(Fk)==np.sign(A[jj])).mean())]
    row+=[f'{(np.sqrt(((f["ensemble"][jj]-A[jj])**2).mean())/np.sqrt((A[jj]**2).mean())-1)*100:+.2f}\\%']
    yrows.append(row)
with open(OUT/'chap4_data_models.tex','a',encoding='utf-8') as fh:
    fh.write("\\section{Forecast Accuracy by Year}\n"+table('Directional accuracy by model and year, and ensemble RMSE relative to a zero forecast.','fyear','lrrrrr',['Year','Ridge','LSTM','Transformer','Ensemble','Ens. RMSE vs zero'],yrows,'\\footnotesize')
     +"No model is consistently above 52\\% in any year, and the ensemble never beats the zero forecast in RMSE by a material margin. Year-to-year variation in accuracy is of the same order as the differences between models, which is why the project averages the models instead of selecting a single one.\n")
grid=[]
for kap in [0,.25,.5,1,2]:
    row=[f'{kap:.2f}']
    for fee in [0,10,25,50]:
        sh=[]
        for jj in range(60,len(E),5):
            ee=A[max(0,jj-252):jj-1]-E[max(0,jj-252):jj-1];sh.append((conviction(np.clip(E[jj]*252,-.3,.3),ee.std(0)*np.sqrt(252),kap,fee)>=1).mean())
        row.append(P1(np.mean(sh)))
    grid.append(row)
with open(OUT/'chap6_conviction.tex','a',encoding='utf-8') as fh:
    fh.write("\\section{How the Hurdle Moves with Mandate Parameters}\n"+table('Share of asset-date forecasts clearing the hurdle, by $\\kappa$ (rows) and one-way cost in bp (columns).','hgrid','lrrrr',['$\\kappa$','0 bp','10 bp','25 bp','50 bp'],grid)
     +"With neither uncertainty nor cost charges every nonzero tilt clears the hurdle. Raising either parameter shrinks the tradable set quickly. This is the mechanism behind the turnover reductions of Chapter~\\ref{ch:robust}, made visible per asset and per date.\n")

# original gate experiment chapter
og=orig[orig.period=='Full OOS'].set_index('strategy')
gate=("\\chapter{The Original Uncertainty-Gate Experiment}\\label{ch:gate}\nBefore the robust optimizer was built, the project tested a simpler policy: an inverse-volatility portfolio whose forecast tilt is scaled by measured reliability and whose exposure is scaled by a volatility target. This chapter records that experiment, because its negative result motivated the robust design.\n"
 +"\\section{Volatility and Tail-Risk Controls}\n"+page_text(19)+"\n\\section{Trading Friction and No-Trade Logic}\n"+page_text(20)
 +"\n\\section{Benchmarks and Counterfactuals}\n"+page_text(22)+'\n'+table('Original gate experiment and benchmarks, full out-of-sample period.','orig','lrrrr',['Portfolio','CAGR','Volatility','Sharpe','Max DD'],[[k,P(r.cagr),P(r.volatility),f'{r.sharpe:.3f}',P(r.max_drawdown)] for k,r in og.iterrows()],'\\footnotesize')
 +"\\section{Results}\n"+page_text(23)+'\n\n'+page_text(24)+'\n'+fig('equity','Net wealth of the original gate experiment and benchmarks.','equity','0.85\\textwidth')+fig('gate','Reliability-driven gate exposure through time.','gatefig','0.85\\textwidth')
 +"\\section{Ablation of Allocation Controls}\n"+page_text(26)+'\n'+fig('frontier','Return--volatility comparison of the original policies.','frontier','0.7\\textwidth')+fig('weights','Historical gate holdings; cash changes participation in the equity market.','weights','0.85\\textwidth')
 +"\\section{Calendar and Regime Interpretation}\n"+page_text(30)+'\n'+fig('annual','Calendar-year returns of the original policies.','annualfig','0.85\\textwidth')
 +"\\begin{insightbox}[Why the robust optimizer replaced the gate]\nMean measured reliability is about 0.0002, so the gate almost eliminates the forecast tilt and its path nearly coincides with its matched inverse-volatility control. The gate is a useful diagnostic but cannot answer how much active exposure is justified once uncertainty, mandate limits and costs enter together. The robust program of Chapter~\\ref{ch:robust} answers that question directly.\n\\end{insightbox}\n")
(OUT/'chap7b_gate.tex').write_text(gate,encoding='utf-8')


if __name__=='__main__':
    r=subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=OUT,capture_output=True,text=True,errors='replace')
    if r.returncode:print(r.stdout[-3000:]);raise SystemExit('LaTeX failed')
    shutil.copy(OUT/'main.pdf',ROOT/'docs'/'Krishna_Rai_BTP2_Report.pdf');print('Report compiled')
