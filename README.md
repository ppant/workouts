# workouts

Personal workout data and analytics for running and other activities exported from COROS and other workout sources.

## Overview

The repository combines raw workout exports, CSV summaries, and analysis scripts/notebooks. It includes a COROS FIT-processing pipeline that extracts common workout metrics and estimates heart-rate drift, aerobic decoupling, and elevation gain/loss.

## Repository contents

| File | Description |
| --- | --- |
| `coros_fit_to_csv.py` | Extracts workout data from a COROS export ZIP and writes `coros_summary.csv`. It extracts `.fit` files from `coros_export.zip`, calculates summary metrics, and processes all nested `.fit` files under `coros_fit_files/`. |
| `test.ipynb` | Development notebook used to install `fitparse` and inspect the fields available in COROS FIT session, record, and lap messages. Useful for understanding and debugging FIT file structures. |
| `read_run_data.ipynb` | Python notebook that experiments with loading `MAF_Data_PP_CSV1.csv` and plotting MAF run data with Matplotlib. The plotting section is an initial draft and does not yet populate the `x` and `y` series. |
| `plot_MAF_run_data.R` | R script that loads `MAF_Data_PP_CSV.csv` and prepares it for analysis and plotting with `ggplot2`/`data.table`. It currently reads the first relevant section of the CSV, but does not yet create the final plot. |
| `coros_summary.csv` | Generated aggregate of COROS workouts, one row per workout. It includes source filename, start time, sport, distance, duration, pace, speed, heart rate, elevation estimates, heart-rate drift, and aerobic efficiency decoupling. |
| `MAF_Data_PP_CSV.csv` | Running/MAF workout data used by the R script and as a historical workout dataset. |
| `MAF_Data_PP_CSV1.csv` | Alternate or later MAF workout dataset loaded by `read_run_data.ipynb`. |

## COROS FIT export workflow

1. Download the ZIP export from COROS and place it in the repository root as `coros_export.zip`.
2. Install the Python dependencies:

   ```bash
   pip install fitparse numpy pandas
   ```

3. Run:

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

## MAF analysis

The MAF-related notebook and R script read workout CSV data for exploratory analysis. The R script requires:

```r
install.packages(c("ggplot2", "data.table"))
```

## Notes

- `.ipynb_checkpoints/` contains Jupyter-generated checkpoint files and is typically not source-controlled.
- This repository is under active development; some notebook and R analysis code is experimental.
- COROS export and `.fit` filenames may need to be adjusted if the local export uses a different ZIP name or directory structure.
