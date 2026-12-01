"""
Download the PM10 and PM2.5 series that Spain reported to the European Environment Agency (EEA)
for the stations of Navarra.

Source: EEA Air Quality Download Service (https://eeadmz1-downloads-webapp.azurewebsites.net/),
Parquet files. Licence: CC BY 4.0 - the EEA must be acknowledged as the original source.
    dataset 2  E1a, verified data reported from 2013    -> data/eea/e1a/        (timestamps in UTC+1)
    dataset 3  historical AirBase data, until 2012      -> data/eea/historico/  (timestamps in UTC)

The script asks the service for the full list of Spanish files, keeps those of the Navarra sampling
points and fails (exit code 1) if any of them is not on disk and in the manifest at the end.

Usage:
    python download_eea.py              # download missing files
    python download_eea.py --force      # download everything again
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

SERVICE = "https://eeadmz1-downloads-api-appservice.azurewebsites.net/ParquetFile/urls"
DATASETS = {2: "e1a", 3: "historico"}
POLLUTANTS = ["PM10", "PM2.5"]
# Navarra sampling points: national code (province 31) or European station code
NAVARRA = re.compile(r"^(SP_31\d{6}_|SPO-ES(1472|1660|1661|1662|1740|1747|1749|1755|1962|2068|2082|2094|2108|2168)A_)")
HEADERS = {"User-Agent": "navarra-air-quality-portfolio/1.0 (personal data project)"}
FIELDS = ["dataset", "pollutant", "filename", "url", "downloaded_at_utc", "bytes", "sha256"]


def list_files(session):
    """Return {relative_path: item} for every Navarra file offered by the service."""
    files = {}
    for dataset, folder in DATASETS.items():
        for pollutant in POLLUTANTS:
            body = {"countries": ["ES"], "cities": [], "pollutants": [pollutant], "dataset": dataset, "source": "API"}
            response = session.post(SERVICE, json=body, timeout=300)
            response.raise_for_status()
            urls = [line.strip() for line in response.content.decode("utf-8-sig").splitlines() if line.startswith("http")]
            found = [u for u in urls if NAVARRA.match(Path(urlparse(u).path).name)]
            print(f"dataset {dataset} {pollutant}: {len(urls)} Spanish files, {len(found)} from Navarra")
            if not found:
                sys.exit(f"INCOMPLETE: no Navarra files for dataset {dataset}, {pollutant}")
            for url in found:
                name = Path(urlparse(url).path).name
                files[f"{folder}/{name}"] = {"dataset": dataset, "pollutant": pollutant, "filename": f"{folder}/{name}", "url": url}
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default="data/eea", help="output folder (default: data/eea)")
    parser.add_argument("--force", action="store_true", help="re-download files that already exist")
    args = parser.parse_args()
    out_dir = Path(args.out)
    session = requests.Session()
    session.headers.update(HEADERS)

    expected = list_files(session)
    manifest_path = out_dir / "manifest.csv"
    manifest = {}
    if manifest_path.exists():
        with manifest_path.open(newline="", encoding="utf-8") as fh:
            manifest = {row["filename"]: row for row in csv.DictReader(fh)}

    failed = []
    for key, item in sorted(expected.items()):
        destination = out_dir / key
        if destination.exists() and key in manifest and not args.force:
            continue
        try:
            response = session.get(item["url"], timeout=300)
            response.raise_for_status()
        except requests.RequestException as error:
            failed.append(f"{key}: {error}")
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(response.content)
        manifest[key] = {**item, "downloaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         "bytes": len(response.content), "sha256": hashlib.sha256(response.content).hexdigest()}
        print(f"  ok {key} ({len(response.content):,} bytes)")
        time.sleep(0.3)

    out_dir.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for key in sorted(manifest):
            writer.writerow({k: manifest[key].get(k, "") for k in FIELDS})

    problems = failed[:]
    for key in sorted(expected):
        destination = out_dir / key
        if not destination.exists() or key not in manifest:
            problems.append(f"{key} is missing")
        elif hashlib.sha256(destination.read_bytes()).hexdigest() != manifest[key]["sha256"]:
            problems.append(f"{key} differs from the manifest")
    problems += [f"{key} is in the manifest but the service no longer lists it" for key in sorted(manifest) if key not in expected]
    print(f"\n{len(expected)} files expected in {out_dir}/")
    if problems:
        print("INCOMPLETE:", *problems, sep="\n  - ")
        sys.exit(1)
    print("Complete.")


if __name__ == "__main__":
    main()
