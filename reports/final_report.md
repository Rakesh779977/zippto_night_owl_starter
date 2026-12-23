# Zippto Night Owl: Decision report

## Recommendation

Do not scale free delivery as a blanket subsidy. Keep the night service available while testing targeted eligibility and fee thresholds. Night orders lose money after store costs; free delivery raises order frequency but does not increase conversion or AOV. Its weekly lift is gone by week 8.

## Business questions

The full answer table with calculation logic is in [answer_table.md](answer_table.md).

| # | Answer |
|---:|---|
| 1 | **316,981** cleaned delivered orders across all 16 weeks |
| 2 | Net GMV since launch: **Bengaluru ₹32,123,771.74**, **Mumbai ₹29,164,027.49**, **Gurugram ₹17,017,372.66**, **Hyderabad ₹16,815,852.52** |
| 3 | **16.89%** of delivered orders since launch were night orders |
| 4 | Mean GMV AOV: **Night ₹475.08**, **Day ₹575.30** |
| 5 | On time: **Night 80.31%**, **Day 66.58%** |
| 6 | Contribution margin/order: **Night -₹24.36**, **Day ₹94.88** |
| 7 | **Hyderabad**, at **-₹54.67** per night order |
| 8 | **85.72%** of customers with a night order placed at least two |
| 9 | Refunded GMV / GMV: **Night 2.72%**, **Day 1.81%** |
| 10 | **3,702** duplicate order rows removed; 1,133 were exact full-row repeats |
| 11 | **102,224** raw rows had a trailing Z timestamp, marking UTC |
| 12 | Night orders per assigned user: **free delivery 0.7467**, **control 0.6501**, **14.85% lift** |

## Unit economics

Net revenue = 22% × (GMV − discounts − refunds) + delivery fee. Contribution margin subtracts rider cost, packaging, and night-store costs. The store ledger includes all 16 night-enabled stores for each of the 56 launch nights (896 store-nights).

| City | Band | Orders | GMV | Net revenue | Rider cost | Packaging | Night store cost | Contribution margin | Margin/order |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bengaluru | Day | 48,679 | ₹27,962,302.45 | ₹6,644,092.97 | ₹1,694,742.00 | ₹340,753.00 | ₹0.00 | ₹4,608,597.97 | ₹94.67 |
| Bengaluru | Night | 10,070 | ₹4,806,626.25 | ₹1,122,497.14 | ₹584,060.00 | ₹70,490.00 | ₹515,200.00 | -₹47,252.86 | -₹4.69 |
| Gurugram | Day | 25,770 | ₹14,882,048.36 | ₹3,534,557.34 | ₹897,068.00 | ₹180,390.00 | ₹0.00 | ₹2,457,099.34 | ₹95.35 |
| Gurugram | Night | 5,239 | ₹2,469,618.56 | ₹575,513.10 | ₹303,862.00 | ₹36,673.00 | ₹515,200.00 | -₹280,221.90 | -₹53.49 |
| Hyderabad | Day | 25,581 | ₹14,712,791.02 | ₹3,497,145.44 | ₹890,202.00 | ₹179,067.00 | ₹0.00 | ₹2,427,876.44 | ₹94.91 |
| Hyderabad | Night | 5,061 | ₹2,420,228.80 | ₹567,464.58 | ₹293,538.00 | ₹35,427.00 | ₹515,200.00 | -₹276,700.42 | -₹54.67 |
| Mumbai | Day | 44,353 | ₹25,506,509.35 | ₹6,060,636.81 | ₹1,544,258.00 | ₹310,471.00 | ₹0.00 | ₹4,205,907.81 | ₹94.83 |
| Mumbai | Night | 8,973 | ₹4,243,680.65 | ₹987,727.13 | ₹520,434.00 | ₹62,811.00 | ₹515,200.00 | -₹110,717.87 | -₹12.34 |

