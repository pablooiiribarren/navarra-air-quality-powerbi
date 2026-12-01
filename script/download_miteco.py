"""
Download the official air-quality assessments published by the Spanish Ministry (MITECO).

Source: page "Histórico de la calidad del aire en España". Reuse is allowed citing the source.
    2011-2012  EU questionnaire (.xls)             -> data/miteco/cuestionario_<year>.xls
    2013-...   annual assessment spreadsheet       -> data/miteco/evaluacion_<year>.xlsx

The script fails (exit code 1) if any year between 2011 and the latest one published is missing.

Usage:
    python download_miteco.py              # download missing files
    python download_miteco.py --force      # download everything again
"""

import argparse
import csv
import hashlib
import html
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote

# TLS certificates are verified against the operating system store (on Windows, the
# Windows certificate store). Verification stays on. Must run before importing requests.
import truststore

truststore.inject_into_ssl()

import requests  # noqa: E402

BASE = "https://www.miteco.gob.es"
INDEX = (BASE + "/en/calidad-y-evaluacion-ambiental/temas/atmosfera-y-calidad-del-aire/"
         "evaluacion-y-datos-de-calidad-del-aire/datos/historico_calidad_aire.html")
HEADERS = {"User-Agent": "navarra-air-quality-portfolio/1.0 (personal data project)"}
FIRST_YEAR = 2011
FIELDS = ["year", "filename", "url", "downloaded_at_utc", "bytes", "sha256"]


def list_files(session):
    """Return {year: item} with the assessment file of each year, from the index page."""
    response = session.get(INDEX, timeout=120)
    response.raise_for_status()
    files = {}
    for link in re.findall(r'href="([^"]+\.xlsx?)"', response.content.decode("utf-8")):
        path = unquote(html.unescape(link))
        name = path.rsplit("/", 1)[1].lower()
        questionnaire = re.match(r"questionnaire_year_(201[12])_", name)
        assessment = re.search(r"evalua[^/]*(?:españa|espana)_(20\d\d)", name)
        if questionnaire:
            year, filename = int(questionnaire.group(1)), f"cuestionario_{questionnaire.group(1)}.xls"
        elif assessment and name.endswith(".xlsx") and "verano" not in name and int(assessment.group(1)) >= 2013:
            year, filename = int(assessment.group(1)), f"evaluacion_{assessment.group(1)}.xlsx"
        else:
            continue
        if year in files:
            sys.exit(f"INCOMPLETE: two files for {year}: {files[year]['url']} and {path}")
        files[year] = {"year": year, "filename": filename, "url": BASE + quote(path)}
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default="data/miteco", help="output folder (default: data/miteco)")
    parser.add_argument("--force", action="store_true", help="re-download files that already exist")
    args = parser.parse_args()
    out_dir = Path(args.out)
    session = requests.Session()
    session.headers.update(HEADERS)

    files = list_files(session)
    if not files:
        sys.exit("INCOMPLETE: no assessment files found on the index page")
    gaps = [y for y in range(FIRST_YEAR, max(files) + 1) if y not in files]
    print(f"Years offered: {sorted(files)}")

    manifest_path = out_dir / "manifest.csv"
    manifest = {}
    if manifest_path.exists():
        with manifest_path.open(newline="", encoding="utf-8") as fh:
            manifest = {row["filename"]: row for row in csv.DictReader(fh)}

    problems = [f"no file offered for {y}" for y in gaps]
    for year, item in sorted(files.items()):
        destination = out_dir / item["filename"]
        if destination.exists() and item["filename"] in manifest and not args.force:
            continue
        try:
            response = session.get(item["url"], timeout=300)
            response.raise_for_status()
        except requests.RequestException as error:
            problems.append(f"{year}: {error}")
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(response.content)
        manifest[item["filename"]] = {**item, "downloaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                      "bytes": len(response.content), "sha256": hashlib.sha256(response.content).hexdigest()}
        print(f"  ok {item['filename']} ({len(response.content):,} bytes)")
        time.sleep(0.5)

    out_dir.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for name in sorted(manifest):
            writer.writerow({k: manifest[name].get(k, "") for k in FIELDS})

    for item in files.values():
        destination = out_dir / item["filename"]
        if not destination.exists() or item["filename"] not in manifest:
            problems.append(f"{item['filename']} is missing")
        elif hashlib.sha256(destination.read_bytes()).hexdigest() != manifest[item["filename"]]["sha256"]:
            problems.append(f"{item['filename']} differs from the manifest")
    print(f"\n{len(files)} files expected in {out_dir}/")
    if problems:
        print("INCOMPLETE:", *problems, sep="\n  - ")
        sys.exit(1)
    print("Complete.")


if __name__ == "__main__":
    main()
