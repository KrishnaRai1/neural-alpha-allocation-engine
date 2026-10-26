# Research contribution and evidence

The project develops a reference-relative robust allocation workflow for neural forecasts. The optimizer charges for uncertainty in active positions and for trades from drifted holdings, while enforcing asset, sector, budget and estimated-volatility constraints. A dated certificate makes the proposed decision inspectable.

The distinctive implementation connects the causal forecast clock, uncertainty penalty, feasible-anchor objective comparison, matched policy replay and analyst-facing decision certificate. These connections are implemented and tested. The underlying robust optimization and neural architectures have established precedents; no new theorem or global methodological priority is asserted.

Five frozen retrospective experiments quantify the effect of uncertainty and costs. Increasing κ from zero to one reduces annual turnover from 9.32 to 5.81 times NAV (37.7%) and maximum drawdown from 20.60% to 18.24%. The base policy earns 10.57% CAGR, compared with 11.40% for the matched risk-only optimizer. Paired block inference spans zero, so incremental neural alpha is unproven.

Industry relevance lies in mandate testing, proposed-trade review, cost-aware reoptimization, sector and variance attribution, scenario comparison and reproducible decision exports. Live execution, liquidity capacity and point-in-time investment-universe support are not implemented.

Evidence: results/robust_summary.csv, results/robust_evidence.json and results/robust_decisions.csv. Full methods and references are in the BTP II report.
