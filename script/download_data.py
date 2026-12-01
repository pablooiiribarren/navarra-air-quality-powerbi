"""
Download the raw air-quality CSV files published by the Government of Navarra.

Source: Open Data Navarra (datosabiertos.navarra.es), datasets
"Calidad del aire: datos de las estaciones distribuidas por Navarra para <year>".
One dataset per year, one CSV per station.

The portal runs on CKAN, so we use its standard Action API:
    /api/3/action/package_search  -> find the yearly datasets
Each dataset lists several "resources" (distributions). EVERY resource must end
up in one of two groups: an original station CSV, which has to be downloaded, or
a datastore dump (URL containing "/datastore/dump/"), a copy the portal
regenerates and that may not match the original format. Anything else, and any
station CSV that is not on disk and in the manifest at the end, makes the script
fail with exit code 1. Nothing is skipped silently.

Most original files are named "<station>_<year>.csv". Some are not (for example
"plz.-de-la-cruz_2016.csv" or "sanguesa.csv"); for those the station code comes
from the resource name through NAME_TO_CODE and the file is saved as
"<station>_<year>.csv".

Output:
    data/raw/<year>/<station>_<year>.csv
    data/raw/manifest.csv   (what was downloaded, from where, when, checksum)

Usage:
    python download_data.py --dry-run          # list expected files and what is missing
    python download_data.py                    # download missing files
    python download_data.py --years 2026 --force   # re-download a year (e.g. to refresh 2026)
"""

import argparse
import csv
import hashlib
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

# TLS certificates are verified against the operating system store (on Windows, the
# Windows certificate store). Verification stays on. Must run before importing requests.
import truststore

truststore.inject_into_ssl()

import requests  # noqa: E402

BASE_URL = "https://datosabiertos.navarra.es"
SEARCH_URL = f"{BASE_URL}/api/3/action/package_search"
SEARCH_QUERY = "calidad del aire estaciones distribuidas por Navarra"
# Title pattern of the yearly datasets; group 1 captures the year
TITLE_PATTERN = re.compile(
    r"calidad del aire.*estaciones distribuidas por navarra para (\d{4})", re.IGNORECASE
)
# Usual original file name: <station>_<year>.csv
FILE_PATTERN = re.compile(r"^([a-z0-9\-]+)_(\d{4})\.csv$", re.IGNORECASE)
# Resource names of the station files: "Datos estación <label>"
NAME_PATTERN = re.compile(r"^\s*datos\s+estaci[oó]n\s+(.+?)\s*$", re.IGNORECASE)
# Station code for the resources whose file name does not follow FILE_PATTERN.
# Codes must exist in the Power Query table AliasEstacion.
NAME_TO_CODE = {
    "olite": "olite",
    "pamplona - plaza de la cruz": "plaza-de-la-cruz",
    "sangüesa": "sanguesa",
}

HEADERS = {"User-Agent": "navarra-air-quality-portfolio/1.0 (personal data project)"}
PAUSE_SECONDS = 0.5  # be polite with a public server


def find_yearly_datasets(session):
    """Return {year: dataset_dict} for every yearly air-quality dataset."""
    params = {"q": SEARCH_QUERY, "rows": 1000}
    response = session.get(SEARCH_URL, params=params, timeout=60)
    response.raise_for_status()
    payload = response.json()
    if not payload.get("success"):
        raise RuntimeError(f"CKAN API returned an error: {payload.get('error')}")

    datasets = {}
    for package in payload["result"]["results"]:
        match = TITLE_PATTERN.search(package.get("title", ""))
        if match:
            datasets[int(match.group(1))] = package
    return datasets


def classify_resources(package, year):
    """Sort every resource of a dataset into station files, dumps and problems.

    Returns (files, dumps, problems). A resource that is neither a recognised
    station CSV nor a datastore dump is reported as a problem.
    """
    files, dumps, problems = [], [], []
    for resource in package.get("resources", []):
        url = resource.get("url", "")
        name = resource.get("name") or ""
        if "/datastore/dump/" in url:
            dumps.append(name)  # regenerated copy, not the original file
            continue
        source_name = Path(urlparse(url).path).name
        label = NAME_PATTERN.match(name)
        if (resource.get("format") or "").upper() != "CSV" or not label:
            problems.append(f"{year}: unrecognised resource '{name}' ({source_name})")
            continue
        match = FILE_PATTERN.match(source_name)
        if match and int(match.group(2)) == year:
            station, filename = match.group(1).lower(), source_name.lower()
        else:
            station = NAME_TO_CODE.get(label.group(1).lower())
            if station is None:
                problems.append(f"{year}: no station code for '{name}' ({source_name}); add it to NAME_TO_CODE")
                continue
            filename = f"{station}_{year}.csv"
        files.append(
            {
                "year": year,
                "station": station,
                "filename": filename,
                "url": url,
                "resource_id": resource.get("id", ""),
                "resource_last_modified": resource.get("last_modified") or "",
            }
        )
    names = [f["filename"] for f in files]
    for filename in sorted({n for n in names if names.count(n) > 1}):
        problems.append(f"{year}: several resources map to the same file {filename}")
    return files, dumps, problems


