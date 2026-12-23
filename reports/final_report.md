# Zippto Night Owl: Decision report

## Executive recommendation

Do not scale free delivery as a blanket subsidy. Keep night delivery available while testing targeted eligibility and fee thresholds. Night orders are contribution-negative after store costs, while the experiment increased frequency without changing conversion or AOV. The free-control gap had faded by week 8.

## Business questions and queries

# Verified answers and query logic

All order-level answers use one row per logical order ID, delivered non-test orders, with UTC timestamps converted to IST and naive timestamps treated as IST. Currency is INR.

| # | Answer | Query / calculation |
|---:|---|---|
| 1 | 316,981 delivered orders | `COUNT(*)` from cleaned order table where status = DELIVERED and is_test = false, after `ROW_NUMBER() OVER (PARTITION BY order_id)=1`. |
| 2 | Bengaluru: ₹32,123,771.74; Mumbai: ₹29,164,027.49; Gurugram: ₹17,017,372.66; Hyderabad: ₹16,815,852.52 | `SUM(gmv - COALESCE(refund_gmv,0))` grouped by canonical city since launch, ordered descending. |
| 3 | 16.89% | `100 * SUM(CASE WHEN local_hour BETWEEN 0 AND 3 THEN 1 ELSE 0 END) / COUNT(*)` on since-launch delivered orders. |
| 4 | Night ₹475.08; day ₹575.30 | `AVG(gmv)` grouped by night/day on since-launch delivered orders. |
| 5 | Night 80.31%; day 66.58% | `100 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END)` grouped by band. |
| 6 | Night ₹-24.36; day ₹94.88 | Night: `(SUM(net_revenue-rider_cost-packaging_cost)-SUM(all night-enabled store-night fixed costs))/night orders`; day: `AVG(net_revenue-rider_cost-packaging_cost)`. The full ledger includes zero-order store-nights. |
| 7 | Hyderabad: ₹-54.67 per night order | For each city, `(sum night net revenue - rider - packaging - all enabled store-night fixed costs)/night orders`; zero-order store-nights remain in fixed-cost total. |
| 8 | 85.72% | `100 * COUNT(customers with >=2 night orders)/COUNT(customers with >=1 night order)` since launch. |
| 9 | Night 2.72%; day 1.81% | `100 * SUM(refund_gmv)/SUM(gmv)` grouped by band. |
| 10 | 3,702 rows | Raw row count minus distinct `order_id` count (after one-row-per-ID deduplication). Exact identical rows: 1,133. |
| 11 | 102,224 rows | Count raw `created_at` values ending in `Z` (explicit UTC indicator). |
| 12 | Free delivery 0.7467; control 0.6501 night orders per assigned user; lift 14.85% | `SUM(night_orders)/COUNT(assigned users)` by experiment group; lift = `(free/control - 1)*100`. |


## Unit economics by city and hour band

Contribution margin uses net revenue = 22% ? (GMV ? discounts ? refunds) + delivery fee; it then subtracts rider, packaging, and night store costs. Full store-night costs are included for every night-enabled store and launch date, including zero-order store-nights.

