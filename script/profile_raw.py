"""
Profile the raw air-quality CSV files: structure, dates, pollutant coverage and anomalies.
Read-only: it never modifies the raw files.

Usage:
    python profile_raw.py data/raw data/profile

Writes to the output folder:
    profile_files.csv       one row per file: format, date checks, period, gaps, anomalies
    profile_pollutants.csv  one row per file x pollutant column: raw/normalized name, coverage, ranges
    pm10_vs_pm10r.csv       files where PM10 and PM10R coexist: linear fit PM10R ~ a*PM10 + b
"""
import io
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Pollutant codes matched by SUFFIX, longest first. Order matters:
# OZONO, BENCENO, TOLUENO and XILENO also end in "NO"; PM10R must be tested before PM10.
POLLUTANT_CODES = ["BENCENO", "TOLUENO", "XILENO", "OZONO", "PM10R", "PM10", "PM2.5", "PM2:5",
                   "NOX", "NO2", "SO2", "PM1", "CO", "O3", "NO"]
CANONICAL = {"OZONO": "O3", "PM2:5": "PM2.5"}
HEADER_RE = re.compile(r"^FECHA(\(|$)")  # "FECHA" or "FECHA(...", but NOT "FECHA ACTUALIZACION ..."


def read_raw(path):
    """Return (encoding, metadata_lines, header_line, DataFrame of strings)."""
    raw = path.read_bytes()
    try:
        text, enc = raw.decode("utf-8"), "utf-8/ascii"
    except UnicodeDecodeError:
        text, enc = raw.decode("cp1252"), "cp1252"
    lines = text.splitlines()
    header_idx = next(i for i, l in enumerate(lines)
                      if HEADER_RE.match(l.split(";")[0].strip().strip('"').upper()))
    df = pd.read_csv(io.StringIO("\n".join(lines[header_idx:])), sep=";", dtype=str, keep_default_na=False)
    df = df.loc[:, [c for c in df.columns if not c.startswith("Unnamed")]]  # trailing ";" columns
    return enc, lines[:header_idx], lines[header_idx], df


def pollutant_code(raw_col):
    """Same rule planned for Power Query: drop '(...)', uppercase, match known code by suffix."""
    s = re.sub(r"\(.*?\)", "", raw_col.replace('"', "")).strip().upper()
    for code in POLLUTANT_CODES:
        if s.endswith(code):
            return CANONICAL.get(code, code)
    return "??"


def to_number(series):
    return pd.to_numeric(series.str.strip().str.replace(",", ".", regex=False), errors="coerce")


def main(root, out):
    files, cols, pm = [], [], []
    for path in sorted(Path(root).glob("*/*_*.csv")):
        station, year = path.stem.rsplit("_", 1)
        year = int(year)
        enc, meta, header_line, df = read_raw(path)

        date_txt = df.iloc[:, 0].str.strip()
        parts = date_txt.str.extract(r"^(\d{1,4})/(\d{1,2})/(\d{1,4}) (\d{1,2}):(\d{2})$")
        ts = pd.to_datetime(date_txt, format="%d/%m/%Y %H:%M", errors="coerce")
        values = df.iloc[:, 1:].apply(lambda s: s.str.strip())
        has_value = (values != "").any(axis=1)

        # duplicated timestamps where more than one row carries values (true conflicts)
        dated = pd.DataFrame({"ts": ts, "has_value": has_value})[ts.notna()]
        conflicts = dated.groupby("ts")["has_value"].sum()
        # after shifting end-of-interval labels back 1 hour, rows must belong to the file's year
        start_ts = ts - pd.Timedelta(hours=1)
        expected = pd.date_range(ts.min(), ts.max(), freq="h") if ts.notna().any() else []

        files.append({
            "year": year, "station": station, "encoding": enc, "meta_rows": len(meta),
            "quoted": header_line.startswith('"'), "date_header": df.columns[0].replace('"', ""),
            "rows": len(df),
            "empty_date_rows": int((date_txt == "").sum()),
            "empty_date_rows_with_values": int(((date_txt == "") & has_value).sum()),
            "unparsed_dates": int((ts.isna() & (date_txt != "")).sum()),
            "first_part_gt12": int((parts[0].astype(float) > 12).sum()),   # day > 12 -> dd/MM
            "second_part_gt12": int((parts[1].astype(float) > 12).sum()),  # must be 0 for dd/MM
            "hour_1digit": int(date_txt.str.match(r".* \d:\d{2}$").sum()),
            "first_ts": ts.min(), "last_ts": ts.max(),
            "missing_hours": len(set(expected) - set(ts.dropna())),
            "dup_ts": int(ts[ts.notna()].duplicated().sum()),
            "dup_ts_conflicting": int((conflicts > 1).sum()),
            "rows_outside_year_after_shift": int(((start_ts.dt.year != year) & ts.notna()).sum()),
            "all_blank_rows": int((~has_value).sum()),
            "meta_station": next((m.replace('"', "").strip(";").split(":", 1)[1].strip()
                                  for m in meta if m.replace('"', "").upper().startswith("ESTACION")), ""),
            "n_pollutant_cols": len(df.columns) - 1,
            "raw_cols": " | ".join(df.columns[1:]),
        })

        numeric = {}
        for c in df.columns[1:]:
            v = df[c].str.strip()
            num = to_number(v)
            code = pollutant_code(c)
            numeric[code] = num
            cols.append({
                "year": year, "station": station, "raw_col": c, "pollutant": code,
                "coverage_pct": round(100 * (v != "").mean(), 1),
                "non_numeric": "; ".join(sorted(v[(v != "") & num.isna()].unique())[:5]),
                "negatives": int((num < 0).sum()),
                "min": num.min(), "max": num.max(),
                "mean": round(num.mean(), 2) if num.notna().any() else None,
                "has_decimals_pct": round(100 * v.str.contains(",", regex=False).mean(), 1),
            })

        if "PM10" in numeric and "PM10R" in numeric:
            a, b = numeric["PM10"], numeric["PM10R"]
            both = a.notna() & b.notna()
            row = {"year": year, "station": station, "overlap_hours": int(both.sum())}
            if both.sum() > 10:
                slope, intercept = np.polyfit(a[both], b[both], 1)
                row.update(slope=round(slope, 3), intercept=round(intercept, 2),
                           corr=round(a[both].corr(b[both]), 3),
                           mean_pm10=round(a[both].mean(), 1), mean_pm10r=round(b[both].mean(), 1))
            pm.append(row)

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(files).to_csv(out / "profile_files.csv", index=False)
    pd.DataFrame(cols).to_csv(out / "profile_pollutants.csv", index=False)
    pd.DataFrame(pm).to_csv(out / "pm10_vs_pm10r.csv", index=False)

    f, c = pd.DataFrame(files), pd.DataFrame(cols)
    print(f"Files profiled: {len(f)}")
    print(f"Unmapped pollutant columns ('??'): {(c.pollutant == '??').sum()}")
    print(f"Files with dd/MM violations: {(f.second_part_gt12 > 0).sum()}")
    print(f"Files with conflicting duplicates: {(f.dup_ts_conflicting > 0).sum()}")
    print(f"Files with undated rows carrying values: {(f.empty_date_rows_with_values > 0).sum()}")
    print(f"Files with extra rows outside their year (beyond the 00:00 row): "
          f"{(f.rows_outside_year_after_shift > 0).sum()}")
    print(f"Negative values: {c.negatives.sum()}")
    print(f"Output: {out}/")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
