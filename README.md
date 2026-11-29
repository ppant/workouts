# workouts

Personal workout data and analytics for running and other activities exported from COROS and other workout sources.

## Overview

The repository combines raw workout exports, CSV summaries, and analysis scripts/notebooks. It includes a COROS FIT-processing pipeline that extracts common workout metrics and estimates heart-rate drift, aerobic decoupling, and elevation gain/loss.

## Repository contents

| File | Description |
| --- | --- |
| `coros_fit_to_csv.py` | Extracts workout data from a COROS export ZIP and writes `coros_summary.csv`. It extracts `.fit` files from `coros_export.zip`, calculates summary metrics, and processes all nested `.fit` files under `coros_fit_files/`. |
| `test.ipynb` | Development notebook used to install `fitparse` and inspect the fields available in COROS FIT session, record, and lap messages. Useful for understanding and debugging FIT file structures. |
| `read_run_data.ipynb` | **Legacy, unverified.** Older Python notebook that experiments with loading `MAF_Data_PP_CSV1.csv` and plotting MAF run data with Matplotlib. It has not been tested in many years; the plotting section is an initial draft and does not yet populate the `x` and `y` series. Retained for reference in case it is useful. |
| `plot_MAF_run_data.R` | **Legacy, unverified.** Older R script that reads `MAF_Data_PP_CSV.csv` and begins preparing it for analysis with `ggplot2` and `data.table`. It has not been tested in many years and may need updates; retained for reference. |
| `coros_summary.csv` | Generated aggregate of COROS workouts, one row per workout. It includes source filename, start time, sport, distance, duration, pace, speed, heart rate, elevation estimates, heart-rate drift, and aerobic efficiency decoupling. |
| `MAF_Data_PP_CSV.csv` | Running/MAF workout data used by the legacy R script and retained as a historical workout dataset. |
| `MAF_Data_PP_CSV1.csv` | Alternate or later MAF workout dataset used by the legacy Python notebook. |

## Export workout data from COROS

Use the [COROS website](https://www.coros.com/) to access your account and request a data export:

1. Sign in to your COROS account on the [COROS website](https://www.coros.com/).
2. Open your account/profile settings and find the **Data Export** option. Menu labels may change over time.
3. Request an export of your activity/workout data and wait for COROS to prepare it. Follow the instructions or download link provided by COROS; the export may be delivered by email.
4. Download the ZIP archive and place it in the repository root, naming it `coros_export.zip` (or update `zip_path` in `coros_fit_to_csv.py` to match the downloaded filename).

The export should include `.fit` workout files for the processing script. Keep the downloaded archive private: it contains personal activity data.

## COROS FIT export workflow

1. Install the Python dependencies:

   ```bash
   pip install fitparse numpy pandas
   ```

2. Run:

   ```bash
   python coros_fit_to_csv.py
   ```

The script extracts the ZIP into `coros_fit_files/` and creates `coros_summary.csv`.

## COROS summary fields

The generated CSV contains:

- `source_file`, `start_time`, `sport`, and `sub_sport`
- `distance_km`, `duration_min`, `avg_pace_min_km`
- `avg_speed_mps` and `max_speed_mps`
- `avg_hr` and `max_hr`
- `hr_drift_bpm` and `hr_drift_pct`
- `ef_decoupling_pct` (an efficiency-factor-based aerobic decoupling estimate)
- `ascent_m_est` and `descent_m_est` (smoothed elevation estimates)

Heart-rate drift and decoupling require at least 20 heart-rate record samples. Elevation estimates use smoothed altitude differences and may not exactly match device calculations.

## Legacy MAF analysis

`read_run_data.ipynb` and `plot_MAF_run_data.R` are kept for historical reference. They have not been tested in many years and may require fixes or dependency changes before they run. The R script uses `ggplot2` and `data.table`:

```r
install.packages(c("ggplot2", "data.table"))
```

## Analyze the CSV with an AI tool

`coros_summary.csv` can be uploaded to a capable LLM or analysis tool to assist with questions such as:

- “Summarize my running progress over time.”
- “Compare heart-rate drift and pace across easy runs.”
- “Identify unusually high-efficiency or high-decoupling workouts.”
- “Create an analysis script for this dataset.”

Because the file contains personal health and location-related workout data, review and remove sensitive fields before sharing it. AI-generated observations should be treated as exploratory and not as medical advice.

## Notes

- `.ipynb_checkpoints/` contains Jupyter-generated checkpoint files and is typically not source-controlled.
- The legacy MAF notebook and R script are retained as-is; they are not currently verified or maintained.
- COROS export and `.fit` filenames may need to be adjusted if the local export uses a different ZIP name or directory structure.