| City | Band | Orders | GMV | Net revenue | Rider | Packaging | Night store cost | Contribution margin | Margin/order |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bengaluru | Day | 48,679 | ?27,962,302.45 | ?6,644,092.97 | ?1,694,742.00 | ?340,753.00 | ?0.00 | ?4,608,597.97 | ?94.67 |
| Bengaluru | Night | 10,070 | ?4,806,626.25 | ?1,122,497.14 | ?584,060.00 | ?70,490.00 | ?515,200.00 | ?-47,252.86 | ?-4.69 |
| Gurugram | Day | 25,770 | ?14,882,048.36 | ?3,534,557.34 | ?897,068.00 | ?180,390.00 | ?0.00 | ?2,457,099.34 | ?95.35 |
| Gurugram | Night | 5,239 | ?2,469,618.56 | ?575,513.10 | ?303,862.00 | ?36,673.00 | ?515,200.00 | ?-280,221.90 | ?-53.49 |
| Hyderabad | Day | 25,581 | ?14,712,791.02 | ?3,497,145.44 | ?890,202.00 | ?179,067.00 | ?0.00 | ?2,427,876.44 | ?94.91 |
| Hyderabad | Night | 5,061 | ?2,420,228.80 | ?567,464.58 | ?293,538.00 | ?35,427.00 | ?515,200.00 | ?-276,700.42 | ?-54.67 |
| Mumbai | Day | 44,353 | ?25,506,509.35 | ?6,060,636.81 | ?1,544,258.00 | ?310,471.00 | ?0.00 | ?4,205,907.81 | ?94.83 |
| Mumbai | Night | 8,973 | ?4,243,680.65 | ?987,727.13 | ?520,434.00 | ?62,811.00 | ?515,200.00 | ?-110,717.87 | ?-12.34 |

All four cities are night-margin-negative. Day margin/order ranges from ?94.67 to ?95.35. Hyderabad has the lowest night margin/order at ?-54.67.

# Data quality ledger

| Issue | Raw rows affected | Treatment | Post-clean result |
|---|---:|---|---:|
| Raw order rows | 340,249 | Starting rows from orders.csv | 340,249 |
| Duplicate order rows removed | 3,702 | Retained one logical row per order_id; mirrored app/legacy and repeats collapsed | 336,547 |
| Exact full-row duplicate rows | 1,133 | Subset audit count within repeated order IDs | 0 |
| City spelling/case variants | 102,359 | Normalized 13 raw labels to 4 canonical city values | 4 |
| UTC-stamped raw rows | 102,224 | Converted Z-suffixed legacy_pos timestamps from UTC to Asia/Kolkata; naive app timestamps treated as IST | 340,249 |
| Test orders | 917 raw rows | 900 distinct test order IDs after dedupe; excluded from analysis | 0 retained |
| Refund rows | 10,128 | Deduplicated 10,128 raw refund rows to 10,005 refund IDs; linked by removing -R and summed once | 10,005 |
| Delivered rows | 321,328 | 321,328 raw rows -> 317,851 unique IDs -> exclude 870 test IDs | 316,981 |

Distinct canonical cities: 4 (Bengaluru, Gurugram, Hyderabad, Mumbai).
Refund amounts were linked by stripping `-R` from refund order IDs and summing the absolute negative GMV once per de-duplicated refund row.

## Experiment

# Experiment readout

Assigned users: 42,000; free delivery: 21,098; control: 20,902.

## Outcomes (user-level ITT)

| Metric | Free delivery | Control | Difference | 95% bootstrap CI | Welch p |
|---|---:|---:|---:|---:|---:|
| Any delivered-order conversion | 0.8950 | 0.8946 | 0.0004 | [-0.0052, 0.0062] | 0.8909 |
| Delivered orders / assigned user | 4.2006 | 4.0714 | 0.1292 | [0.0609, 0.1931] | 0.0001155 |
| Night orders / assigned user | 0.7467 | 0.6501 | 0.0966 | [0.0670, 0.1266] | 1.661e-10 |
| GMV / assigned user | 2346.4252 | 2272.4585 | 73.9667 | [35.4668, 114.8273] | 0.0001353 |
| Contribution margin / assigned user | 252.8873 | 267.3607 | -14.4734 | [-20.1225, -8.5924] | 3.681e-06 |
| Mean customer AOV among buyers | 563.1214 | 560.7464 | 2.3750 | [-0.9873, 5.9010] | 0.1691 |
| Mean customer margin/order among buyers | 77.4290 | 80.9169 | -3.4879 | [-4.4290, -2.4621] | 7.502e-12 |

## Randomization check

Pre-launch delivered-order activity is compared by assigned group below; customer-city counts are in `experiment_city_balance.csv`. The experiment is intention-to-treat at assigned-user level.

