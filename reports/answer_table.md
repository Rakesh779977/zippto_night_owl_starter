# Twelve business questions: answers and runnable queries

All order-level answers use deduplicated, delivered, non-test logical orders. Launch starts 28 September 2026 at 00:00 IST. Night is 00:00-03:59 IST. Currency is INR. The complete DuckDB statements are in [`sql/answers.sql`](../sql/answers.sql); the query IDs below map directly to that file.

| # | Business question | Answer | Query / calculation |
|---:|---|---|---|
| 1 | How many delivered orders are there after cleaning (all 16 weeks)? | **316,981** | **Q1** deduplicates raw order IDs, keeps the selected source row, then counts delivered non-test orders. |
| 2 | Net GMV (GMV minus refunds) by city since launch, ranked. | Bengaluru **INR 32,123,771.74**; Mumbai **INR 29,164,027.49**; Gurugram **INR 17,017,372.66**; Hyderabad **INR 16,815,852.52** | **Q2** sums linked net GMV by canonical city, descending. |
| 3 | Share of orders since launch that are night orders (%). | **16.89%** | **Q3** night delivered orders / all delivered orders. |
| 4 | Average order value (GMV) of night and day orders since launch. | Night **INR 475.08**; day **INR 575.30** | **Q4** averages pre-discount GMV by band. |
| 5 | On-time % (delivered within the promised minutes) for night and day orders since launch. | Night **80.31%**; day **66.58%** | **Q5** calculates `delivered_minutes <= promised_minutes` by band. |
| 6 | Contribution margin per order for night and day orders since launch. | Night **-INR 24.36**; day **INR 94.88** | **Q6** subtracts rider, packaging and the complete fixed night-store ledger before dividing night contribution by night orders. |
| 7 | Which city has the most negative contribution margin per night order? | **Hyderabad, -INR 54.67 per night order** | **Q7** charges each city's full store-night ledger to its launch-period night orders, then sorts ascending. |
| 8 | Night repeat rate: of customers with a night order, what % placed 2 or more? | **85.72%** | **Q8** customers with >=2 night orders / customers with >=1 night order. |
| 9 | Refund rate (refunded GMV as % of GMV) for night and day. | Night **2.72%**; day **1.81%** | **Q9** linked refunded GMV / gross GMV by band. |
| 10 | How many duplicate order rows did you remove? | **3,702 rows**; 1,133 were exact full-row repeats | **Q10** raw row count - distinct logical `order_id` count. |
| 11 | How many raw rows have timestamps in UTC? | **102,224 rows** | **Q11** counts raw `created_at` values ending in `Z`. |
| 12 | Night orders per assigned user in the free-delivery and control groups since launch, and the % lift. | Free delivery **0.7467**; control **0.6501**; lift **14.85%** | **Q12** sums night orders over all assigned users, retaining zero-order users; `(free/control - 1) * 100`. |

## Running the queries

From the repository root, run `python src/analyze.py` to create the cleaned launch-period order file and complete store-night ledger. Then run `python src/run_sql.py`. The runner executes each numbered query in [`sql/answers.sql`](../sql/answers.sql); the final statement produces the city-by-band margin build-up. The ledger contains all 896 enabled store-night rows, including zero-order nights if present.