Every city is night-margin-negative. The night margin per order includes each city’s full fixed store-night cost divided by its night orders.

## Data quality

| Issue | Before | Fix | After |
|---|---:|---|---:|
| Duplicate logical order IDs | 340,249 raw rows; 3,702 extra repeated IDs | Keep one row per order ID, collapsing mirrored app/legacy rows and repeats | 336,547 unique IDs |
| Exact repeated rows | 1,133 | Remove within the order-ID dedupe | Counted within the 3,702 removed rows |
| City labels | 13 raw spellings/case variants; 102,359 rows normalized | Map to Bengaluru, Mumbai, Gurugram, Hyderabad | 4 canonical cities |
| UTC and IST timestamps | 102,224 UTC-stamped rows; app timestamps are naive IST | Convert UTC values to Asia/Kolkata; treat naive app values as IST before applying the night window | 340,249 parseable local timestamps |
| Test orders | 917 raw rows; 900 unique test IDs | Exclude all test orders | 0 retained |
| Refund rows | 10,128 raw refund rows | Dedupe to 10,005 refund IDs; strip `-R`, link to base order, subtract once | 10,005 linked refund rows |
| Delivered rows | 321,328 raw rows | Dedupe to 317,851 delivered IDs; remove 870 test IDs | 316,981 cleaned delivered orders |

## Experiment

There are 42,000 assigned users (21,098 free delivery; 20,902 control). Assignment is the randomization unit and zero-order users stay in the denominator.

| User-level outcome | Free | Control | Difference | 95% bootstrap CI | Welch p |
|---|---:|---:|---:|---:|---:|
| Any delivered-order conversion | 89.50% | 89.46% | +0.04 pp | -0.52 to +0.62 pp | 0.891 |
| Delivered orders / assigned user | 4.2006 | 4.0714 | +0.1292 | +0.0609 to +0.1931 | 0.00012 |
| Night orders / assigned user | 0.7467 | 0.6501 | +0.0966 | +0.0670 to +0.1266 | <0.001 |
| GMV / assigned user | ₹2,346.43 | ₹2,272.46 | +₹73.97 | +₹35.47 to +₹114.83 | 0.00014 |
| Contribution margin / assigned user | ₹252.89 | ₹267.36 | -₹14.47 | -₹20.12 to -₹8.59 | <0.001 |
| Mean customer AOV among buyers | ₹563.12 | ₹560.75 | +₹2.38 | -₹0.99 to +₹5.90 | 0.169 |

Pre-launch orders and GMV were balanced (p = 0.826 and 0.534); city assignment balance chi-square p = 0.493. The free-control night-frequency gap fell from 0.0290 orders/user in week 1 to effectively zero in week 8, consistent with a novelty effect. The CIs use 1,200 customer-level bootstrap resamples; see [experiment_readout.md](experiment_readout.md).

## CFO memo

Free delivery lifted night-order frequency, but did not change conversion or AOV and reduced contribution margin per assigned user. Night economics are negative in all four cities. Keep the service, but do not scale the blanket subsidy. Test targeted offers and fee thresholds, and review again after four weeks against margin/order, repeat behavior, and on-time delivery.

Key risks: novelty, the supplied 22% gross margin assumption, store-cost allocation, and refund linkage. Week-level experiment results are noisy.

## AI judgment

AI helped draft the profiling workflow and organize the calculations. I checked counts against raw IDs, verified the UTC marker and refund-ID linkage, and reconciled costs against the store-night ledger. An initial pass allocated store costs only to nights with orders; checking the full 896-store-night ledger showed that empty store-nights must also be included. The final margin uses the full fixed-cost ledger.

## Dashboard

The Streamlit app is in [dashboard/app.py](../dashboard/app.py). It has city, hour band, week, and experiment-group filters, summary cards, weekly trends, a city/band margin table, and order drill-down. The cleaned orders and experiment assignments still need to be committed to `data/dataset/` before deployment.
