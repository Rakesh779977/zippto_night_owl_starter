# Zippto Night Owl

Public project for the Zippto midnight-delivery analysis.

## Report and dashboard

- [Final report PDF (public Drive link)](https://drive.google.com/file/d/1II86CHjoM4X0RJQ_8aHcBSj1i5Zbtbbh/view)
- [Editable report (public Google Doc)](https://docs.google.com/document/d/1fooOiUnA-N35FTNTajXS1saQP1OAaxog/edit?usp=sharing)
- [Editable report](reports/final_report.md)
- [12 answers and query logic](reports/answer_table.md)
- [Runnable DuckDB SQL for all 12 questions](sql/answers.sql)
- [Experiment readout](reports/experiment_readout.md)
- [CFO memo](reports/cfo_memo.md)
- [Rubric crosswalk](reports/rubric_crosswalk.md)

Live dashboard: https://zipptonightowlstarter-jqsmdackaythre6maphouq.streamlit.app/

The Streamlit dashboard source is in `dashboard/app.py`. It includes the required city, hour-band, week, and experiment filters, order drill-down, plus bonus views for day ordering by night-user cohort and a four-week night-demand forecast. To run it locally, keep the supplied CSV/JSON files under `data/dataset/` and run `python src/analyze.py` once to generate the cleaned launch-period orders and store-night ledger.

## Run locally

1. Install `requirements.txt`.
2. Put the supplied dataset files in `data/dataset/`.
3. Run `python src/analyze.py`.
4. Run `streamlit run dashboard/app.py`.

## Reproduce the answer table

After step 3 has generated the cleaned launch-period orders and store-night ledger, run `python src/run_sql.py`. This executes the 12 numbered DuckDB queries plus the city-by-band contribution margin build-up. DuckDB is included in `requirements.txt`.

## Definitions

Night is 00:00-03:59 IST. The launch cutoff is 2026-09-28 00:00 IST. UTC-stamped timestamps are converted to IST; naive app timestamps are treated as IST. Duplicate order IDs are collapsed to one logical order. Refund rows ending in `-R` are linked to the base order ID and subtracted once. Test orders are excluded.

