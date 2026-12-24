# Experiment readout

Assigned users: 42,000; free delivery: 21,098; control: 20,902.

The supplied data has no impressions or session funnel, so â€œconversionâ€ is the available proxy: at least one delivered order per assigned user. It does not measure checkout conversion or cancelled-order behavior.

## Outcomes (user-level ITT)

| Metric | Free delivery | Control | Difference | 95% bootstrap CI | Welch p |
|---|---:|---:|---:|---:|---:|
| Any delivered-order conversion | 0.8950 | 0.8946 | 0.0004 | [-0.0052, 0.0062] | 0.8909 |
| Delivered orders / assigned user | 4.2006 | 4.0714 | 0.1292 | [0.0609, 0.1931] | 0.0001155 |
| Night orders / assigned user | 0.7467 | 0.6501 | 0.0966 | [0.0670, 0.1266] | 1.661e-10 |
| GMV / assigned user | 2346.4252 | 2272.4585 | 73.9667 | [35.4668, 114.8273] | 0.0001353 |
| Contribution margin / assigned user | 301.9540 | 316.4273 | -14.4734 | [-20.1225, -8.5924] | 3.681e-06 |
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

Customer-level bootstrap (1,200 resamples per group) supplies 95% percentile CIs; Welch two-sample t-tests supply p-values. Conversion and order-frequency outcomes include every assigned user, including zero-order users. AOV and margin/order are averages of customer-level metrics among buyers; because buying is post-assignment, these buyer-only contrasts are descriptive and are not clean causal ITT effects. Contribution margin per assigned user is the primary margin outcome. Order contribution already includes the allocated store-night cost, so fixed costs are not subtracted a second time. The assigned user is the randomization unit.