def find_missing(files, manifest, out_dir):
    """Expected station files that are not on disk or not recorded in the manifest."""
    missing = []
    for item in files:
        destination = out_dir / str(item["year"]) / item["filename"]
        row = manifest.get(item["filename"])
        if not destination.exists():
            missing.append(f"{item['year']}: {item['filename']} is not on disk")
        elif row is None:
            missing.append(f"{item['year']}: {item['filename']} is not in the manifest")
        elif row["resource_id"] != item["resource_id"]:
            missing.append(f"{item['year']}: {item['filename']} was downloaded from another resource "
                           f"({row['resource_id']}, catalogue has {item['resource_id']})")
    return missing


def download(session, url, destination, retries=3):
    """Download url to destination; return (bytes, sha256). Retries on network errors."""
    for attempt in range(1, retries + 1):
        try:
            response = session.get(url, timeout=120)
            response.raise_for_status()
            content = response.content  # raw bytes: no decoding, no re-encoding
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
            return len(content), hashlib.sha256(content).hexdigest()
        except requests.RequestException as error:
            if attempt == retries:
                raise
            print(f"  retry {attempt}/{retries - 1} after error: {error}")
            time.sleep(2 * attempt)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default="data/raw", help="output folder (default: data/raw)")
    parser.add_argument("--years", nargs="*", type=int, help="only these years (default: all)")
    parser.add_argument("--force", action="store_true", help="re-download files that already exist")
    parser.add_argument("--dry-run", action="store_true", help="list files without downloading")
    args = parser.parse_args()

    out_dir = Path(args.out)
    session = requests.Session()
    session.headers.update(HEADERS)

    datasets = find_yearly_datasets(session)
    if not datasets:
        sys.exit("No yearly datasets found. Check SEARCH_QUERY / TITLE_PATTERN against the portal.")
    years = sorted(y for y in datasets if not args.years or y in args.years)
    print(f"Datasets found for years: {sorted(datasets)}")

    files, problems = [], []
    for year in years:
        found, dumps, year_problems = classify_resources(datasets[year], year)
        stations = ", ".join(f["station"] for f in found)
        total = len(datasets[year].get("resources", []))
        print(f"{year}: {total} resources = {len(found)} station files + {len(dumps)} dumps "
              f"+ {total - len(found) - len(dumps)} unrecognised -> {stations}")
        files.extend(found)
        problems.extend(year_problems)

    manifest_path = out_dir / "manifest.csv"
    manifest = {}
    if manifest_path.exists():
        with manifest_path.open(newline="", encoding="utf-8") as fh:
            manifest = {row["filename"]: row for row in csv.DictReader(fh)}

    # Years or files we already have but the catalogue no longer lists
    expected = {f["filename"] for f in files}
    for filename, row in sorted(manifest.items()):
        year = int(row["year"])
        if args.years and year not in args.years:
            continue
        if year not in datasets:
            problems.append(f"{year}: the dataset is gone from the catalogue ({filename} is in the manifest)")
        elif filename not in expected:
            problems.append(f"{year}: {filename} is in the manifest but not in the catalogue")
    for year in args.years or []:
        if year not in datasets:
            problems.append(f"{year}: no dataset found in the catalogue")

    if args.dry_run:
        missing = find_missing(files, manifest, out_dir)
        print(f"\nDry run: {len(files)} station files expected in {out_dir}/, {len(missing)} missing")
        report(missing + problems)
        return

    downloaded = skipped = failed = 0
    for item in files:
        destination = out_dir / str(item["year"]) / item["filename"]
        if destination.exists() and not args.force:
            skipped += 1
            continue
        try:
            size, sha = download(session, item["url"], destination)
        except requests.RequestException as error:
            print(f"  FAILED {item['filename']}: {error}")
            failed += 1
            continue
        manifest[item["filename"]] = {
            **item,
            "downloaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "bytes": size,
            "sha256": sha,
        }
        downloaded += 1
        print(f"  ok {item['filename']} ({size:,} bytes)")
        time.sleep(PAUSE_SECONDS)

    if manifest:
        out_dir.mkdir(parents=True, exist_ok=True)
        fields = ["year", "station", "filename", "url", "resource_id",
                  "resource_last_modified", "downloaded_at_utc", "bytes", "sha256"]
        with manifest_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            for row in sorted(manifest.values(), key=lambda r: (int(r["year"]), r["station"])):
                writer.writerow({k: row.get(k, "") for k in fields})

    print(f"\nDownloaded: {downloaded} | skipped (already present): {skipped} | failed: {failed}")
    print(f"Manifest: {manifest_path}")
    missing = find_missing(files, manifest, out_dir)
    print(f"Completeness: {len(files) - len(missing)} of {len(files)} station files in the catalogue are present")
    report(missing + problems)


def report(problems):
    """Print the problems and stop with exit code 1 if there is any."""
    if problems:
        print("\nINCOMPLETE:")
        for problem in problems:
            print(f"  - {problem}")
        sys.exit(1)
    print("Complete: every resource of every dataset is accounted for.")


if __name__ == "__main__":
    main()
