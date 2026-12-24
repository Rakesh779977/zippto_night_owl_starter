# Rubric crosswalk

| Rubric item | Evidence in this project | Review note |
|---|---|---|
| Data quality (12) | [`data_quality.md`](data_quality.md), methodology in [`final_report.md`](final_report.md), cleaning in `src/analyze.py` | Counts raw rows, logical IDs, duplicate rows, city aliases, UTC markers, test IDs, refunds and final delivered orders. Refunds are linked once through the `-R` suffix. |
| Unit economics (18) | [`final_report.md`](final_report.md), `margin_by_city_and_band.csv`, `store_night_ledger.csv`, M2 query in [`answers.sql`](../sql/answers.sql) | Bridge uses GMV, discounts, refunds, 22% goods margin, delivery fee, hourly rider cost, packaging and all 896 city/store nights. All four night-city margins are negative. |
| Twelve questions (20) | [`answer_table.md`](answer_table.md) and runnable [`answers.sql`](../sql/answers.sql) | Query IDs Q1-Q12 correspond to the answer table. Q1 and raw-quality counts query the raw input; launch answers use the normalized cleaned output. |
| Experiment (20) | [`experiment_readout.md`](experiment_readout.md), experiment CSV outputs | User-level intention-to-treat denominators include zero-order users; pre-period and city balance, outcome differences, bootstrap CIs, Welch p-values and weekly novelty trend are shown. Buyer-only AOV and margin/order are explicitly descriptive. |
| Dashboard (12) | [Live dashboard](https://zipptonightowlstarter-jqsmdackaythre6maphouq.streamlit.app/), `dashboard/app.py` | City, band, week and assignment group filters; six required KPIs; weekly view, city/band economics and order drill-down. Bonus panels are included. |
| CFO memo (10) | CFO memo section in [`final_report.md`](final_report.md) and [`cfo_memo.md`](cfo_memo.md) | Decision, three evidence points and the main risks. |
| AI judgment (8) | [`ai_judgment.md`](ai_judgment.md) and report section | Names work AI assisted, validation performed and the fixed-cost double-subtraction error caught. |
| Bonus (+30) | Bonus section in [`final_report.md`](final_report.md) and dashboard | Includes daytime ordering by night-user cohort and a four-week trend forecast. â€œAsk the dataâ€ chat is not implemented. |

This crosswalk shows where each requirement is addressed; it does not guarantee a score. The forecast uses only eight complete post-launch weeks, and the supplied data has no session funnel, so conversion is measured as at least one delivered order per assigned user.

