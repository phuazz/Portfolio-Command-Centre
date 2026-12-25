# Drawdown and process review, 25 December 2026

Working files for `../2026-12-25_drawdown-and-process-review.docx`. Descriptive and exploratory; nothing was pre-registered.

- `results/engine_dump.json`: daily book, quantities, closes, FX, equity curve, benchmarks and risk model, exported from the dashboard's own engine (template at origin/main 7d4d30a, bake of 25 December 2026).
- `a1.py` returns and contribution; `a2.py` fills, realised results, concentration; `a3.py` sleeves, round trips, sale clusters; `a4.py` 30-session follow-through and volatility-scaled tickets; `a5.py` entry state, number of overseas lines (its ladder section is superseded by `ladder.py`: USD/SGD history was missing and trades filled at the signal close); `a6.py` sleeve combinations.
- `a7.py` follow-up entry measures, waiting periods, placebo dates and the 60-session beta series; `a8.py` cutting late at -14.6%; `a9.py` delaying the cut on the published crowd-sentiment series; `a10.py` what raised beta between September and October; `a14.py` cutting on the book and buying back on the index, for `PREREG_drawdown-rule.md`. Its 8.66% for re-entry on the book replaces the 8.44% in `results/a8.txt`, which annualised on 252 sessions instead of calendar years.
- `base.py` puts SNDK.US and 2525.HK back on pre-split terms. Both split 8:1 after they were sold.
- `ladder.py`: drawdown ladder on the 50/50 STI / S&P 500 in SGD, 2008 to 2026. Its printed "bad" list is diagnostic only; those are real sessions and are kept.
- `results/*.txt`: the output of each script.

To rerun, place `engine_dump.json` beside the scripts as `dump.json`, the live `docs/data` files under `pcc/data/`, `decisions.json` under `pcc/`, and the Yahoo chart JSON for ES3.SI, SPY and SGD=X under `yf/`.
