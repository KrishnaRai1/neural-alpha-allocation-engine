# Plan for the 2026 test

Written before any 2026 price was downloaded.

- **Question:** does the frozen profit engine with trust meter earn more in 2026 than an equal split of the same 11 stocks?
- **Main number:** return from the first to the last available 2026 session, after 0.10% cost per trade, average of all 21 start days.
- **Comparison:** equal split, same dates, same costs. Also reported: number of start days won, worst fall inside 2026, Sharpe ratio.
- **Secondary, for information only:** profit engine without trust meter, 21-day models, no predictions, main policy.
- **Models:** same recipe. The 2026 models train only on rows whose outcomes were complete before the first 2026 session. Seeds 42, 1-9 averaged.
- **Settings:** unchanged. Tracking 0.1, trust look-back 504 sessions, 20% stock cap, 40% sector cap, rebalance every 21 sessions.
- **Portfolios** continue from the archive (2014 onward); only their 2026 part is scored.
- **One run.** Whatever comes out is reported. No setting is changed afterwards.
- **Limits known in advance:** one year cannot prove skill, the 21 start days share one market, and the 11 stocks were chosen in hindsight.