| Pre-period metric | Free | Control | Difference | 95% CI | p |
|---|---:|---:|---:|---:|---:|
| pre_orders | 3.408 | 3.414 | -0.007 | [-0.069, 0.052] | 0.8257 |
| pre_gmv | 1961.779 | 1972.911 | -11.131 | [-44.295, 20.866] | 0.5337 |

City assignment balance: chi-square p = 0.4925 across 4 customer-city categories.

## Novelty by week

Night orders per assigned user by week are in `experiment_weekly_night_frequency.csv`. The free-control gap falls from 0.0290 in week 1 to -0.0000 in week 8, consistent with novelty fading; weekly estimates are noisy.

## Method

Customer-level bootstrap (1,200 resamples per group) supplies 95% percentile CIs; Welch two-sample t-tests supply p-values. Conversion and frequency include assigned users with zeros. AOV and margin/order compare buyer-level customer averages. The group assignment is the randomization unit.


## CFO memo

﻿# CFO decision memo

## Decision: Do not scale the free-delivery subsidy as a blanket offer; retain a targeted, measured test while fixing night unit economics.

### Evidence

1. **Night orders lose money after full store costs.** Contribution margin is **₹-24.36 per night order** versus **₹94.88 by day**. Night margin is negative in all four cities; Hyderabad is worst at **₹-54.67 per night order**. This includes fixed store costs across all 896 enabled store-nights in the launch period.
2. **The offer changes behavior, but mostly frequency.** Free delivery generated **0.7467 night orders per assigned user** versus **0.6501** in control, a **14.85% lift** (user-level 95% CI for the difference **0.0670 to 0.1266**, p < 0.001). Total delivered orders per assigned user also rose by 0.129 (95% CI 0.061 to 0.193), while conversion was effectively unchanged: +0.04 percentage points (95% CI -0.52 to +0.62 pp).
3. **Margin moved down with the subsidy.** Contribution margin per assigned user was **₹252.90** in free delivery and **₹267.35** in control (difference **₹-14.45**, 95% CI **₹-20.11 to ₹-8.53**). Customer AOV was not significantly different: +₹2.38 (95% CI -₹0.99 to ₹5.90).

### Risks

The last weekly night-order gap narrowed to approximately zero in week 8, consistent with novelty fading, though week-level estimates are noisy. Customer-level randomization looks balanced on pre-launch orders and GMV; city allocation should also be monitored. Margin depends on the supplied 22% gross margin and night store-cost treatment. Refunds were linked to orders through the `-R` convention; confirm that no refund IDs are missing or partial in production data.

### Recommendation

Keep the service available while testing targeted eligibility and fee thresholds. Do not expand free delivery until repeat behavior persists beyond the novelty window and city-level night contribution margin improves. Set a review guardrail around margin per night order and on-time delivery, with a fresh read after four more weeks.


## AI judgment

﻿# AI judgment

AI helped write the first profiling and analysis workflow, organize the 12 answer calculations, and draft the experiment readout. I checked its output against raw and deduplicated row counts, the source-system timestamp pattern, order-ID and refund-ID joins, the supplied cost sheet, and city-level margin reconciliations.

One first-pass error was in the night margin calculation: it allocated fixed store costs only across store-nights with orders, which would omit the cost of empty store-nights. Checking the complete store-night ledger showed 896 store-nights and made the required denominator/cost treatment explicit. The final night margin subtracts all ledger costs before dividing by night orders. The experiment result also uses all assigned users, including users with zero orders, rather than only customers who ordered.


## Dashboard and reproducibility

Run `python src/analyze.py` from the project root to regenerate the answer table and analysis outputs. Run `streamlit run dashboard/app.py` to open the dashboard. The dashboard supports city, hour band, week, and experiment-group filters, key metric cards, a weekly view, city/hour-band margin breakdown, and order drill-down.
