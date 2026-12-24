# Zippto Night Owl: Decision report

## Executive decision

**Keep midnight delivery available, but do not scale the blanket free-delivery subsidy.** Night delivery loses money after rider, packaging and store-night costs in every city. Free delivery increases order frequency, especially at night, but does not improve conversion or AOV and reduces contribution margin per assigned user. Its night-frequency advantage fades by week 8.

**Evidence at a glance**

- **Night economics:** -Rs 24.36 contribution margin per night order, versus +Rs 94.88 by day.
- **Experiment:** +0.0966 night orders per assigned user (95% CI +0.0670 to +0.1266), but -Rs 14.47 contribution margin per user (95% CI -Rs 20.12 to -Rs 8.59).
- **Service and repeat:** 80.31% night on-time rate; 85.72% of customers who placed a night order returned for another night order.

## Business questions and answers

Answers use cleaned, delivered, non-test logical orders. Since launch means 28 September 2026 onward. Night is 00:00-03:59 IST. Query expressions below show the calculation used against the cleaned order table; detailed SQL-ready definitions are in [answer_table.md](answer_table.md).

Each answer maps to an executable DuckDB statement in [`sql/answers.sql`](../sql/answers.sql); the answer table preserves the full brief wording.

| # | Business question and calculation | Answer |
|---:|---|---|
| 1 | How many delivered orders are there after cleaning (all 16 weeks)? `COUNT(*)` after one row per logical order ID, delivered and non-test. | **316,981** |
| 2 | Net GMV by city since launch, ranked. `SUM(gmv - refund_gmv)` grouped by canonical city, descending. | **Bengaluru Rs 32,123,771.74**; **Mumbai Rs 29,164,027.49**; **Gurugram Rs 17,017,372.66**; **Hyderabad Rs 16,815,852.52** |
| 3 | Share of since-launch orders that are night orders. `night delivered orders / all delivered orders`. | **16.89%** |
| 4 | Average GMV order value for night and day since launch. `AVG(gmv)` grouped by band. | **Night Rs 475.08**; **day Rs 575.30** |
| 5 | On-time percentage for night and day since launch. `AVG(delivered_minutes <= promised_minutes)` grouped by band. | **Night 80.31%**; **day 66.58%** |
| 6 | Contribution margin per night and day order. `net revenue - rider - packaging - allocated store-night costs`, divided by orders. | **Night -Rs 24.36**; **day +Rs 94.88** |
| 7 | Which city has the most negative night contribution margin per order? City-level night contribution divided by night orders. | **Hyderabad, -Rs 54.67/order** |
| 8 | Among customers with a night order, what share placed 2 or more? `customers with >=2 night orders / customers with >=1`. | **85.72%** |
| 9 | Refund rate for night and day. `SUM(refund_gmv) / SUM(gmv)` grouped by band. | **Night 2.72%**; **day 1.81%** |
| 10 | How many duplicate order rows were removed? `raw rows - unique logical order IDs`. | **3,702 rows**; 1,133 were exact full-row repeats |
| 11 | How many raw rows had UTC timestamps? Count `created_at` values with explicit trailing `Z`. | **102,224 rows** |
| 12 | Night orders per assigned user in free-delivery and control; percent lift. `night orders / all assigned users`; `(free/control - 1) * 100`. | **Free 0.7467**; **control 0.6501**; **+14.85% lift** |

## Unit economics

Net revenue is **22% * (GMV - discounts - refunds) + delivery fee**. Contribution margin then subtracts rider cost, packaging and night-store fixed costs. The fixed-cost ledger contains every enabled store-night in the launch window (896 pairs); all fixed costs are included even though this dataset has no zero-order store-night pair.

### Contribution margin by city and hour band

