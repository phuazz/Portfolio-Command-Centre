# Drawdown rule: one cut to 75% equities at 8% below the peak

**Written:** Saturday 2026-12-26, before the first trade under it (weekdays checked with Python `datetime`). **Context:** Personal. **Status:** agreed by the owner on 2026-12-25 and 2026-12-26; in force from the commit of this file. Pushed to the public repository after the last sale, by owner decision. **Evidence:** `reviews/2026-12-25_drawdown-and-process-review.docx`, all of it on history already seen.

## 1. The rule

| Item | Definition |
|---|---|
| Book | Equities plus cash. Bonds are excluded. |
| Peak | The highest close of the Performance curve. Currently Monday 7 September 2026. |
| Trigger | The curve closes 8% or more below the peak. |
| Action | Sell until equities are 75% of equities plus cash, using the balances on the Positions tab. |
| Sentiment delay | No cut while the 21-day average on the owner's public crowd-sentiment page is below 30. No time limit. If the book is still 8% or more below the peak when the average is back at 30 or above, the cut goes ahead. |
| While cut | No net buying. A purchase needs a sale of at least the same size. |
| Re-entry | The 50/50 STI and S&P 500 index in SGD (the dashboard's benchmark) closes within 3% of its own peak. The 75% limit then ends. |
| After re-entry | The book's peak is reset to its close on the re-entry day. Without this, a book still 8% below its old peak would be cut again at once. |

There is no second step at a deeper fall. The sentiment source is the public page only. NDR readings do not count, because the two can differ widely.

The owner confirmed index re-entry, no net buying, the ENR.DE end point and the reset of the book's peak at re-entry on 2026-12-26. The use of actual cash balances is a working definition added in this file.

## 2. This application

- The book first closed 8% below its peak on Thursday 22 October 2026. The sentiment average was 46.9, so the delay would not have applied.
- On Thursday 24 December 2026 the book was 14.6% below the peak and the average was 45.7.
- Equities were S$912,810 and cash S$155,086, or 85.5% in equities. Reaching 75% means selling about S$112,000.

**How the names were chosen.** Highest 60-session beta to the 50/50 STI and S&P 500 among holdings below their 200-day average.

| Session | Sell | About, at 24 December prices |
|---|---|---|
| Monday 28 December | 1615.JP, all 3,000; MU.US, all 14 | S$29,400 |
| Tuesday 29 December | BN4, all 3,000 | S$26,300 |
| Wednesday 30 December | 992.HK, all 4,000; COPX.US, all 220 | S$30,000 |
| Thursday 31 December | 3010.HK, all 1,600; O39, about 300 | S$27,400 |
| Total | | S$113,100 |

O39 is the balancing trade and is resized after Wednesday's fills. The daily amounts do not change with the market. Selling pauses only if the sentiment average falls below 30.

## 3. Exception: ENR.DE

ENR.DE has the highest beta in the book (1.85) and is 8% below its 200-day average, so the selection would have sold all 55 shares, about S$10,500. The owner keeps it.

- **Reason:** the short-term trend has turned up. At €136.84 it is about 8% above its 20- and 50-day averages and above its 3 December high. The owner's purchase reason of 18 November, secular energy needs in Europe, is unchanged.
- **Cost:** none in cash raised. The rest of 3010.HK and part of O39 replace it. Beta removed is 0.185 instead of 0.190.
- **End point:** a close below its 50-day average, about €127 on 24 December. ENR.DE is then sold.
- It is the only exception to this application.

## 4. What the tests showed

50/50 index in SGD from January 2010 to 24 December 2026, trading at the next close, 0.2% cost.

| Version | Return a year | Worst fall |
|---|---|---|
| Stay invested | 10.05% | 30.0% |
| Cut and re-entry both on the index, no delay | 9.04% | 24.7% |
| Cut and re-entry both on the index, delay below 30 | 9.32% | 24.7% |
| **As in section 1: cut on the book, re-entry on the index, peak reset, delay below 30** | **9.32%** | **24.7%** |
| Same, without the delay | 9.04% | 24.7% |
| No delay, re-entry on the book's own value | 8.66% | 24.7% |

- Re-entry on the index avoids waiting for a book that recovers slowly because part of it is in cash.
- On 24 December the index was 9.5% below its 17 August peak and needs a 7.2% rise to reach re-entry. The book could then still be well below its own peak.
- The reset has a cost. The next cut comes 8% below the re-entry level, so the total fall from 7 September could exceed 8% by a wide margin.
- The test applies the rule to the index itself. The owner's book holds other names and can fall further.
- The delay's gain rests on two events, in June 2012 and April 2025.
- The choice of names by beta and trend has little support. In past falls of 8% or more, high-beta names beat the index over the next two months.
- The rule was chosen after seeing these results. It limits losses and is not expected to raise returns.

## 5. Records and review

- Each sale is logged with `add_decision.js` and entered with the reference `PREREG_drawdown-rule.md 2026-12-26`. Sales are never delayed by the cooling-off rule.
- **Breaches** are recorded here with the date and reason: a purchase that raises net equities while cut, a missed trigger, or a second exception.
- **Review** at re-entry, or on Monday 28 June 2027 if that comes first. It compares the book with the 24 December holdings left untouched, on return and worst fall, after costs. It reports the sold names and ENR.DE separately.
- One cut cannot show whether the rule works. The review checks whether it was followed and what it cost or saved.
- Any change to the levels, the sentiment line or its source is a new version of this file, not an edit.

## Amendments

**(a) Tuesday 2026-12-29, before Thursday's trades: banks replace most of 3010.HK.** Agreed by the owner. No level, sentiment line or source changes, so this is an amendment and not a new version.

| Thursday 31 December | Before | After |
|---|---|---|
| D05 | none | 200 of 800 |
| O39 | about 300 of 1,000 | 500 of 1,000 |
| 3010.HK | all 1,600 | about 200; now the balancing trade, sized after Wednesday's fills |

- **Reason:** the owner wants less in banks. Banks were about S$220,300, or 16.6% of the portfolio including bonds, counting the 57% bank weight inside the STI funds (FTSE Russell factsheet, November 2026). The change takes them to about 14.7%, against 16.0% under the first plan. DBS is included because it is the largest single bank, at 8.6% of the portfolio.
- **Context:** the Monetary Authority of Singapore placed the financial sector on heightened cyber alert in December 2026. No theft at the three banks was found in a news search on 29 December.
- **Cost:** the total raised does not change. The 60-session beta of D05 (1.09) is lower than that of O39 (1.32), so slightly less beta is removed. D05 and O39 are both below their 200-day averages.
- **Departure from section 2:** most of 3010.HK is kept although the selection named it. It is a change of names for a stated reason, made before the trade, and the cash raised is the same. The review reports 3010.HK separately, as it does ENR.DE.
- **Timing already changed:** 2,000 of the 4,000 992.HK were sold on Monday 28 December instead of Wednesday.

**(b) Tuesday 2026-12-29, before the trades: the D05 and O39 sales move from Thursday 31 December to today.** Requested by the owner for convenience, not because of a market move. Quantities are unchanged at 200 D05 and 500 O39. 3010.HK stays on Thursday as the balancing trade. The sentiment average was 48.4 on 28 December, so the delay does not apply.

**(c) Wednesday 2026-12-30, after the COPX.US sale: the last 3010.HK sale is dropped and the cut is complete.** Decided by the owner, who judged the remaining adjustment minor.

- **Position at the stop:** equities S$805,900 and cash S$265,000 at about 22:35 Singapore time on 30 December, or 75.25% in equities. This uses live prices with the US market open; Asian names are at their 30 December close and the cash includes CDP sale proceeds before fees.
- **Departure from section 1:** the action was to sell until equities are 75%. The cut stops about S$2,700 of sales short, equal to about 200 shares of 3010.HK. The 75% level itself does not change.
- **3010.HK:** all 1,600 are kept. The review still reports it separately.
- **Sold in all:** 1615.JP 3,000; MU.US 14; 992.HK 4,000; BN4 3,000; D05 200; O39 500; COPX.US 220. About S$110,000 before fees.
- **From here:** the no-net-buying condition and the re-entry test in section 1 apply. ENR.DE last closed at €140.34 on 29 December against a 50-day average of about €127, so it is kept.
