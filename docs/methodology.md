# Methodology and validation checklist

## Data quality ledger

Fill this after schema inspection; include raw count, affected rows, correction/exclusion, and post-clean count for every issue.

| Issue | Raw rows affected | Fix | Rows after fix / excluded |
|---|---:|---|---:|
| Duplicate order rows | TBD | TBD | TBD |
| City spelling variants | TBD | Normalize through explicit mapping | TBD |
| UTC and IST mixed timestamps | TBD | Parse source timezone and convert to Asia/Kolkata before hour/window logic | TBD |
| Refunds as negative rows | TBD | Link/aggregate refunds once; prevent double subtraction | TBD |
| Test orders | TBD | Exclude using explicit test marker/rule | TBD |
| Other observed issues | TBD | TBD | TBD |

## Economics

For delivered orders, show the bridge from GMV to net revenue after discounts and refunds, then subtract rider, packaging, and night store costs. Reconcile fixed store-night costs from a ledger of all relevant store-nights, including nights with no orders. Report by hour band and city; state whether night orders are margin-positive.

## Experiment

Use assigned users as the denominator and retain assignment regardless of behavior (intention to treat). Compare pre-treatment balance, then conversion, order frequency, AOV, and contribution margin. Report effect sizes with 95% confidence intervals and p-values or a stated decision rule. Check weekly effects for novelty decay. Users are the randomization unit; account for repeated orders by user.

## AI judgment

Record where AI helped, what was independently checked, and one concrete error or unsupported suggestion caught. Example structure: “AI helped [task]. I checked it by [query/reconciliation]. It was wrong about [specific claim], corrected by [evidence].”

## Dashboard

Required filters: city, hour band, week, experiment group. Required metrics: orders, GMV, AOV, margin/order, repeat rate, on-time %. Include drill-down and confirm dashboard totals match the answer table.
