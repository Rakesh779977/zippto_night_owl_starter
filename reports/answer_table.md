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
