# 2026 year record

**Status: provisional**, saved Friday 1 January 2027. Prices are from the dashboard build of 1 January 2027, 09:47 Singapore time. Many 31 December closes were not yet marked final by Yahoo. To finalise, run `node scripts/year_record.mjs 2026 final` once they are, and update the figures below.

All figures are in SGD, for the whole book on the dashboard (brokerage and CDP). Bonds are excluded from returns.

## Result

| | Book | 50/50 STI and S&P 500 |
|---|---|---|
| Return for 2026 (time-weighted, equities plus cash) | +4.05% | +8.63% |
| January to May | +16.5% | +9.9% |
| From the book's peak on 7 September to 31 December | -14.8% | -9.2% |
| Worst fall from a peak | -17.1% (15 December) | -13.1% (16 December) |

- **Profit:** S$30,918, or 3.28% on the average capital in use. This is the headline "YTD P&L". It differs from 4.05% because it gives more weight to periods when more money was invested.
- **Sold and held:** parts sold in the year lost S$6,951 in total. Parts still held gained S$37,869. Both are measured from the start of 2026 or the purchase date if later.
- **Winners and losers:** 44 names made S$142,383 and 60 lost S$111,465.
- **Year end:** total S$1,326,399, of which equities and funds S$800,945, cash S$265,114 and bonds S$260,340. Dashboard cash excludes dividends and fees, so it differs from the bank's balance.

| Month | Book % | 50/50 % | | Month | Book % | 50/50 % |
|---|---|---|---|---|---|---|
| Jan | 3.80 | 2.18 | | Jul | -0.04 | 4.29 |
| Feb | 1.68 | 0.83 | | Aug | 4.19 | 2.60 |
| Mar | -3.64 | -3.62 | | Sep | -0.74 | -0.23 |
| Apr | 7.59 | 6.18 | | Oct | -6.94 | -3.02 |
| May | 6.43 | 4.22 | | Nov | -5.80 | -4.96 |
| Jun | -0.45 | 1.43 | | Dec | -0.98 | -0.94 |

## What drove it

| Largest gains by theme | SGD | Points | | Largest losses by theme | SGD | Points |
|---|---|---|---|---|---|---|
| US Semis | 37,314 | 3.96 | | US Tech | -12,947 | -1.37 |
| SG Broad Market | 18,199 | 1.93 | | China Tech | -10,024 | -1.06 |
| Biotech | 10,799 | 1.15 | | Copper/Commodities | -9,678 | -1.03 |
| SG Banks | 9,161 | 0.97 | | China Travel | -7,208 | -0.76 |
| Telecom Infra | 7,943 | 0.84 | | Precious Metals | -6,410 | -0.68 |

Without US Semis, the year would have been a small loss. Currency added S$3,424.

## Decisions

- **Trades:** 212 (103 buys, 109 sells) in 91 names. 64 carry a written reason; the field began on 19 September.
- **Cooling-off rule:** in force from 5 October. All 53 trades since then are linked to a logged decision, with 3 overrides. Most were logged after the trade, so the log does not yet show that the rule changed behaviour.
- **Drawdown rule:** the book first closed 8% below its peak on 22 October. The rule was written on 26 December, and the cut to 75.25% equities was completed on 30 December. No net buying until the index closes within 3% of its peak.

## Lessons

1. **Most of the shortfall came in June, July and October.** The index gained 5.8% over June and July while the book lost 0.5%. In October the book lost more than twice as much as the index.
2. **The book had no limit when the fall began.** The cut came more than two months after the level the rule now uses.
3. **Trade timing was poor.** The October study found that fills tended to follow a three-session move in the same direction (`../2026-10-03_fill-timing_adverse-placement.docx`).

These describe one year. They do not show that the new rules will work.

**Questions for the end of 2027**
- Did the drawdown rule help, compared with the 24 December 2026 holdings left untouched? The first review is at re-entry or on Monday 28 June 2027.
- Were decisions logged before the trade, and did purchases after a wait get better prices?
- Did the book keep up with the index in rising months?

## Limits

- **Corrected on 1 January 2027:** Keppel (BN4) and Seatrium (5E2) had no starting price, so their losses of S$4,740 and S$5,174 showed as zero and profit read S$40,665. Their 31 December 2025 closes (10.35 and 2.16) match on Yahoo and TradingView. The 4.05% return was not affected.
- **Dividends** on holdings that were fully sold are not in the profit or theme figures.
- **Share splits:** SNDK.US and 2525.HK both split 8:1 after they were sold. Their prices in the daily series are on the new basis and their quantities on the old one, which slightly affects the book's daily returns.
- **Index:** measured with Singapore-listed funds (ES3 and S27). S27 trades thinly, so its daily closes can lag New York.
- **Names still held** are measured from the first close of 2026, and sold names from the last close of 2025.

## Files

- `2026_year-record.json`: results, every holding and theme, year-end positions, closing prices and exchange rates. `lastBars` marks each close that is not final.
- `2026_daily.csv`: daily value, return, fall from peak, beta and indices.
- `2026_adjusted-closes.csv`: daily dividend-adjusted closes for every name held in the year.
- Trades and decisions stay in `trades.json` and `decisions.json`. The JSON file records the code version used.
