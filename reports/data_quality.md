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
