"""Download the published source documents KisanCert calibrates against.

The PDFs are large (about 70 MB together) and are Government of India
publications, so they are not committed. The extracted tables in
``data/real/*.csv`` are committed, and ``src/data/extract_real.py``
re-derives them from these PDFs, so anyone can check the numbers.

Run:  python3 -m src.data.fetch_real
"""
from __future__ import annotations

import hashlib
import os
import ssl
import urllib.request

RAW_DIR = os.path.join("data", "real", "raw")

SOURCES = [
    {
        "name": "nss_report_587_sas_2019.pdf",
        "title": ("NSS Report No. 587: Situation Assessment of Agricultural "
                  "Households and Land and Livestock Holdings of Households in "
                  "Rural India, 2019 (NSS 77th round)"),
        "publisher": "National Statistical Office, MoSPI, Government of India",
        "url": "https://mospi.gov.in/sites/default/files/publication_reports/Report_587m_0.pdf",
        "min_bytes": 50_000_000,
    },
    {
        "name": "agcensus_2015_16_all_india_report.pdf",
        "title": ("Agriculture Census 2015-16 (Phase-I), All India Report on "
                  "Number and Area of Operational Holdings"),
        "publisher": ("Agriculture Census Division, Department of Agriculture, "
                      "Co-operation & Farmers Welfare, Government of India"),
        # Mirrored in the FAO World Census of Agriculture collection; the
        # agcensus.nic.in original is frequently unreachable from outside India.
        "url": ("https://www.fao.org/fileadmin/templates/ess/ess_test_folder/"
                "World_Census_Agriculture/WCA_2020/WCA_2020_new_doc/"
                "IND_REP_ENG_2015_2016.pdf"),
        "min_bytes": 10_000_000,
    },
]


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(src: dict) -> None:
    path = os.path.join(RAW_DIR, src["name"])
    if os.path.exists(path) and os.path.getsize(path) >= src["min_bytes"]:
        print(f"  have  {src['name']}  ({os.path.getsize(path):,} bytes)")
        return
    print(f"  get   {src['name']}")
    print(f"        {src['url']}")
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE           # several .gov.in hosts chain badly
    req = urllib.request.Request(src["url"], headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300, context=ctx) as r, \
            open(path, "wb") as f:
        f.write(r.read())
    size = os.path.getsize(path)
    if size < src["min_bytes"]:
        os.remove(path)
        raise SystemExit(f"{src['name']}: got {size} bytes, expected "
                         f">= {src['min_bytes']}. Download the PDF by hand from "
                         f"{src['url']} into {RAW_DIR}/.")
    print(f"        {size:,} bytes  sha256={sha256(path)[:16]}...")


def main() -> None:
    os.makedirs(RAW_DIR, exist_ok=True)
    print("Fetching published source documents")
    for src in SOURCES:
        fetch(src)
    print("\nNext: python3 -m src.data.extract_real")


if __name__ == "__main__":
    main()
