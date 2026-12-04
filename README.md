# THUGLIFE Analytics V1.8

Keep data/master_dataset.csv (legacy 1,712 rows). Legacy match dates are unknown and not invented. Existing match_*.tsv files are ignored to prevent double counting.

Upload new files directly to data/: YYYY-MM-DD_Opponent_Main.xlsx or YYYY-MM-DD_Opponent_Secondary.xlsx. First worksheet, header in first row, original 15 columns. CSV/TSV/TXT also supported. One match per date/opponent; for multiple matches against same opponent on the same date use distinct opponent suffixes e.g. Guild-R1 and Guild-R2. Use same suffix for both fields. Do not upload the same historical data again under new names. Duplicate file keys are rejected, identical rows removed, conflicting rows rejected. Invalid files are reported and skipped.

Deploy: replace app.py and requirements.txt in existing repository.

## V1.9 Weekly filter
Default: last 7 calendar days including today, Asia/Bangkok. Other ranges: 2, 4, 8, 12 weeks, all time, custom. All pages share the filter. Legacy matches 1–6 have fixed estimated weekly dates from 2026-10-25 to 2026-11-29. New files continue to use the date in the filename. Keep master_dataset.csv unchanged.
