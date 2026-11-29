
import glob
import os
import zipfile
from fitparse import FitFile
import numpy as np
import pandas as pd

zip_path = "coros_export.zip"  # Update if your zip has a different name
extract_dir = "coros_fit_files"

if os.path.exists(zip_path) and not os.path.exists(extract_dir):
  with zipfile.ZipFile(zip_path, "r") as z:
    z.extractall(extract_dir)


def compute_record_metrics(fitfile):
  """Extract HR drift, speed/HR decoupling, and elevation gain/loss from record messages."""
  hrs, speeds, alts = [], [], []

  for rec in fitfile.get_messages("record"):
    d = {f.name: f.value for f in rec}
    hr = d.get("heart_rate")
    spd = (
        d.get("enhanced_speed")
        if d.get("enhanced_speed") is not None
        else d.get("speed")
    )
    alt = (
        d.get("enhanced_altitude")
        if d.get("enhanced_altitude") is not None
        else d.get("altitude")
    )

    if hr is not None:
      hrs.append(float(hr))
      speeds.append(float(spd) if spd is not None else np.nan)
    if alt is not None:
      alts.append(float(alt))

  # Elevation gain & loss with a 1.0m step filter to reduce barometric/GPS noise
  ascent_m, descent_m = np.nan, np.nan
  if len(alts) > 1:
    diffs = np.diff(np.array(alts, dtype=float))
    # Smooth slightly with 3-sample moving average to dampen minor jitter
    if len(alts) >= 3:
      smooth_alt = np.convolve(alts, np.ones(3) / 3, mode="valid")
      diffs = np.diff(smooth_alt)
    ascent_m = round(float(np.sum(diffs[diffs > 0])), 1)
    descent_m = round(float(np.sum(-diffs[diffs < 0])), 1)

  if len(hrs) < 20:
    return np.nan, np.nan, np.nan, ascent_m, descent_m

  mid = len(hrs) // 2
  h1 = np.array(hrs[:mid], dtype=float)
  h2 = np.array(hrs[mid:], dtype=float)

  hr_drift_bpm = round(float(np.nanmean(h2) - np.nanmean(h1)), 2)
  hr_drift_pct = round(
      float(((np.nanmean(h2) - np.nanmean(h1)) / np.nanmean(h1)) * 100), 2
  )

  # Efficiency Factor (EF) = speed (m/s) / HR (bpm); positive decoupling = HR rose for same/slower speed
  s1 = np.array(speeds[:mid], dtype=float)
  s2 = np.array(speeds[mid:], dtype=float)
  valid1 = ~np.isnan(s1) & (s1 > 0.5)
  valid2 = ~np.isnan(s2) & (s2 > 0.5)

  if np.sum(valid1) > 10 and np.sum(valid2) > 10:
    ef1 = np.mean(s1[valid1]) / np.mean(h1[valid1])
    ef2 = np.mean(s2[valid2]) / np.mean(h2[valid2])
    decoupling_pct = round(float(((ef1 - ef2) / ef1) * 100), 2)
  else:
    decoupling_pct = np.nan

  return hr_drift_bpm, hr_drift_pct, decoupling_pct, ascent_m, descent_m


rows = []
for filepath in glob.glob(f"{extract_dir}/**/*.fit", recursive=True):
  try:
    fitfile = FitFile(filepath)
    sessions = list(fitfile.get_messages("session"))
    if not sessions:
      continue

    hr_drift_bpm, hr_drift_pct, decoupling_pct, ascent_m, descent_m = (
        compute_record_metrics(fitfile)
    )

    for s in sessions:
      info = {f.name: f.value for f in s}
      dist_m = info.get("total_distance")
      timer_s = info.get("total_timer_time")
      avg_spd = (
          info.get("enhanced_avg_speed")
          if info.get("enhanced_avg_speed") is not None
          else info.get("avg_speed")
      )
      max_spd = (
          info.get("enhanced_max_speed")
          if info.get("enhanced_max_speed") is not None
          else info.get("max_speed")
      )

      # Pace in minutes per km (for running/walking when speed > 0)
      avg_pace_min_per_km = (
          round((1000.0 / avg_spd) / 60.0, 2)
          if avg_spd and avg_spd > 0
          else None
      )

      rows.append({
          "source_file": os.path.basename(filepath),
          "start_time": info.get("start_time"),
          "sport": info.get("sport"),
          "sub_sport": info.get("sub_sport"),
          "distance_km": round(dist_m / 1000.0, 3) if dist_m is not None else None,
          "duration_min": (
              round(timer_s / 60.0, 2) if timer_s is not None else None
          ),
          "avg_pace_min_km": avg_pace_min_per_km,
          "avg_speed_mps": round(avg_spd, 3) if avg_spd is not None else None,
          "max_speed_mps": round(max_spd, 3) if max_spd is not None else None,
          "ascent_m_est": ascent_m,
          "descent_m_est": descent_m,
          "avg_hr": info.get("avg_heart_rate"),
          "max_hr": info.get("max_heart_rate"),
          "hr_drift_bpm": hr_drift_bpm,
          "hr_drift_pct": hr_drift_pct,
          "ef_decoupling_pct": decoupling_pct,
      })
  except Exception as e:
    print(f"Skipped {filepath}: {e}")

df = pd.DataFrame(rows)
if not df.empty and "start_time" in df.columns:
  df = df.sort_values("start_time")

out_csv = "coros_summary.csv"
df.to_csv(out_csv, index=False)
print(
    f"Done! Saved {len(df)} workouts to {out_csv} ({os.path.getsize(out_csv) / 1024:.1f} KB)"
)
