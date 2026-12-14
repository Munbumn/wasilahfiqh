"""Skrip untuk mengunduh salinan resmi PDF Fatwa MUI & DSN-MUI ke folder data/pdfs/."""

from pathlib import Path
import sys
import requests
import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = PROJECT_ROOT / "data" / "pdfs"
PDF_DIR.mkdir(parents=True, exist_ok=True)

OFFICIAL_PDF_SOURCES = [
    (
        "MUI-24-2017_Fatwa_MUI_No_24_Tahun_2017_Bermuamalah_Media_Sosial.pdf",
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEBh70OmGehCzbBLL0O5PArLRxCNykAty2YwGGs1LRUWpmI2pbffL-_3IC-6Sr86KswxoYTI-iL9xwqlcxvQScubnbL7TYJKfUhgtwG_2CogkeLMYKgc682szt4Yx8l0xia4f6IuS0cGlW2tOTVcNmbbuzjbPUJZ6qmVjRoqE5xBhpKJHqp",
    ),
    (
        "DSN-MUI-116-2017_Fatwa_Uang_Elektronik_Syariah.pdf",
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFLTFmbZhiKhoaWKUvvbgcI3gaPb6HtFBIdlOrvAZAkfhEx_h4iexMiqskyTlBKvKDvCBef1REfws2klKO1tyo7kIxvd4hv4GWPvDl5sjemzkQTxm5B-haP99mTW6x8IDzGAlJQEuHA-X244dQGcn6lKas8kUlCHjFTYR8ITqwUw3Q=",
    ),
    (
        "DSN-MUI-117-2018_Fatwa_Layanan_Pembiayaan_Berbasis_TI_Syariah.pdf",
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE32SsxcGzEUz9QJJWUewnxzboEOynlCUBPpiL5-3SfAiiCJ76pe4aaAxtig4zP-KXarI_qOn7utCd9tBiAT_kB0J64NMI8zr19OrxH0c7ssuz1vzduPACfqMItJt7icXdgtft9OYSkoYgtK8JGzW1wBJYQD0pHtHtD6WYOLsMNrbu4VCuaMnI48BFmToKTrNv-7qvX9QOq5DNahlHkHJKCwmGhDmFNjowaunMkfF3n8z8mfaSfqONsld1ONTREBU1BL8PEqYH0mzwMDnN9SwK2J_NHOLqhlA-6",
    ),
]


def download_all() -> int:
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) WasilahFiqh/1.0"}
    success = 0
    for filename, url in OFFICIAL_PDF_SOURCES:
        dest = PDF_DIR / filename
        if dest.exists() and dest.stat().st_size > 10_000:
            with pymupdf.open(str(dest)) as doc:
                print(f"[EXIST] {filename} ({dest.stat().st_size:,} bytes, {len(doc)} halaman)")
            success += 1
            continue
        try:
            resp = requests.get(url, headers=headers, timeout=30, allow_redirects=True)
            resp.raise_for_status()
            if not resp.content.startswith(b"%PDF"):
                print(f"[SKIP] {filename}: respons bukan file PDF valid (final URL: {resp.url})")
                continue
            dest.write_bytes(resp.content)
            with pymupdf.open(str(dest)) as doc:
                pages = len(doc)
                sample_text = "".join((doc[i].get_text("text") or "") for i in range(min(pages, 3))).strip()
            print(f"[OK] {filename} ({len(resp.content):,} bytes, {pages} halaman, {len(sample_text)} char awal)")
            success += 1
        except Exception as exc:
            print(f"[ERR] {filename}: {exc}")
    return success


if __name__ == "__main__":
    count = download_all()
    print(f"\nSelesai: {count}/{len(OFFICIAL_PDF_SOURCES)} PDF resmi berhasil diunduh ke {PDF_DIR}")
    sys.exit(0 if count > 0 else 1)
