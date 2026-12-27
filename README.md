# Neural Alpha Allocation Engine

BTP II research and portfolio-review terminal for IIT Kharagpur, Spring Semester 2026–27.

The project connects causal neural forecasts to a constrained rebalance decision. An analyst can change a mandate, inspect proposed trades and risk contributions, compare stress losses, and export a dated decision certificate. A matched replay tests whether forecast-driven positions justify their risk and costs.

## Live dashboard

https://neural-alpha-allocation-engine-jussebnez5xff9tmpj2q9b.streamlit.app

## Start the terminal

```powershell
python -m pip install -r requirements.txt
python -m streamlit run dashboards/app.py
```

Saved research artifacts let the app run without training or downloading data. The archive ends on 2025-12-30. This is a historical research tool with hypothetical proposals, not a live broker connection.

## What is new: the conviction–friction audit

Every forecast must clear an **alpha hurdle** `h = 12c + κq` (trading cost plus uncertainty charge) before it can justify a trade; the **conviction ratio** `CR = |active μ| / h` measures how far it clears. The audit found that larger forecasts were *not* more reliable (highest-conviction bucket has the lowest hit rate; high-minus-low 95% block interval is below zero). A **conviction-gated policy** that trades only forecasts with CR ≥ 1 earns 10.98% net CAGR (Sharpe 0.90) at 7.8× turnover, versus 10.57% / 8.03× for the base robust policy. This is one retrospective run and does not establish alpha. Code: `optimization/hurdle.py`, `scripts/novelty_research.py`, `dashboards/conviction.py`.

## Luck check, trust meter and profit engine

One backtest can look good by accident, so every policy is replayed on all 21 possible rebalance start days and with ten neural seeds. Open **Luck & Profit** in the terminal.

| Average of 21 start days, 2014–2025, after costs | Return a year | Worst fall |
|---|---:|---:|
| Profit engine + trust meter | 19.81% | -36.9% |
| Equal split | 17.15% | -30.6% |
| No predictions (risk-only control) | 11.51% | -26.9% |
| Robust allocation, κ=0.5 | 8.98% | -31.0% |

- The published 10.57% for the robust base came from a favourable start day.
- Raising κ from 0 to 1 cut trading on all 21 start days, by 38% to 47%.
- The daily forecasts did not add return: the base policy beat the control on 1 of 21 start days.
- **The profit engine's lead is not proven.** Its settings were chosen on 2014–2021. On 2022–2025 it earned 14.11% a year against 17.69% for an equal split, and the trust meter was added after those years had been seen. The 95% interval for its full-period lead is [-1.56%, +7.07%].
- **Locked test on 2026:** the plan, code and settings were fixed before any 2026 price was downloaded, and the test ran once (2 January to 24 December). The profit engine made 11.16% against 19.63% for the equal split and was ahead on 1 of 21 start days. Its earlier lead did not continue. Plan and results: `results/test_2026/`.

Code: `research/luck_engine.py`, `research/growth.py`, `optimization/growth_allocator.py`, `dashboards/luck_lab.py`. A light stand-alone screen opens with `python scripts/open_luck_detector.py`.

## Decision workbench

- Recompute allocations under asset, sector and estimated-volatility limits.
- Change uncertainty restraint, transaction costs, current portfolio and illustrative NAV.
- Inspect current/proposed weights, dollar trades, estimated fees and residual cash.
- Compare sector exposures, variance contributions and equity/sector shocks.
- Explain the optimization through risk, reference tracking, forecast reward, uncertainty and cost terms.
- Export a proposed-trade CSV and a certificate containing information cutoff, proxy-fill date, mandate and solver feasibility.

The overview adds net wealth, drawdowns, calendar-return heatmaps, risk-return comparisons and rolling volatility. Model diagnostics, research ablations, architecture inspection and document downloads complete seven workspaces (Overview, Allocation desk, Conviction lab, Luck & Profit, Mathematics, Models & architecture, Evidence & risk).

