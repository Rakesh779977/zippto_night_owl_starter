# Zippto Night Owl

Public project for the Zippto midnight-delivery analysis.

## Report and dashboard

- [Final report](reports/final_report.md)
- [12 answers and query logic](reports/answer_table.md)
- [Experiment readout](reports/experiment_readout.md)
- [CFO memo](reports/cfo_memo.md)

The Streamlit dashboard is in `dashboard/app.py`. To make it work locally and on Streamlit Community Cloud, include the supplied CSV/JSON files under `data/dataset/` and run `python src/analyze.py` once to generate the cleaned launch-period orders and store-night ledger.

## Run locally

1. Install `requirements.txt`.
2. Put the supplied dataset files in `data/dataset/`.
3. Run `python src/analyze.py`.
4. Run `streamlit run dashboard/app.py`.

## Definitions

Night is 00:00–04:00 IST. The launch cutoff is 2026-09-28 00:00 IST. UTC-stamped timestamps are converted to IST; naive app timestamps are treated as IST. Duplicate order IDs are collapsed to one logical order. Refund rows ending in `-R` are linked to the base order ID and subtracted once. Test orders are excluded.
