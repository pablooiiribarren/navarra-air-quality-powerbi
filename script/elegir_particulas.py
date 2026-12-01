"""
Choose, for every station and year, which version of PM10 and PM2.5 the model uses.

Candidates: the PM10, PM10R and PM2.5 columns of the Navarra CSV files, and the series reported to
the EEA. No correction factors are estimated or applied.

Rule (decided 01/12, see docs/estado_proyecto.md, section 17):
  1. The year in progress is "No contrastado".
  2. If the Ministry published a figure (annual assessments 2013 onwards; questionnaire form 18 for
     PM2.5 in 2011-2012), a version is accepted only if its annual mean, rounded half up to the decimals
     of that figure, equals it and, for PM10, it has the same number of days above 50. The Ministry
     prevails over the EEA series. If no version qualifies: "Sin corregir".
  3. 2011-2012 without a Ministry figure: the reference is the EEA series; a version qualifies if its
     annual mean rounded to an integer is the same and its days above 50 differ by one at most.
  4. Otherwise: "Sin corregir".
Preference when several qualify: CSV PM10R, CSV PM10 / CSV PM2.5, EEA.
"Sin corregir" and "No contrastado" show the CSV values (PM10 before PM10R).

PM2.5 random sampling (decided 01/12, second round): when no hourly version reproduces the Ministry's
annual PM2.5 figure but the EEA daily series (random measurements, RD 102/2011, annex V.I.c) does, and the
series covers at least the minimum time coverage of indicative measurements (14 % of the days), the
station-year is assessed with the daily series for the annual mean only (never for counting days). Those
station-years are written to data/ref/pm25_muestreo.csv.

All series are in UTC (EEA verified files are in UTC+1 and are shifted; historical files already are).
Daily means need 18 hours. Reads data/raw, data/eea and data/miteco; writes
data/ref/particulas_version.csv and data/ref/pm25_muestreo.csv. Needs openpyxl, xlrd and pyarrow.

Usage (from the repository root):
    python script/elegir_particulas.py
"""
import calendar
import csv
import datetime as dt
import re
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import openpyxl
import pyarrow.parquet as pq
import xlrd

DATA = Path("data")
OUTPUT = DATA / "ref" / "particulas_version.csv"
SAMPLING = DATA / "ref" / "pm25_muestreo.csv"
MIN_TIME_COVERAGE = 0.14  # RD 102/2011, annex V.I: minimum time coverage of indicative measurements
FIRST_YEAR = 2011  # first year of the project
CURRENT_YEAR = 2026  # year in progress: never assessed
HOUR = dt.timedelta(hours=1)
FILE_ALIAS = {"rochapea": "rotxapea", "pza-cruz": "plaza-de-la-cruz"}
NATIONAL = {"31010001": "alsasua", "31010002": "alsasua", "31032001": "arguedas", "31107001": "funes", "31149002": "leitza",
            "31191001": "olite", "31201012": "iturrama", "31201013": "plaza-de-la-cruz", "31201014": "rotxapea",
            "31201015": "felisa-munarriz", "31201016": "upna", "31216001": "sanguesa", "31232002": "tudela", "31232003": "tudela-ii"}
EUROPEAN = {"ES1472A": "iturrama", "ES1660A": "arguedas", "ES1661A": "tudela", "ES1662A": "funes", "ES1740A": "plaza-de-la-cruz",
            "ES1747A": "rotxapea", "ES1749A": "alsasua", "ES1755A": "sanguesa", "ES1962A": "alsasua", "ES2068A": "leitza",
            "ES2082A": "olite", "ES2094A": "tudela-ii", "ES2108A": "felisa-munarriz", "ES2168A": "upna"}
MINISTRY_NAMES = {"ALSASUA": "alsasua", "CTCC-FUNES": "funes", "CTCC-TUDELA": "tudela", "ITURRAMA": "iturrama", "LEITZA": "leitza",
                  "OLITE": "olite", "PLAZA DE LA CRUZ": "plaza-de-la-cruz", "ROTXAPEA": "rotxapea", "SANGUESA": "sanguesa"}
PREFERENCE = ["CSV PM10R", "CSV PM10", "CSV PM2.5", "AEMA"]


