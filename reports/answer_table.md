# Twelve business questions: answers and queries

All orders are cleaned, delivered, non-test logical orders; all since-launch comparisons use 28 September 2026 onward. UTC-stamped values are converted to IST and naive app timestamps are treated as IST. Currency is INR.

| # | Business question | Answer | Query / calculation |
|---:|---|---|---|
| 1 | How many delivered orders are there after cleaning (all 16 weeks)? | **316,981** | `COUNT(*)` after one row per logical order ID, delivered and non-test. |
| 2 | Net GMV (GMV minus refunds) by city since launch, ranked. | Bengaluru **?32,123,771.74**; Mumbai **?29,164,027.49**; Gurugram **?17,017,372.66**; Hyderabad **?16,815,852.52** | `SUM(gmv - refund_gmv)` grouped by canonical city, descending. |
| 3 | Share of orders since launch that are night orders (%). | **16.89%** | `100 * SUM(band = Night) / COUNT(*)` on delivered since-launch orders. |
| 4 | Average order value (GMV) of night and day orders since launch. | Night **?475.08**; day **?575.30** | `AVG(gmv)` grouped by band. |
| 5 | On-time % (delivered within promised minutes) for night and day orders since launch. | Night **80.31%**; day **66.58%** | `100 * AVG(delivered_minutes <= promised_minutes)` grouped by band. |
| 6 | Contribution margin per order for night and day since launch. | Night **??24.36**; day **+?94.88** | Net revenue less rider, packaging and fixed store costs, divided by band orders. |
| 7 | Which city has the most negative contribution margin per night order? | **Hyderabad, ??54.67/order** | City night contribution after costs / city night orders. |
| 8 | Night repeat rate: of customers with a night order, what % placed 2 or more? | **85.72%** | `100 * customers_with_2plus_night / customers_with_1plus_night`. |
| 9 | Refund rate (refunded GMV as % of GMV) for night and day. | Night **2.72%**; day **1.81%** | `100 * SUM(refund_gmv) / SUM(gmv)` grouped by band. |
| 10 | How many duplicate order rows did you remove? | **3,702**; 1,133 were exact full-row repeats. | `raw row count - distinct order_id count`. |
| 11 | How many raw rows have timestamps in UTC? | **102,224** | Count raw `created_at` values with trailing `Z`. |
| 12 | Night orders per assigned user in free-delivery and control, and % lift. | Free **0.7467**; control **0.6501**; lift **14.85%** | `SUM(night_orders) / COUNT(assigned users)`; `(free / control - 1) * 100`. |

## Query conventions

The query expressions are written against the cleaned order table with one row per logical order ID and a linked `refund_gmv` field. In a SQL engine, use `CASE WHEN band = 'Night' THEN 1 ELSE 0 END` for the band indicator, `COALESCE(refund_gmv, 0)` for missing refunds, and keep the assigned-user table as the denominator for experiment frequency. The fixed store-night ledger must be aggregated independently of orders before joining or allocating costs; never drop zero-order store-night rows.