| City | Band | Orders | GMV | Net revenue | Night store cost | Contribution margin | Margin/order |
|---|---|---:|---:|---:|---:|---:|---:|
| Bengaluru | Day | 48,679 | Rs 27,962,302 | Rs 6,644,093 | Rs 0 | Rs 4,608,598 | **Rs 94.67** |
| Bengaluru | Night | 10,070 | Rs 4,806,626 | Rs 1,122,497 | Rs 515,200 | -Rs 47,253 | **-Rs 4.69** |
| Gurugram | Day | 25,770 | Rs 14,882,048 | Rs 3,534,557 | Rs 0 | Rs 2,457,099 | **Rs 95.35** |
| Gurugram | Night | 5,239 | Rs 2,469,619 | Rs 575,513 | Rs 515,200 | -Rs 280,222 | **-Rs 53.49** |
| Hyderabad | Day | 25,581 | Rs 14,712,791 | Rs 3,497,145 | Rs 0 | Rs 2,427,876 | **Rs 94.91** |
| Hyderabad | Night | 5,061 | Rs 2,420,229 | Rs 567,465 | Rs 515,200 | -Rs 276,700 | **-Rs 54.67** |
| Mumbai | Day | 44,353 | Rs 25,506,509 | Rs 6,060,637 | Rs 0 | Rs 4,205,908 | **Rs 94.83** |
| Mumbai | Night | 8,973 | Rs 4,243,681 | Rs 987,727 | Rs 515,200 | -Rs 110,718 | **-Rs 12.34** |

### Hour-band cost build-up

| Band | Orders | GMV | Discounts | Refunds | Net revenue | Rider | Packaging | Store fixed | Contribution | Margin/order |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Day | 144,383 | Rs 83,063,651 | Rs 1,693,107 | Rs 1,503,783 | Rs 19,736,433 | Rs 5,026,270 | Rs 1,010,681 | Rs 0 | Rs 13,699,482 | **Rs 94.88** |
| Night | 29,343 | Rs 13,940,154 | Rs 318,079 | Rs 378,998 | Rs 3,253,202 | Rs 1,701,894 | Rs 205,401 | Rs 2,060,800 | -Rs 714,893 | **-Rs 24.36** |

Night margin is negative in all four cities. Bengaluru is closest to break-even; Gurugram and Hyderabad are the largest losses per order. Store costs are allocated over all night orders in each city and launch week in the dashboard so filtered views retain the corresponding share of fixed cost.

## Data quality

| Issue | Before | Treatment | After |
|---|---:|---|---:|
| Duplicate logical order IDs | 340,249 rows; 3,702 extra repeated IDs | Collapse mirrored app/legacy rows and repeats to one row per order ID | 336,547 unique IDs |
| Exact full-row duplicates | 1,133 rows | Remove within logical-ID deduplication | 0 exact duplicates |
| City spelling and case | 13 raw labels across 102,359 rows | Map aliases and case variants to four canonical cities | 4 city values |
| Mixed UTC and IST | 102,224 explicit UTC `Z` timestamps; naive app times | Convert UTC to Asia/Kolkata; interpret naive app times as IST before banding | 340,249 usable local timestamps |
| Test orders | 917 raw rows, 900 distinct test IDs after dedupe | Exclude test IDs from all business metrics | 0 retained |
| Refund rows | 10,128 raw refund rows | Deduplicate to 10,005 refund IDs; strip `-R`; link and subtract refund amounts once | 10,005 linked refunds |
| Delivered orders | 321,328 raw delivered rows | Dedupe to 317,851 IDs, then exclude 870 test IDs | 316,981 cleaned orders |

UTC handling matters because conversion can move a timestamp across local midnight and change whether it falls in the 00:00-04:00 night window. Refund rows are negative records; they are not counted as orders and are linked back to the original order before net GMV and revenue are calculated.

## Experiment readout

Assignment is the randomization unit and the analysis is intention-to-treat. All 42,000 assigned users remain in frequency, conversion, GMV and margin denominators, including users with zero delivered orders.

| User-level outcome | Free delivery | Control | Difference | 95% bootstrap CI | Welch p |
|---|---:|---:|---:|---:|---:|
| Any delivered-order conversion | 89.50% | 89.46% | +0.04 pp | -0.52 to +0.62 pp | 0.891 |
| Delivered orders / assigned user | 4.2006 | 4.0714 | +0.1292 | +0.0609 to +0.1931 | 0.00012 |
| Night orders / assigned user | 0.7467 | 0.6501 | +0.0966 | +0.0670 to +0.1266 | <0.001 |
| GMV / assigned user | Rs 2,346.43 | Rs 2,272.46 | +Rs 73.97 | +Rs 35.47 to +Rs 114.83 | 0.00014 |
| Contribution margin / assigned user | Rs 301.95 | Rs 316.43 | -Rs 14.47 | -Rs 20.12 to -Rs 8.59 | <0.001 |
| Mean customer AOV among buyers | Rs 563.12 | Rs 560.75 | +Rs 2.38 | -Rs 0.99 to +Rs 5.90 | 0.169 |
| Mean customer margin/order among buyers | Rs 77.43 | Rs 80.92 | -Rs 3.49 | -Rs 4.43 to -Rs 2.46 | <0.001 |

