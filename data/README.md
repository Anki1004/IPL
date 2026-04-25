# Data folder

## What's here

- **`IPL_cleaned_SAMPLE.csv`** — first 1,000 rows of the cleaned dataset (~365 KB). Useful to inspect the schema and run the scripts without downloading 100 MB.
- **`queries.sql`** — 15 SQL queries used in the dashboard analysis.

## Why no full dataset?

The full cleaned dataset is **~100 MB** with 283,678 rows. GitHub rejects files over 100 MB. To keep this repo lightweight, only a 1,000-row sample is included.

## How to regenerate the full dataset

1. Download the raw IPL ball-by-ball CSV from Kaggle (search "IPL Complete Dataset 2008")
2. Run the cleaning script:
   ```bash
   cd ../scripts
   python clean_ipl_data.py
   ```
3. The cleaned CSV will be saved to this folder.
4. (Optional) Re-run `python aggregate_data.py` to regenerate the embedded JSON in `index.html`.

The dashboard at the top level (`index.html`) **already has all the aggregated data baked in** — it does not read the CSV at runtime. The CSV files are here for transparency and reproducibility.
