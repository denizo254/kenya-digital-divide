"""Download 2019 KPHC tables from openAFRICA (KNBS, CC-BY).

Every file is written to data/raw/ unmodified, with a SHA-256 recorded in
data/raw/MANIFEST.txt so the analysis is reproducible and the sources auditable.
"""

import hashlib
import pathlib

import requests

RAW = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BASE = "https://open.africa/dataset/9b94fe50-9d75-4b92-be00-6354c6e6cc88/resource"

SOURCES = {
    "internet_use.csv":
        f"{BASE}/4974e264-8629-4439-87aa-b4b87e975565/download/"
        "distribution-of-population-age-3-years-and-above-using-internet-county-and-sub-county-2019-censu.csv",
    "mobile_phone.csv":
        f"{BASE}/7fe4200a-cccd-41bd-b761-3d424beae754/download/"
        "distribution-of-population-age-3-years-and-above-owning-a-mobile-phone-by-area-of-residence-sex-.csv",
    "computer_use.csv":
        f"{BASE}/895ac5ef-f000-48ec-8648-9b61e4009702/download/"
        "distribution-of-population-age-3-years-and-using-desktop-computer-laptop-tablet-by-county-and-su.csv",
    "education_reached.csv":
        f"{BASE}/260a5ae1-368a-4ef5-b07e-38b029265cd2/download/"
        "distribution-of-population-age-3-years-and-above-by-highest-level-of-education-reached-2019-cens.csv",
    "electricity_lighting.csv":
        f"{BASE}/8ba910a5-c332-4765-9a76-607fe95d3849/download/"
        "percentage-distribution-of-conventional-households-by-main-type-of-lighting-fuel-county-and-sub-.csv",
    "population_by_county.csv":
        f"{BASE}/da01bf5a-61d7-43e5-9009-7b54e249e984/download/"
        "kenya-population-land-area-population-density_by_county.csv",
}

HEADERS = {"User-Agent": "Mozilla/5.0 (data-journalism portfolio; contact lelaonodenis@gmail.com)"}


def main():
    manifest = []
    for name, url in SOURCES.items():
        dest = RAW / name
        try:
            r = requests.get(url, headers=HEADERS, timeout=90)
            r.raise_for_status()
        except Exception as exc:                                  # noqa: BLE001
            print(f"FAIL  {name}: {exc}")
            manifest.append(f"FAILED\t{name}\t{url}")
            continue
        dest.write_bytes(r.content)
        digest = hashlib.sha256(r.content).hexdigest()
        print(f"OK    {name}  {len(r.content):>9,} bytes  sha256={digest[:16]}")
        manifest.append(f"{digest}\t{name}\t{url}")

    (RAW / "MANIFEST.txt").write_text(
        "2019 Kenya Population and Housing Census (KNBS), via openAFRICA. "
        "Licence: Creative Commons Attribution.\n"
        "Downloaded by src/01_download.py\n\n" + "\n".join(manifest),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