def half_up(value, places=0):
    return float(Decimal(repr(round(float(value), 9))).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def read_csv_series():
    """{(pollutant, station, year, version): {start_utc: value}} from the raw files, cleaned as in fnLeerCSV."""
    series = defaultdict(dict)
    for path in sorted((DATA / "raw").glob("*/*.csv")):
        year = int(path.parent.name)
        station = path.stem.rsplit("_", 1)[0]
        station = FILE_ALIAS.get(station, station)
        lines = path.read_bytes().decode("cp1252").splitlines()
        first = [line.split(";")[0].strip().strip('"') for line in lines]
        start = next(i for i, f in enumerate(first) if f == "FECHA" or f.startswith("FECHA("))
        table = list(csv.reader(lines[start:], delimiter=";"))
        for column, header in enumerate(table[0]):
            clean = header.split("(")[0].strip().upper()
            if clean.endswith("PM10R"):
                key = ("PM10", "CSV PM10R")
            elif clean.endswith("PM10"):
                key = ("PM10", "CSV PM10")
            elif clean.endswith(("PM2.5", "PM2:5")):
                key = ("PM2.5", "CSV PM2.5")
            else:
                continue
            found = defaultdict(set)
            for row in table[1:]:
                if row and row[0].strip() and column < len(row) and row[column].strip():
                    begin = dt.datetime.strptime(row[0].strip(), "%d/%m/%Y %H:%M") - HOUR
                    if begin.year == year:
                        found[begin].add(float(row[column].replace(",", ".")))
            for begin, values in found.items():
                if len(values) == 1:  # conflicting duplicates are discarded
                    series[(key[0], station, year, key[1])][begin] = values.pop()
    return series


def read_eea_series():
    """EEA hourly series and the file used for each (pollutant, station, year): the one with most hours."""
    options = defaultdict(dict)
    for path in sorted((DATA / "eea").glob("*/*.parquet")):
        national = re.search(r"SP_(31\d{6})_(\d+)_", path.name)
        european = re.search(r"SPO-(ES\d{4}A)_(\d+)_", path.name)
        code, pollutant_code = (national or european).groups()
        station = (NATIONAL if national else EUROPEAN)[code]
        pollutant = {"10": "PM10", "00005": "PM10", "9": "PM2.5", "06001": "PM2.5"}[pollutant_code]
        historical = path.parent.name == "historico"
        frame = pq.read_table(path, columns=["Start", "Value", "Validity", "AggType"]).to_pandas()
        frame = frame[(frame.Validity > 0) & (frame.AggType == "hour") & frame.Value.notna()]
        for start, value in zip(frame.Start, frame.Value):
            begin = start.to_pydatetime() - (dt.timedelta(0) if historical else HOUR)
            if begin.year < FIRST_YEAR or historical != (begin.year <= 2012):
                continue
            options[(pollutant, station, begin.year, f"{path.parent.name}/{path.name}")][begin] = float(value)
    series, files = {}, {}
    for key in sorted(options):
        short = key[:3]
        if short not in series or len(options[key]) > len(series[short]):
            series[short], files[short] = options[key], key[3]
    return series, files


def read_ministry():
    """{(pollutant, station, year): {"media": x, "dias": n, "fuente": text}} from the official files."""
    figures = {}
    for path in sorted((DATA / "miteco").glob("evaluacion_*.xlsx")):
        year = int(path.stem.split("_")[1])
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        sheet = next(name for name in book.sheetnames if name.startswith("C_F"))
        rows = book[sheet].iter_rows(values_only=True)
        header = [str(h).strip() for h in next(rows)]
        for row in rows:
            record = dict(zip(header, row))
            if "NAVARRA" not in str(record.get("CCAA", "")).upper():
                continue
            code = str(record.get("EOI_STATION_CODE") or record.get("COD_EUROPEO") or "").strip()
            station = EUROPEAN.get(code) or MINISTRY_NAMES.get(str(record.get("ESTACION") or "").strip().upper())
            what = {("PM10", "VLA", "media"): ("PM10", "media"), ("PM10", "VLD", "sup50"): ("PM10", "dias"),
                    ("PM2.5", "VLA", "media"): ("PM2.5", "media")}.get(
                tuple(str(record.get(k) or "").strip() for k in ("MAGNITUD", "VALOR_LEGISLADO", "ESTADISTICO")))
            text = str(record.get("VALOR") if record.get("VALOR") is not None else "").replace(",", ".").strip()
            if station and what and re.fullmatch(r"-?\d+(\.\d+)?", text):
                cell = figures.setdefault((what[0], station, year), {"fuente": f"evaluacion_{year}.xlsx"})
                cell[what[1]] = float(text)
    for year in (2011, 2012):
        book = xlrd.open_workbook(DATA / "miteco" / f"cuestionario_{year}.xls", on_demand=True)
        sheet = book.sheet_by_name("18")  # monitoring data on 24 h mean PM2.5
        for index in range(sheet.nrows):
            values = [str(v).strip() for v in sheet.row_values(index)]
            station = EUROPEAN.get(values[0]) if values else None
            if station:
                figures[("PM2.5", station, year)] = {"media": float(values[1]), "fuente": f"cuestionario_{year}.xls, formulario 18"}
    return figures


def read_eea_daily():
    """{(station, year): (file, [values])} from the EEA daily PM2.5 series (days as reported)."""
    series = defaultdict(dict)
    files = {}
    for path in sorted((DATA / "eea" / "e1a").glob("SP_*_9_*.parquet")):
        station = NATIONAL[path.name.split("_")[1]]
        for row in pq.read_table(path, columns=["Start", "Value", "Validity", "AggType"]).to_pylist():
            if row["AggType"] == "day" and row["Validity"] > 0 and row["Value"] is not None:
                key = (station, row["Start"].year)
                series[key][row["Start"].date()] = float(row["Value"])
                files[key] = f"e1a/{path.name}"
    return {key: (files[key], list(values.values())) for key, values in series.items()}


def sampling_rows(rows, figures):
    """PM2.5 station-years assessed with random sampling (see the module docstring)."""
    hourly_ok = {(r["Estacion"], r["Anio"]) for r in rows
                 if r["Contaminante"] == "PM2.5" and r["Origen"] not in ("Sin corregir", "No contrastado")}
    daily = read_eea_daily()
    chosen = []
    for (pollutant, station, year), figure in sorted(figures.items()):
        key = (station, year)
        if pollutant != "PM2.5" or "media" not in figure or year >= CURRENT_YEAR or key in hourly_ok or key not in daily:
            continue
        file, values = daily[key]
        mean = sum(values) / len(values)
        coverage = len(values) / (366 if calendar.isleap(year) else 365)
        if matches_ministry(pollutant, (mean, 0), figure) and coverage >= MIN_TIME_COVERAGE:
            chosen.append({"Estacion": station, "Anio": year, "FicheroAEMA": file, "Muestras": len(values),
                           "CoberturaTemporal": round(coverage, 4), "Media": round(mean, 4),
                           "MinisterioMedia": figure["media"], "MinisterioFichero": figure["fuente"]})
    return chosen


def summary(series):
    """Annual mean and number of days above 50 (daily mean of at least 18 hours, rounded)."""
    days = defaultdict(list)
    for begin, value in series.items():
        days[begin.date()].append(value)
    over = sum(half_up(sum(v) / len(v)) > 50 for v in days.values() if len(v) >= 18)
    return sum(series.values()) / len(series), over


def matches_ministry(pollutant, stats, figure):
    value = figure["media"]
    places = 0 if value == int(value) else min(len(repr(value).split(".")[1]), 2)
    if half_up(stats[0], places) != value:
        return False
    return pollutant != "PM10" or "dias" not in figure or stats[1] == figure["dias"]


def choose(pollutant, year, stats, figure):
    """Return (origin, version, reference, reason). stats = {version: (mean, days)}."""
    default = next(v for v in ("CSV PM10", "CSV PM10R", "CSV PM2.5", "AEMA") if v in stats)
    if year >= CURRENT_YEAR:
        return "No contrastado", default, "", "Año en curso: sin evaluación oficial"
    chosen, reference, reason = None, "", ""
    if figure and "media" in figure:
        reference = "Ministerio"
        chosen = next((v for v in PREFERENCE if v in stats and matches_ministry(pollutant, stats[v], figure)), None)
        reason = "Reproduce la cifra del Ministerio" if chosen else "Ninguna versión reproduce la cifra del Ministerio"
    elif year <= 2012 and "AEMA" in stats:
        reference = "AEMA"
        mean, over = stats["AEMA"]
        chosen = next(v for v in PREFERENCE if v in stats and half_up(stats[v][0]) == half_up(mean)
                      and (pollutant != "PM10" or abs(stats[v][1] - over) <= 1))
        reason = "Reproduce la serie enviada a la AEMA (sin cifra del Ministerio)"
    else:
        reason = "Sin cifra oficial con la que contrastar"
    if chosen is None:
        return "Sin corregir", default, reference, reason
    return {"CSV PM10R": "PM10R", "AEMA": "AEMA"}.get(chosen, "CSV"), chosen, reference, reason


def main():
    csv_series = read_csv_series()
    eea_series, eea_files = read_eea_series()
    figures = read_ministry()
    pairs = sorted({k[:3] for k in csv_series} | set(eea_series))
    rows, ties = [], []
    for pollutant, station, year in pairs:
        stats = {k[3]: summary(v) for k, v in csv_series.items() if k[:3] == (pollutant, station, year)}
        if (pollutant, station, year) in eea_series:
            stats["AEMA"] = summary(eea_series[(pollutant, station, year)])
        if year >= CURRENT_YEAR and not any(v.startswith("CSV") for v in stats):
            continue
        figure = figures.get((pollutant, station, year))
        origin, version, reference, reason = choose(pollutant, year, stats, figure)
        if figure and "AEMA" in stats and not matches_ministry(pollutant, stats["AEMA"], figure):
            ties.append((pollutant, station, year, figure, stats["AEMA"], origin, version))
        row = {"Contaminante": pollutant, "Estacion": station, "Anio": year, "Origen": origin, "Fuente": version,
               "FicheroAEMA": eea_files[(pollutant, station, year)] if version == "AEMA" else "", "Referencia": reference,
               "MinisterioMedia": figure.get("media", "") if figure else "", "MinisterioDias": figure.get("dias", "") if figure else "",
               "MinisterioFichero": figure["fuente"] if figure else "", "Motivo": reason}
        for name, column in (("CSV PM10", "PM10"), ("CSV PM10R", "PM10R"), ("CSV PM2.5", "PM25"), ("AEMA", "AEMA")):
            row[column + "Media"] = round(stats[name][0], 4) if name in stats else ""
            row[column + "Dias"] = stats[name][1] if name in stats else ""
        rows.append(row)

    orphan = sorted(k for k in figures if k not in set(pairs))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)

    sampled = sampling_rows(rows, figures)
    with SAMPLING.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(sampled[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(sampled)

    for pollutant in ("PM10", "PM2.5"):
        mine = [r for r in rows if r["Contaminante"] == pollutant]
        counts = defaultdict(int)
        for r in mine:
            counts[r["Origen"]] += 1
        print(f"{pollutant}: {len(mine)} station-years -> {dict(sorted(counts.items()))}")
    print("\nMinistry and EEA disagree (the Ministry prevails):")
    for pollutant, station, year, figure, stats, origin, version in ties:
        print(f"  {pollutant:5} {station:17} {year} Ministry {figure['media']:g}"
              + (f" / {figure['dias']:g} days" if "dias" in figure else "")
              + f" | EEA {stats[0]:.2f} / {stats[1]} days | -> {origin}" + (f" ({version})" if origin != "Sin corregir" else ""))
    print(f"\nMinistry figures with no series of ours ({len(orphan)}):", ", ".join(f"{s} {y} {p}" for p, s, y in orphan))
    print(f"Written: {OUTPUT} ({len(rows)} rows)")
    print(f"Written: {SAMPLING} ({len(sampled)} station-years assessed with random sampling):",
          ", ".join(f"{r['Estacion']} {r['Anio']}" for r in sampled))
    if not rows:
        sys.exit(1)


if __name__ == "__main__":
    main()
