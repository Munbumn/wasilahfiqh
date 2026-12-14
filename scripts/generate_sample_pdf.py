"""Skrip opsional untuk membuat contoh file PDF Fatwa di data/pdfs/ guna menguji pipeline PyMuPDF."""

from pathlib import Path
import sys

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import settings


def main() -> None:
    settings.pdf_dir.mkdir(parents=True, exist_ok=True)
    out_path = settings.pdf_dir / "Contoh_Ringkasan_Fatwa_DSN_MUI_116_2017_Uang_Elektronik.pdf"

    doc = pymupdf.open()
    page = doc.new_page()
    text = (
        "FATWA DSN-MUI NO. 116/DSN-MUI/IX/2017\n"
        "TENTANG UANG ELEKTRONIK SYARIAH\n\n"
        "Dokumen Contoh Uji Ingestion PyMuPDF (WasilahFiqh).\n\n"
        "Ketentuan Hukum Ringkas:\n"
        "1. Uang elektronik syariah diperbolehkan sebagai alat pembayaran digital.\n"
        "2. Akad antara penerbit dan pemegang menggunakan akad wadi'ah atau qardh.\n"
        "3. Penyelenggaraan wajib terhindar dari riba, gharar, maysir, tadlis, risywah, dan israf.\n"
        "4. Biaya layanan administrasi dapat dikenakan berdasarkan prinsip ijarah secara riil dan wajar.\n"
    )
    page.insert_text((50, 72), text, fontsize=11)
    doc.save(str(out_path))
    doc.close()
    print(f"[OK] File contoh PDF berhasil dibuat di: {out_path}")


if __name__ == "__main__":
    main()