**Randomization checks:** Pre-launch delivered orders were 3.408 versus 3.414 per user (p=0.826); pre-launch GMV was Rs 1,961.78 versus Rs 1,972.91 (p=0.534). City assignment balance chi-square p=0.493. These checks show no meaningful imbalance on observed pre-period activity or city.

**Novelty:** The free-control night-frequency gap declined from 0.0290 orders/user in week 1 to approximately zero in week 8. The weekly view is noisy; treat this as evidence consistent with novelty fading, not a precise week-by-week causal estimate. CIs use 1,200 customer-level bootstrap resamples; p-values are Welch tests.

## Bonus analysis

### Do night users order more during the day?

Among the 42,000 assigned users, 8,968 (21.4%) placed at least one night order. Night users averaged **3.439 day orders/user**; users with no night order averaged **3.437**. The difference is **+0.002 day orders/user** (95% Welch CI [-0.069, +0.073]; p=0.960). This descriptive comparison does **not** show a daytime frequency difference. It is not causal: night users may differ in other ways, and cohort membership is determined after launch.

### Four-week night-demand forecast

Fit a straight-line trend to the eight complete launch weeks of cleaned night-order counts (weeks 1-8), then project weeks 9-12. The intervals are 95% OLS prediction intervals for weekly total orders. Forecasts are rounded to whole orders.

| Forecast week | Bengaluru | Gurugram | Hyderabad | Mumbai | Total | 95% prediction interval, total |
|---:|---:|---:|---:|---:|---:|---:|
| 9 | 1,148 | 633 | 580 | 1,075 | **3,436** | 3,162-3,710 |
| 10 | 1,123 | 628 | 568 | 1,065 | **3,384** | 3,091-3,678 |
| 11 | 1,098 | 623 | 556 | 1,055 | **3,332** | 3,017-3,648 |
| 12 | 1,073 | 619 | 544 | 1,045 | **3,281** | 2,942-3,620 |

The model projects a gradual decline from 3,538 night orders in week 8 to about 3,281 in week 12. Only eight post-launch weeks are available, so this is a directional planning baseline, not a seasonality-aware forecast; staffing and capacity decisions should use the broad intervals and be refreshed weekly.

## CFO memo

**Decision:** Maintain the midnight service, but stop blanket free-delivery subsidy expansion. Trial targeted offers, minimum basket thresholds or fee tests in the most viable city/time segments. Review after four weeks using contribution margin, repeat rate and service reliability.

**Evidence:** (1) Night orders lose Rs 24.36 each after variable and fixed store costs, versus day orders earning Rs 94.88. (2) Free delivery adds 0.0966 night orders/user, but reduces margin by Rs 14.47/user; its order-frequency gap is effectively gone by week 8. (3) Night repeat is strong at 85.72% and night on-time performance is 80.31%, so there is evidence of demand and service usage worth preserving while changing the offer.

**Risks:** The 22% goods margin is supplied rather than observed; fixed-cost allocation can change city comparisons; 8 weeks gives a short novelty/forecast horizon; and delivered-order conversion omits cancellations or other funnel events unavailable in the supplied tables. Experiment effects are assignment-level averages and may hide heterogeneous city effects.

## AI judgment

AI helped draft profiling steps, organize the question calculations and summarize the experiment. I checked row counts against distinct order IDs, inspected UTC markers and refund-ID linkage, and reconciled margin against the store-night ledger. One AI-assisted draft double-subtracted fixed store costs in the experiment margin. Ledger reconciliation exposed it; removing the second subtraction corrected group margin levels while leaving the treatment difference unchanged.

## Dashboard

The [live Streamlit dashboard](https://zipptonightowlstarter-jqsmdackaythre6maphouq.streamlit.app/) includes city, hour band, launch week and experiment-group filters; orders, GMV, AOV, contribution margin/order, repeat rate and on-time KPIs; weekly performance; city-by-band margin; and a latest-5,000-order drill-down. The bonus section adds day-order cross-shopping and a four-week forecast. A "ask the data" chat is not implemented.

