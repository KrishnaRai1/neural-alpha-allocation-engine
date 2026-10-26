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

The contribution is the implemented decision-and-evidence workflow and its empirical decomposition. Robust optimization, neural sequence models and cost regularization have established precedents. The selected surviving-stock universe, retrospective design, single seed and adjusted-close fills limit generalization.

