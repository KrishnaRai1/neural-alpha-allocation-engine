"""Generate BTP II PDFs from the measured research artifacts."""
from pathlib import Path
import json,html,math
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Spacer,Table,TableStyle,Image,Frame
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results';D=ROOT/'docs';F=R/'figures'
NAVY=colors.HexColor('#1f3864');PALE=colors.HexColor('#d6e4f2');INK=colors.HexColor('#17243a')
for name,file in [('Segoe','segoeui.ttf'),('SegoeBold','segoeuib.ttf')]:
    path=Path('C:/Windows/Fonts')/file
    if path.exists():pdfmetrics.registerFont(TTFont(name,str(path)))
SANS='Segoe' if 'Segoe' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'
BOLD='SegoeBold' if 'SegoeBold' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold'
BODY=ParagraphStyle('body',fontName='Times-Roman',fontSize=11,leading=14.8,spaceAfter=11,textColor=INK)
SMALL=ParagraphStyle('small',parent=BODY,fontSize=9,leading=12)
facts=json.loads((R/'facts.json').read_text());summary=pd.read_csv(R/'summary.csv');fm=pd.read_csv(R/'forecast_metrics.csv');annual=pd.read_csv(R/'annual_returns.csv',index_col=0);boot=pd.read_csv(R/'bootstrap.csv');risk=pd.read_csv(R/'risk_attribution.csv');ledger=pd.read_csv(R/'ledger.csv');weights=pd.read_csv(R/'weights.csv');diag=pd.read_csv(R/'diagnostics.csv');prices=pd.read_csv(R/'prices.csv',index_col=0,parse_dates=True);lineage=pd.read_csv(R/'lineage.csv');assets=facts['assets']
full=summary[summary.period=='Full OOS'].set_index('strategy');gate=full.loc['Uncertainty gate'];eq=full.loc['Equal weight']
def pct(x):return f'{x:.2%}'
def p(s,style=BODY):return Paragraph(s,style)
def table(headers,rows,width=451,font=8.5):
    cs=ParagraphStyle('cell',fontName='Times-Roman',fontSize=font,leading=font+3,textColor=INK);hs=ParagraphStyle('head',parent=cs,fontName='Times-Bold',textColor=colors.white)
    data=[[p(str(v),hs) for v in headers]]+[[p(html.escape(str(v)),cs) for v in row] for row in rows]
    t=Table(data,colWidths=[width/len(headers)]*len(headers),hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#edf3f8')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]));return t

def fig(name,width=451,height=210):
    from PIL import Image as PILImage
    path=F/(name+'.png');im=PILImage.open(path);h=width*im.height/im.width
    if h>height:width*=height/h;h=height
    return Image(str(path),width=width,height=h,hAlign='CENTER')
def result_table(period='Full OOS',names=None):
    s=summary[summary.period==period]
    if names:s=s[s.strategy.isin(names)]
    return table(['Portfolio','CAGR','Volatility','Sharpe','Max DD'],[[r.strategy,pct(r.cagr),pct(r.volatility),f'{r.sharpe:.3f}',pct(r.max_drawdown)] for r in s.itertuples()])
pages=[]
def add(title,body,items=None,figure=None,caption=None,section='Research and methodology'):
    flow=[p(x) for x in body]
    if items:flow.extend([Spacer(1,7),*items,Spacer(1,9)])
    if figure:flow.extend([fig(figure),Spacer(1,5),p(caption or title,SMALL)])
    pages.append(dict(title=title,flow=flow,section=section,body=body,figure=figure))
add('Title',[])
add('Abstract',[
'This project develops an uncertainty-aware neural allocation engine for a fixed universe of US large-cap equities. The research question is whether the economic value of a forecast can be separated from portfolio exposure, volatility control and trading frequency. The system combines a real LSTM, a self-attention Transformer and a regularized linear forecaster with a reliability gate, a cash allocation policy and an auditable execution ledger.',
f'The dated archive spans {facts["data_start"]} to {facts["data_end"]}. The out-of-sample experiment contains {facts["oos_days"]:,} sessions from {facts["oos_start"]} to {facts["oos_end"]}. Models are refitted annually with training-only scaling. Signals have a full session of separation from the adjusted-close proxy fill. Trading costs are charged on actual weight changes and holdings drift between rebalances.',
f'The gated portfolio realizes net CAGR {pct(gate.cagr)}, volatility {pct(gate.volatility)} and maximum drawdown {pct(gate.max_drawdown)}. Equal weighting realizes {pct(eq.cagr)} CAGR and {pct(eq.max_drawdown)} maximum drawdown. A gate-matched inverse-volatility control produces almost identical results to the neural gate. The experiment therefore does not establish incremental neural alpha.',
'The contribution is a falsifiable decision system that can suppress an ineffective forecast instead of presenting model complexity as usefulness. A Streamlit terminal exposes allocation history, forecast diagnostics, costs and a machine-readable decision passport. The evidence supports a risk-management prototype and a reproducible negative forecasting result, rather than investment readiness or a globally new algorithm.'
],section='Front matter')
add('Contents',[],section='Front matter');add('Contents and evidence map',[],section='Front matter')
add('Research questions and contribution',[
'Prediction and portfolio decision making are different problems. A small improvement in forecast error need not survive costs, and a smaller drawdown can arise solely from lower market exposure. This study makes those distinctions explicit before judging the usefulness of neural models.',
'The main hypothesis is that a reliability-dependent forecast tilt adds value beyond a portfolio with the same uncertainty exposure and trading controls. A second hypothesis examines whether uncertainty-aware cash allocation moderates downside. A third asks whether turnover control preserves more value than increasing model complexity.',
'The distinctive project artifact combines causal neural forecasts, forecast abstention, a risk-matched counterfactual and a decision passport. The ingredients have established precedents, reviewed in Chapter 2. The project does not claim that LSTMs, attention, volatility targeting or empirical prediction intervals are themselves novel.'
],items=[table(['Question','Evidence'],[['Does alpha add value?','Paired matched-control return differences'],['Does the gate reduce risk?','Drawdown, beta, expected shortfall and cash'],['Is the system reproducible?','Dated lineage, source hashes and fixed seed'],['Can an analyst use it?','Historical review, cost stress and decision passport']])])
add('Audit of the inherited project',[
'The inherited dashboard generated random cumulative values and random heatmaps while displaying fixed portfolio returns, market quotations, confidence and model accuracy. Those numbers were not connected to a backtest. The replacement terminal reads dated result artifacts for every performance panel.',
'The inherited Transformer consisted of a dense layer. The rebuild uses learned temporal positions, four attention heads, a feed-forward encoder and an asset-return projection. The LSTM runs in the same PyTorch walk-forward pipeline.',
'Legacy evaluation and prediction CSV files contain price columns without dates. They cannot establish when a forecast was available. They remain archived but are excluded from headline results. The dated input archive is copied into this project with provenance hashes.',
'Legacy prediction normalization could produce negative or unintended exposures. It now validates finite inputs and returns a nonnegative budget. The new allocator uses an inverse-volatility prior with explicit desired-weight caps.'
],items=[table(['Inherited issue','Correction'],[['Random display values','Shared daily result ledger'],['Dense-only Transformer','Temporal self-attention encoder'],['Undated evaluation files','Dated inputs and annual model lineage'],['No cost reconciliation','Holdings drift, fees and cash accounting']])])
add('Literature and design position',[
'LSTM networks use gated memory to represent temporal dependence [1]. Attention models learn interactions between tokens [2]. Here each token is a daily vector of asset returns, and every token precedes the information cutoff. No language-model ability is implied.',
'Practical portfolio design includes transaction costs and current holdings [3]. This implementation is a transparent heuristic rather than a solution to the full multiperiod convex program. Partial adjustment and a no-trade band regularize turnover.',
'Covariance shrinkage improves numerical conditioning [4]. This experiment uses a fixed 70/30 blend with the covariance diagonal; it is not a fitted Ledoit-Wolf estimator. Work on calibration under changing distributions [5] motivates monitoring empirical uncertainty, but the implemented intervals do not inherit conformal guarantees.',
'The research position is narrow: compare forecasts with economically matched simple controls, measure the limits of predictive skill and expose those limits in an analyst-facing tool. A negative forecasting result is retained as evidence.'
],items=[table(['Component','Role'],[['LSTM [1]','Sequential daily-return prediction'],['Transformer [2]','Temporal cross-asset attention'],['Portfolio costs [3]','State, friction and turnover discipline'],['Shrinkage [4]','Ex ante variance stabilization'],['Calibration [5]','Motivation for empirical error monitoring']])])
add('Market archive and universe',[
f'The common archive contains {len(assets)} USD-listed equities: '+', '.join(assets)+'. Adjusted closes form daily simple returns. This avoids comparing nominal price units and provides a total-return proxy subject to vendor adjustment conventions.',
f'The source archive spans {facts["data_start"]} to {facts["data_end"]}. Files were copied from the dated extended market archive in the reference project into datasets/market. Each file has a recorded row count and SHA-256 digest. Prices are joined on a common calendar and rows with missing observations are removed.',
'Validation rejects duplicate dates and nonpositive prices. These checks do not establish corporate-action accuracy or prospective asset selection. Source hashes identify the snapshot rather than proving an immutable market truth.'
],figure='correlation',caption='Figure 1. Full-archive return correlations. Models use trailing covariance, not this descriptive full-sample matrix.')
add('Selection bias and scope of inference',[
'The universe is a fixed set of recognizable surviving large-cap companies, not a historical membership list. This creates selection and survivorship bias. The equal-weight benchmark shares the universe, but that does not eliminate bias in absolute performance.',
'All exposures are USD-listed equities. This resolves the mixed-market ambiguity of the undated legacy examples, but does not produce global or multi-asset diversification. Country and sector concentration remain material.',
'The common-calendar join removes missing observations. Production ingestion should distinguish holidays, stale quotes, suspensions and failed downloads. A complete panel can conceal operational differences.',
'The result supports a methodological comparison within this archive. It does not establish a population claim about all equities, live fund performance, institutional capacity or future returns.'
],items=[table(['Threat','Needed extension'],[['Surviving companies','Point-in-time universe and delistings'],['Revised adjusted prices','Versioned independent vendor audit'],['Single-country equities','Broader asset-class validation'],['No executable quotes','Raw next-open and spread simulation']])])
add('Decision clock and leakage controls',[
'Let r[t] denote the adjusted-close return ending at close t. Its feature window contains returns t-21 through t-2. The last feature is known a full session before the proxy fill at close t-1. The portfolio then earns r[t].',
'Annual fits use only targets from earlier years. Scaling is fitted on training windows and applied unchanged to the test year. The label is aligned with the actual return evaluated; the target never enters its own feature vector.',
'Reliability and interval calculations omit the most recent outcome that is unavailable at the signal cutoff. This is distinct from holdings valuation: pretrade holdings can be valued at the fill close while the predictive information is deliberately older.',
'An adjusted-close fill remains a research proxy. It is not an executable quote. A trading engine should use raw prices, next-open orders, actual spreads and separately reconciled corporate-action cash flows.'
],items=[table(['Time','Event'],[['Close t-2','Last feature observation'],['After t-2','Forecast and desired exposure'],['Close t-1','Proxy fill and turnover cost'],['Close t','Realized return and holdings drift'],['Later calibration','Use realized errors only']])])
add('Return features and target construction',[
'Each observation is a 20-session matrix of asset simple returns. Return inputs avoid the scale problem of forecasting nominal prices directly. Targets are daily asset returns aligned to the delayed decision clock.',
'StandardScaler uses training observations only. Flattened training windows estimate per-asset means and scales, and each window retains its temporal order. Targets are multiplied by 100 for fitting and converted back during inference.',
'Ridge receives the flattened sequence; the neural models receive the temporal tensor. All models share the information set and target. No news, future regime labels or macroeconomic revisions enter this experiment.',
'The restricted feature set makes attribution easier. Adding many features without timestamp controls expands researcher discretion. An extension must establish causal availability and retain unchanged simple controls.'
],items=[table(['Quantity','Definition'],[['Input','Samples × 20 sessions × '+str(len(assets))+' assets'],['Target','Samples × asset daily returns'],['Training units','100 × daily simple return'],['Output units','Daily simple return'],['Scaling','Training-only mean and standard deviation']])])
add('Annual walk-forward protocol',[
'The first test year is 2014. At each year boundary, models are rebuilt using up to 1,260 trailing targets from earlier years. The architecture and training recipe stay fixed. This is calendar walk-forward evaluation with a rolling five-year estimation window.',
'The recipe uses seed 42, twelve epochs, Adam learning rate 0.001, batch size 128, weight decay 0.01 and gradient clipping at 1.0. These choices permit CPU reproduction; they are not claimed to be optimal.',
'The 2014-2021 slice is development and 2022-2025 is a retrospective holdout. Both existed when the rebuild was designed. No sealed test, nested hyperparameter search or prospective validation is claimed. Ten seeds are compared separately in the luck audit.'
],items=[table(['Year','Train start','Train end','Rows'],[[r.test_year,r.train_start,r.train_end,r.train_rows] for r in lineage.itertuples()],font=8)])
add('LSTM forecasting model',[
'The LSTM reads the 20-session sequence and maintains a 24-dimensional recurrent state. A linear head maps the final state to one return per asset. The compact model can be refitted for every annual fold without a GPU.',
'Mean squared error on percentage-return targets is optimized with Adam. Gradient clipping limits update size. The model restarts from a fixed initialization seed at each annual boundary; no random train-test split is used.',
'The training objective does not maximize a backtest Sharpe ratio. Forecast quality and portfolio utility are evaluated separately. A plausible numerical forecast can still fail to provide a useful net trading signal.',
'A single architecture does not exhaust recurrent forecasting. Failure here is not proof that all financial machine learning is impossible. Near-zero error improvement over a zero forecast is also insufficient evidence of an investment edge.'
],items=[table(['Component','Specification'],[['Input','20-session standardized return sequence'],['Recurrent layer','One LSTM, hidden size 24'],['Head','Final state to asset-return vector'],['Objective','Mean squared error'],['Training','12 epochs, Adam and gradient clipping']])])
add('Temporal attention forecasting model',[
'The Transformer embeds each daily return vector into 24 dimensions. A learned positional tensor gives order to the twenty sessions. A single encoder uses four attention heads and a 48-dimensional feed-forward sublayer. The final temporal token projects to asset returns.',
'Attention only sees the historical input window. Bidirectional attention within that window is compatible with causal prediction because every token precedes the cutoff. No target or later price token is available.',
'The inherited block was just a dense projection. This architecture can learn interactions among historical sessions. A behavior test changes an early sequence token and checks that the final prediction changes.',
'Attention weights are not treated as causal explanations of investment performance. Allocation is explained through measured forecast skill, exposure and cost controls rather than a visually appealing attention map.'
],items=[table(['Component','Specification'],[['Embedding','Asset vector to 24 dimensions'],['Positions','Learned 1 × 20 × 24 tensor'],['Encoder','Four heads, feed-forward width 48'],['Output','Final token to daily asset returns'],['Dropout','Zero in this fixed experiment']])])
add('Ridge and zero-return controls',[
'Ridge regression is a cheaper, regularized forecasting comparator. It maps the same standardized lagged returns to the same targets with penalty 100. It receives a flattened input and uses the same annual training folds.',
'The zero-return forecast is a separate noise benchmark. Daily returns have low signal-to-noise ratios. A complex model can fit training variation while increasing held-out error relative to zero. The reliability gate explicitly checks this.',
'Ridge is also in the ensemble. Poor Ridge forecasts can degrade the combined prediction; averaging model names does not guarantee error diversification. Equal weighting, inverse volatility and momentum provide economic controls.',
'Ridge and neural portfolios share the inverse-volatility prior and bounded exponential tilt. This avoids comparing a model change with a completely different construction rule.'
],items=[table(['Model','Input','Refit'],[['Zero','No learned signal','None'],['Ridge','Flattened return window','Annual'],['LSTM','Sequential return window','Annual'],['Transformer','Attention over return window','Annual']])])
add('Ensemble and model disagreement',[
'The point ensemble averages Ridge, LSTM and Transformer forecasts. Equal model weights avoid another fitted stacking layer and make the rule reproducible. No model is weighted using its performance in the current test year.',
'Prediction errors become available only after the associated return is realized. Prior errors feed the rolling reliability score and empirical uncertainty widths. During initial calibration, reliability is zero and the error width is conservatively fixed.',
'The ensemble is not a probabilistic win model. It produces point forecasts. Interval width describes recent realized error and sign accuracy describes sign agreement. Neither is presented as the probability of a positive net trade.',
'The useful architectural property is the ability to reject a weak forecast. The portfolio retains an interpretable risk allocation backbone instead of requiring a machine-learning trade at every review.'
],items=[table(['Layer','Rule'],[['Point forecast','Arithmetic mean of three models'],['Error history','At most 252 previously realized sessions'],['Warm-up','At least 60 prior predictions'],['No measured skill','Suppress forecast tilt'],['Confidence display','Realized empirical coverage, not a fixed gauge']])])
add('Empirical prediction intervals',[
'For each asset, the trailing 80th percentile of absolute ensemble errors defines a symmetric interval width. The daily coverage diagnostic records the fraction of realized asset returns falling inside the corresponding intervals.',
'Calibration uses at most 252 prior sessions and excludes outcomes unavailable at the cutoff. Before sixty calibration observations exist, the width is fixed at a 3% daily return.',
'These are empirical intervals, not a theorem-backed adaptive conformal implementation. Dependence and changing volatility can undermine simple coverage interpretations. The terminal therefore displays observed coverage alongside nominal 80%.',
'Normalized interval width also influences total equity exposure. This is a risk heuristic. A coverage miss is a monitoring observation, not proof that a trade will lose or that cash is optimal.'
],figure='coverage',caption='Figure 2. Realized 63-session average cross-asset coverage versus the nominal 80% level.')
add('Reliability and forecast abstention',[
'Reliability is max(0, 1 - ensemble MSE / zero-forecast MSE), using only previously realized outcomes. Negative raw skill becomes zero. The forecast tilt increases only when the ensemble has smaller historical error than zero.',
'This is an abstention rule rather than a formal significance test. A positive skill estimate can still be noise or fail after trading costs. At zero reliability, the risky allocation returns to its inverse-volatility prior.',
f'Average reliability is {diag.reliability.mean():.6f} and the observed maximum is {diag.reliability.max():.6f}. The tilt is suppressed on most dates. This explains why the gate and matched inverse-volatility control produce nearly the same result.',
'The finding is not strong neural alpha. It is a system recognizing weak evidence and limiting its influence. Extensions should demonstrate repeatable skill against both the noise baseline and economic controls.'
],figure='gate',caption='Figure 3. Reliability and uncertainty exposure multiplier across the recorded evaluation.')
add('Portfolio construction and constraints',[
'The starting score is inverse trailing asset volatility. A bounded exponential of forecast return divided by volatility tilts that score. In the gated portfolio, realized reliability multiplies the tilt. Standalone model portfolios use full conviction for comparison.',
'A water-filling normalization caps each desired risky weight at 20%. The uncertainty multiplier then scales total risky exposure and leaves cash. The rule is long-only and unlevered. It is not an exact maximum-Sharpe or mean-CVaR optimizer.',
'The uncertainty multiplier is 0.25 + 0.75 / (1 + mean(error width / asset volatility)). Larger normalized errors reduce equity exposure. A desired volatility ceiling can reduce it further. Cash earns zero.',
'Desired weights blend with current holdings. Market drift and partial adjustment can exceed a desired asset cap between reviews. The 20% cap applies to fresh desired risky allocations, not an always-binding daily hard limit.'
],items=[table(['Stage','Rule'],[['Prior','Inverse trailing volatility'],['Tilt','exp(clip(reliability × forecast / volatility, -2, 2))'],['Desired budget','Long-only and 20% risky weight cap'],['Exposure','Uncertainty multiplier and desired volatility ceiling'],['Trading','21 sessions; 50% adjustment; 3% L1 deadband']])])
add('Volatility and tail-risk controls',[
'Ex ante variance uses trailing covariance blended 70/30 with its diagonal. A desired 12% annual volatility ceiling scales the risky portfolio down and never leverages upward. The ceiling acts before partial adjustment, so realized volatility is not guaranteed to stay below 12%.',
'Cash and delayed adjustment make the policy path dependent. A sudden shock can raise risk before the next review. The report measures realized volatility, drawdown, equity beta and expected shortfall rather than treating a target as an achieved result.',
'Expected shortfall is the mean daily return below the empirical fifth percentile. It is descriptive, not a forecast of worst possible loss. The passport adds hypothetical gap shocks to make concentration reviewable.',
'Production use would require hard limits, liquidity checks, sector aggregation, stale-data stops and broker reconciliation. This historical engine does not implement those operational controls.'
],figure='drawdown',caption='Figure 4. Drawdowns are assessed together with equity exposure and capital participation.')
add('Trading friction and no-trade logic',[
'Portfolios rebalance every 21 evaluation sessions. Holdings drift between reviews. The gated and volatility-controlled portfolios blend desired allocations halfway with pretrade holdings; an L1 distance below 3% suppresses a trade.',
'The base fee is ten basis points per unit of absolute traded weight. Both buys and sells contribute. L1 turnover is not divided by two. The convention is explicit so the cost can be reconciled against the ledger.',
'A fixed-point budget update finances fees from cash and slightly scales fully invested desired positions. This avoids implicit borrowing to pay costs. Net return is gross weighted asset return minus the cost fraction of starting NAV.',
'Cost stresses hold the measured holdings path fixed. They do not rerun decisions or model market impact. A capacity study would require spreads, volume, participation constraints and capital-dependent slippage.'
],figure='costs',caption='Figure 5. Static-path net CAGR sensitivity to proportional one-way trading costs.')
add('Self-financing accounting',[
'Let u denote drifted pretrade holdings and w denote posttrade risky weights as fractions of starting NAV. Turnover is the sum of absolute differences between w and u. Cost is the fee coefficient times turnover. Gross return is w dotted with realized asset returns.',
'Net return equals gross minus cost. Next-period risky weights equal w times one plus the asset return, divided by one plus the net portfolio return. Cash is the remaining budget. This accounts for market drift and fees.',
'The ledger records date, strategy, gross, net, turnover, cost and cash. The gate history adds individual weights. Checks require net equals gross minus cost, weights plus cash plus paid costs sum to starting NAV, and no unintended negative cash.',
'This is research accounting, not a broker fill ledger. Adjusted returns absorb vendor dividend and split conventions rather than separately logging physical corporate-action cash flows.'
],items=[table(['Quantity','Identity'],[['Turnover','sum abs(posttrade - pretrade weight)'],['Cost','0.001 × turnover'],['Gross','sum weight × asset return'],['Net','gross - cost'],['Next risky weight','weight × (1 + asset return) / (1 + net)'],['Budget','risky weights + cash + paid cost = 1']])])
add('Benchmarks and counterfactuals',[
'Equal weighting is a demanding comparator in a rising stock archive. Inverse volatility asks whether risk allocation alone explains the result. Momentum uses historical returns without neural training. Ridge, LSTM and Transformer isolate individual forecasts under a common allocation rule.',
'The ensemble averages the three predictions. The uncertainty gate adds reliability, cash, volatility control and turnover regularization. Comparing it only with full equity exposure would conflate prediction with risk reduction.',
'The gate-matched inverse-volatility control applies the same uncertainty exposure, risk target, partial adjustment and deadband without any forecast tilt. Its return difference from the gate is the appropriate incremental forecast comparison.',
'Two ablations remove costs or the desired volatility ceiling. A volatility-targeted inverse portfolio removes uncertainty-based cash reduction. These are specified controls rather than a search from which the most attractive result is declared the winner.'
],items=[table(['Control','Question'],[['Equal weight','Does the whole policy beat simple participation?'],['Inverse volatility','Does risk allocation explain performance?'],['Gate matched inverse','Does the forecast add value with matched controls?'],['Gate no costs','How much friction does the path incur?'],['Gate no vol target','What does the risk ceiling contribute?'],['Vol target inverse','What does uncertainty exposure add?']])])
add('Full out-of-sample results',[
f'The primary gate returns {pct(gate.cagr)} annually at {pct(gate.volatility)} volatility, with Sharpe {gate.sharpe:.3f}. Equal weighting returns {pct(eq.cagr)} with Sharpe {eq.sharpe:.3f}. The gate does not outperform on return or Sharpe in this archive.',
f'Gate maximum drawdown is {pct(gate.max_drawdown)}, against {pct(eq.max_drawdown)} for equal weighting. This is downside moderation with substantial cash. Matched controls attribute nearly all behavior to the allocation policy.',
'CAGR compounds net returns using 252 sessions per year. Volatility uses sample daily standard deviation. Sharpe assumes zero risk-free return, consistent with zero cash yield. Drawdown includes capital before the first return.'
],items=[result_table()],section='Measured research results')
add('Retrospective holdout results',[
'The 2022-2025 slice applies the fixed recipe to the final four archive years. It is retrospective because those observations existed when the rebuild was designed. Annual models continue to use only prior-year targets.',
'This checks behavior across a later time interval, not a sealed investment test. Differences can reflect exposure, sector composition and a small number of market episodes.',
'Prospective claims require a frozen specification, recorded start date, archived incoming data and untouched forward evaluation. There are no live brokerage returns or future observations in this study.'
],items=[result_table('Retrospective holdout')],section='Measured research results')
add('Forecasting results and noise baseline',[
'RMSE is measured in daily return units across test dates and assets. Directional accuracy measures forecast and outcome sign agreement. It does not measure net trade profitability.',
'The zero forecast is competitive. LSTM error is near that baseline, while the ensemble does not demonstrate enough stable improvement to activate meaningful alpha conviction.',
'An unshrunk forecast can produce turnover and a convincing visual narrative without improving a decision. The reliability layer makes weak evidence visible and limits its economic weight.',
'The findings apply to these compact architectures, features and training choices. They do not reject every financial prediction model, nor imply that a larger model would fix the problem.'
],items=[table(['Model','Daily RMSE','Sign agreement'],[[r.model,f'{r.rmse:.6f}','Not defined' if pd.isna(r.directional_accuracy) else pct(r.directional_accuracy)] for r in fm.itertuples()])],section='Measured research results')
add('Ablation of allocation controls',[
'The no-cost variant isolates fee drag, while the no-volatility variant separates risk targeting from uncertainty exposure. The matched inverse control removes only the forecast tilt.',
'The near equality of the gate and matched control is the central attribution finding. Lower drawdown cannot be credited to neural intelligence when reduced equity participation explains it.',
'Risk control can reduce loss and also reduce participation in a recovery. Partial adjustment makes both effects persistent. No variant is declared optimal from this retrospective table.'
],items=[result_table(names=['Uncertainty gate','Gate matched inverse','Gate no costs','Gate no vol target','Vol target inverse'])],figure='frontier',caption='Figure 6. Realized return and risk combinations, not an optimized efficient frontier.',section='Measured research results')
add('Exposure and downside attribution',[
'Equal weighting is the internal equity factor. Beta is covariance with that portfolio divided by its variance. It is not an S&P 500 beta or a market-neutral alpha regression.',
'Average cash quantifies participation. Historical expected shortfall summarizes the worst empirical five percent of daily outcomes. These help distinguish a better forecast from less equity risk.',
'The gate behaves as a defensive equity allocation. That can serve an investor who values downside moderation, but an appropriately scaled simple comparator is needed before attributing value to neural forecasts.'
],items=[table(['Portfolio','Equity beta','Mean cash','Daily ES 95%'],[[r.strategy,f'{r.beta_equal_weight:.3f}',pct(r.mean_cash),pct(r.daily_expected_shortfall_95)] for r in risk.itertuples()])],section='Measured research results')
add('Paired block bootstrap evidence',[
'The analysis resamples paired return differences in contiguous 21-session blocks, using 2,000 replicates and seed 42. Synthetic samples retain the original series length. The statistic is annualized arithmetic mean daily return difference.',
'This is descriptive uncertainty under a moving-block procedure. It does not correct for unrecorded experimentation, test the entire model-development process or guarantee a future effect. Other block lengths can change the interval.',
'The gate-matched interval is the relevant alpha comparison. Its magnitude is tiny and it spans zero. Differences against fully invested controls mostly reflect lower equity participation.'
],items=[table(['Control','Annual mean difference','Lower 95%','Upper 95%'],[[r.control,pct(r.annual_mean_difference),f'{r.ci_lower:.6%}',f'{r.ci_upper:.6%}'] for r in boot.itertuples()])],section='Measured research results')
add('Cost stress and hypothetical shocks',[
'The risk workspace permits cost stresses from zero to 100 basis points while holding historical positions fixed. It answers what the measured path would cost at another coefficient, not how decisions would adapt.',
'The passport includes a common 10% equity gap, a 20% technology shock with 5% losses elsewhere, and a 25% energy shock with 3% losses elsewhere. Cash is unchanged. These are scenarios, not forecasts or probabilities.',
'Scenario losses are current weights times assumed asset shocks. They exclude market-impact feedback, intraday liquidity failure and nonlinear instruments. The arithmetic is intended to be reviewable.'
],items=[table(['Latest historical scenario','NAV effect'],[[k,pct(v)] for k,v in json.loads((R/'decision_passport.json').read_text())['hypothetical_stress_pnl'].items()])],figure='costs',caption='Figure 7. Fixed-path trading cost stress.',section='Measured research results')
add('Calendar and regime interpretation',[
'Calendar-year results ensure that full-period CAGR is not the only evidence. The annual appendix shows each year, every strategy return, the primary capital paths and the training window.',
'Years are descriptive partitions, not inferred market regimes. The engine does not fit a hidden Markov model or use future regime labels. Volatility and uncertainty can change within a year.',
'The 2020 shock and subsequent recovery illustrate why a desired risk ceiling does not fix realized outcomes. A policy may reduce exposure after volatility rises and then miss part of the recovery. The tradeoff belongs in the path evidence.'
],figure='annual',caption='Figure 8. Calendar-year net returns for the main strategies.',section='Measured research results')
add('Software architecture and reproducibility',[
'The engine writes dated prices, model checkpoints, forecasts, lineage, daily ledgers, weights and summary metrics. Separate analysis, passport, dashboard and document scripts consume that evidence.',
'The market snapshot is local. Reproduction does not require credentials, a live API or the sibling reference repository. Supplying another source directory changes the experiment and source manifest.',
'CPU training uses two threads and fixed initialization. Exact numerical identity across operating systems and numerical libraries is not guaranteed. The run environment is recorded for auditability.',
'Tests cover budgets, caps, accounting, feature alignment, sequence dependence and train/test chronology. Streamlit checks exercise every workspace. PDF verification checks counts and rendered pages.'
],items=[table(['Path','Responsibility'],[['research/engine.py','Causal fitting, allocation and accounting'],['scripts/analyze_results.py','Charts, controls and bootstrap'],['scripts/build_passport.py','Decision evidence and shocks'],['dashboards/app.py','Interactive historical review'],['scripts/build_btp2.py','Measured report and presentation'],['tests/','Behavior and artifact invariants']])])
add('Analyst workflow and decision passport',[
'The allocation desk reviews any recorded session. The analyst inspects weights, cash and illustrative dollar notionals for a selected NAV. These are historical portfolio reviews, not current recommendations or broker orders.',
'The JSON passport records snapshot date, information cutoff, model fit end, reliability, exposure, holdings, shocks and supporting file hashes. It also records the absence of prospective validation and timestamp-verified sentiment.',
'A committee can distinguish a model signal from policy risk management. Zero reliability explains a defensive position as an inverse-volatility prior with reduced exposure, not a high-confidence neural trade.',
'Institutional use needs independent data reconciliation, point-in-time selection, raw-price orders, liquidity and tax modeling, immutable run packaging, broader robustness and forward observation. The present role is transparent research and portfolio review.'
],items=[table(['Workspace','Review purpose'],[['Overview','Compare performance and simple benchmarks'],['Allocation desk','Inspect historical positions and cash'],['Model laboratory','Assess forecast quality and lineage'],['Risk and costs','Stress friction and downside'],['Research evidence','Review attribution and claim limits'],['Documents','Export BTP II artifacts']])])
add('Limitations and next experiments',[
'The principal limitation is that useful neural alpha is not established. The reliability score rarely supports a material tilt and the matched simple portfolio is nearly identical. This negative result should be preserved rather than hidden.',
'Data limitations include surviving-universe selection, one country, revised adjusted prices and no executable quotes. Legacy news is excluded because an investable publication/ingestion timeline has not been established. FinBERT is not an active source of measured returns.',
'Model limits include a fixed compact specification, daily targets, a heuristic allocator and empirical intervals without conditional guarantees. This does not establish model-class superiority or impossibility.',
'Next experiments should be registered before new results: a point-in-time universe, raw next-open fills, a static matched equity/cash baseline, timestamped sentiment and a frozen prospective paper portfolio.'
],items=[table(['Priority','Experiment','Evidence required'],[['1','Real fills and point-in-time data','Economics survive realistic timing'],['2','Seeds and windows','Skill is stable across specifications'],['3','Timestamped sentiment','Matched net incremental value'],['4','Frozen forward record','Independent prospective evidence']])])
add('Conclusion',[
'The rebuild replaces disconnected predictions and simulated dashboard numbers with a reproducible research system. It implements actual sequence models, a causal clock, explicit costs, holdings drift and a common evidence source for app and documents.',
f'The defensive gate realizes {pct(gate.cagr)} CAGR and {pct(gate.max_drawdown)} maximum drawdown, versus {pct(eq.cagr)} and {pct(eq.max_drawdown)} for equal weighting. Lower downside accompanies lower participation; it is not proof of alpha.',
'The risk-matched comparison is the most consequential finding. Forecast reliability is weak, and an inverse-volatility control reproduces nearly the same performance. A useful decision system can abstain and explain why.',
'The distinctive contribution is a research-to-decision chain: test forecasts against noise, compare their economics against matched controls, and export a traceable decision passport. The next step is prospective validation, not a stronger backtest claim.'
],figure='equity',caption='Figure 9. Capital growth illustrates the opportunity cost as well as the benefit of defensive exposure.')
add('References and research provenance',[
'[1] Hochreiter, S. and Schmidhuber, J. (1997). Long Short-Term Memory. Neural Computation, 9(8), 1735-1780. Author archive: https://www.bioinf.jku.at/publications/older.html',
'[2] Vaswani, A. et al. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems. https://arxiv.org/abs/1706.03762',
'[3] Boyd, S. et al. (2017). Multi-Period Trading via Convex Optimization. Foundations and Trends in Optimization, 3(1), 1-76. https://web.stanford.edu/~boyd/papers/cvx_portfolio.html',
'[4] Ledoit, O. and Wolf, M. (2004). A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices. Journal of Multivariate Analysis, 88(2), 365-411. https://www.ledoit.net/Well-conditioned2004.pdf',
'[5] Gibbs, I. and Candes, E. (2021). Adaptive Conformal Inference Under Distribution Shift. Advances in Neural Information Processing Systems. https://arxiv.org/abs/2106.00170',
'Data provenance: the dated input snapshot was copied from the local reference extended archive. Row counts and SHA-256 digests appear in results/facts.json. Vendor corporate-action accuracy has not been independently verified.',
'The BTP I reference informs visual style only. All reported performance and charts are rebuilt inside the allocation project. No reference-project investment result is reused as allocation evidence.',
'Academic details follow the supplied cover: Rai Krishna, 23CH3FP03; Chemical Engineering, IIT Kharagpur; supervisor Prof. Abhijeet Chandra, Vinod Gupta School of Management. Prepared for Spring Semester 2026-27. No signature or institutional certification is represented.'
],section='References')