## Research design and measured result

Eleven fixed US equities, 2010–2025 prices and 3,017 OOS sessions. Ridge, a 24-state LSTM and a four-head Transformer train annually on matured labels with training-only scaling. Features end at t−2, proxy fills occur at t−1, and realized return t updates NAV and drifted holdings.

The robust objective combines variance, reference tracking, expected active return, box-set uncertainty and proportional trading costs. It enforces 20% per asset, 40% per sector, a 98% invested ceiling and a 12% estimated-volatility ceiling at each review. The solver rejects failed or infeasible solutions. The uncertainty radius is heuristic, not a confidence guarantee.

| Retrospective policy | Net CAGR | Max drawdown | Annual traded NAV |
|---|---:|---:|---:|
| Robust allocation, κ=0.5 | 10.57% | -21.88% | 8.03× |
| No uncertainty, κ=0 | 10.75% | -20.60% | 9.32× |
| High uncertainty, κ=1 | 10.67% | -18.24% | 5.81× |
| Matched risk-only control | 11.40% | -26.92% | 0.58× |
| Robust allocation, 50 bp | 7.94% | -21.55% | 6.72× |

Stronger uncertainty restraint reduces turnover by 37.7% relative to no restraint in this archive. The base neural policy does not establish incremental alpha: paired 21-session block inference gives an annual mean active-return interval of [-3.54%, +1.89%] against the matched control. Estimated volatility limits do not guarantee realized volatility.

The contribution is the implemented decision-and-evidence workflow and its empirical decomposition. Robust optimization, neural sequence models and cost regularization have established precedents. The selected surviving-stock universe, retrospective design and adjusted-close fills limit generalization.

## Reproduce

```powershell
python research/engine.py
python scripts/analyze_results.py
python scripts/build_passport.py
python scripts/equation_assets.py
python scripts/run_robust_research.py
python scripts/novelty_research.py
python scripts/novelty_figures.py
python scripts/visuals_v2.py
python scripts/sensitivity.py
python scripts/luck_research.py      # 21 start days, seeds, trust meter, profit engine
python scripts/test_2026.py --run    # locked 2026 test; refuses to run twice
python scripts/luck_figures.py
python scripts/build_report_tex.py   # LaTeX report (BTP I template)
python scripts/build_deck.py         # 17-slide deck
python -m pytest -q
python scripts/smoke_dashboard.py
python scripts/verify_pdfs.py
```

Source data defaults to `datasets/market`; use `--source PATH` with the engine for another archive. `run_robust_research.py` reuses dated forecasts and reoptimizes all five policies, including the higher-cost case. `analyze_results.py` includes a separate static-path cost sensitivity for the original gate experiment.

## Deliverables and source map

- `docs/Krishna_Rai_BTP2_Presentation.pdf`: 17-slide presentation in the BTP I style, with speaker notes.
- `docs/Krishna_Rai_BTP2_Presentation.pptx`: editable text/shapes, with embedded research figures.
- `docs/Krishna_Rai_BTP2_Report.pdf`: 52-page LaTeX report using the BTP I template (source in report_latex/) with architecture, equations, results and annual audit.
- `docs/Krishna_Rai_BTP2_Presentation_Simple.pptx`: 23-slide presentation in simple words, with the luck, profit and 2026 results.
- `optimization/robust_allocator.py`: constrained allocation and decision decomposition.
- `dashboards/workbench.py`: interactive proposal and architecture inspector.
- `results/robust_ledger.csv`, `robust_weights.csv`, `robust_decisions.csv`: policy accounting and review records.
- `results/robust_evidence.json`: fixed settings and paired inference.
- `results/lineage.csv`, `facts.json`: training chronology and archive provenance.

Academic identity and supervisor details follow the supplied BTP I reference. No certification or signature is represented. The old undated project material remains separate from the dated research evidence.
