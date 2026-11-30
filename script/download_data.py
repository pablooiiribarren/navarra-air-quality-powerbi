"""
Download the raw air-quality CSV files published by the Government of Navarra.

Source: Open Data Navarra (datosabiertos.navarra.es), datasets
"Calidad del aire: datos de las estaciones distribuidas por Navarra para <year>".
One dataset per year, one CSV per station.

The portal runs on CKAN, so we use its standard Action API:
    /api/3/action/package_search  -> find the yearly datasets
Each dataset lists several "resources" (distributions). We keep only the
ORIGINAL uploaded CSV (URL ends in "<station>_<year>.csv") and skip the
datastore dumps (URLs containing "/datastore/dump/"), which are files the
portal regenerates and may not match the original format.

Output:
    data/raw/<year>/<station>_<year>.csv
    data/raw/manifest.csv   (what was downloaded, from where, when, checksum)

Usage:
    python download_data.py --dry-run          # list what would be downloaded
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

import requests

BASE_URL = "https://datosabiertos.navarra.es"
SEARCH_URL = f"{BASE_URL}/api/3/action/package_search"
SEARCH_QUERY = "calidad del aire estaciones distribuidas por Navarra"
# Title pattern of the yearly datasets; group 1 captures the year
TITLE_PATTERN = re.compile(
    r"calidad del aire.*estaciones distribuidas por navarra para (\d{4})", re.IGNORECASE
)
# Original file name pattern: <station>_<year>.csv
FILE_PATTERN = re.compile(r"^([a-z0-9\-]+)_(\d{4})\.csv$", re.IGNORECASE)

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


def pick_original_csvs(package, year):
    """From a dataset's resources, keep only the original <station>_<year>.csv files."""
    picked = []
    for resource in package.get("resources", []):
        url = resource.get("url", "")
        if "/datastore/dump/" in url:
            continue  # regenerated copy, not the original file
        filename = Path(urlparse(url).path).name
        match = FILE_PATTERN.match(filename)
        if not match:
            continue
        if int(match.group(2)) != year:
            print(f"  ! year mismatch, skipped: {filename} in dataset {year}")
            continue
        picked.append(
            {
                "year": year,
                "station": match.group(1).lower(),
                "filename": filename.lower(),
                "url": url,
                "resource_id": resource.get("id", ""),
                "resource_last_modified": resource.get("last_modified") or "",
            }
        )
    return picked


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

    files = []
    for year in years:
        picked = pick_original_csvs(datasets[year], year)
        stations = ", ".join(f["station"] for f in picked)
        print(f"{year}: {len(picked)} files -> {stations}")
        files.extend(picked)

    if args.dry_run:
        print(f"\nDry run: {len(files)} files would be downloaded to {out_dir}/")
        return

    manifest_path = out_dir / "manifest.csv"
    manifest = {}
    if manifest_path.exists():
        with manifest_path.open(newline="", encoding="utf-8") as fh:
            manifest = {row["filename"]: row for row in csv.DictReader(fh)}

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


if __name__ == "__main__":
    main()
