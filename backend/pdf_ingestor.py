"""Modul Ingestion Dokumen Fatwa (JSON Terkurasi + PDF Resmi MUI via PyMuPDF)."""

from dataclasses import dataclass, asdict
import json
from pathlib import Path
import re
from typing import Any, Dict, List

import pymupdf

from backend.config import settings


@dataclass
class FatwaChunk:
    """Satu potongan teks fatwa dengan metadata sitasi lengkap."""

    chunk_id: str
    fatwa_id: str
    nomor_fatwa: str
    judul: str
    lembaga: str
    tahun: int
    halaman: int
    bagian: str
    kategori: str
    sumber_url: str
    dalil_utama: str
    source_type: str  # "json_corpus" | "pdf_document"
    text: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FatwaChunk":
        return cls(**data)


def split_text_with_overlap(text: str, chunk_size: int = 850, overlap: int = 150) -> List[str]:
    """Memecah teks panjang menjadi beberapa potongan dengan overlap agar konteks hukum tidak terputus."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: List[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        # Usahakan memotong di akhir kalimat/spasi agar rapi
        if end < len(cleaned):
            last_period = cleaned.rfind(". ", start + chunk_size // 2, end)
            if last_period != -1:
                end = last_period + 1
            else:
                last_space = cleaned.rfind(" ", start + chunk_size // 2, end)
                if last_space != -1:
                    end = last_space
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(cleaned):
            break
        start = max(end - overlap, start + 1)
    return chunks


def load_json_corpus(json_path: Path) -> List[FatwaChunk]:
    """Memuat korpus fatwa terkurasi dari file JSON."""
    if not json_path.exists():
        return []

    raw_data = json.loads(json_path.read_text(encoding="utf-8"))
    chunks: List[FatwaChunk] = []

    for doc in raw_data:
        fatwa_id = doc["fatwa_id"]
        nomor_fatwa = doc["nomor_fatwa"]
        judul = doc["judul"]
        tahun = int(doc.get("tahun", 0))
        lembaga = doc.get("lembaga", "Majelis Ulama Indonesia")
        kategori = doc.get("kategori", "Fikih Kontemporer")
        sumber_url = doc.get("sumber_url", "https://mui.or.id/produk/fatwa/")
        dalil_utama = doc.get("dalil_utama", "-")

        for sec_idx, sec in enumerate(doc.get("sections", []), start=1):
            halaman = int(sec.get("halaman", 1))
            bagian = sec.get("bagian", f"Bagian {sec_idx}")
            teks = sec.get("teks", "").strip()
            for sub_idx, piece in enumerate(
                split_text_with_overlap(teks, settings.chunk_size, settings.chunk_overlap),
                start=1,
            ):
                chunks.append(
                    FatwaChunk(
                        chunk_id=f"{fatwa_id}-s{sec_idx}-c{sub_idx}",
                        fatwa_id=fatwa_id,
                        nomor_fatwa=nomor_fatwa,
                        judul=judul,
                        lembaga=lembaga,
                        tahun=tahun,
                        halaman=halaman,
                        bagian=bagian,
                        kategori=kategori,
                        sumber_url=sumber_url,
                        dalil_utama=dalil_utama,
                        source_type="json_corpus",
                        text=piece,
                    )
                )
    return chunks


def _infer_pdf_metadata(pdf_path: Path, first_page_text: str) -> Dict[str, Any]:
    """Ekstraksi metadata dasar dari nama file PDF dan teks halaman pertama."""
    stem = pdf_path.stem.replace("_", " ").replace("-", " ").strip()
    year_match = re.search(r"(19|20)\d{2}", stem) or re.search(r"(19|20)\d{2}", first_page_text[:800])
    tahun = int(year_match.group(0)) if year_match else 2024

    fatwa_no_match = re.search(
        r"fatwa\s+(?:dsn[-\s]?)?mui\s+no(?:mor)?\.?\s*[\w/\.-]+(?:\s+tahun\s+\d{4})?",
        first_page_text,
        re.IGNORECASE,
    )
    nomor_fatwa = fatwa_no_match.group(0).strip() if fatwa_no_match else f"Dokumen Fatwa PDF: {stem}"

    # Deteksi fatwa_id kanonik dari awalan nama file (mis. MUI-24-2017_..., DSN-MUI-116-2017_...)
    canonical_match = re.match(r"^((?:DSN-)?MUI-[A-Z0-9-]+?)(?:_|$)", pdf_path.stem, re.IGNORECASE)
    if canonical_match:
        fatwa_id = canonical_match.group(1).upper()
        lembaga = (
            "Dewan Syariah Nasional MUI (DSN-MUI)"
            if fatwa_id.startswith("DSN-MUI")
            else "Komisi Fatwa Majelis Ulama Indonesia (MUI)"
        )
    else:
        fatwa_id = "PDF-" + re.sub(r"[^A-Za-z0-9]+", "-", pdf_path.stem).strip("-").upper()[:36]
        lembaga = "Dokumen PDF Terkurasi (MUI / DSN-MUI)"

    return {
        "fatwa_id": fatwa_id,
        "nomor_fatwa": nomor_fatwa,
        "judul": stem,
        "tahun": tahun,
        "lembaga": lembaga,
        "kategori": "Dokumen Fatwa PDF Resmi",
        "sumber_url": f"file://data/pdfs/{pdf_path.name}",
        "dalil_utama": "Merujuk pada naskah PDF fatwa resmi MUI/DSN-MUI.",
    }


def load_pdf_file(pdf_path: Path) -> List[FatwaChunk]:
    """Membaca satu file PDF Fatwa menggunakan PyMuPDF sambil menjaga nomor halaman untuk sitasi."""
    chunks: List[FatwaChunk] = []
    with pymupdf.open(str(pdf_path)) as doc:
        if len(doc) == 0:
            return []
        first_page_text = doc[0].get_text("text") or ""
        meta = _infer_pdf_metadata(pdf_path, first_page_text)

        for page_num in range(len(doc)):
            page_text = (doc[page_num].get_text("text") or "").strip()
            # Lewati halaman kosong atau hanya berisi nomor halaman
            if len(re.sub(r"\s+", "", page_text)) < 25:
                continue
            pieces = split_text_with_overlap(page_text, settings.chunk_size, settings.chunk_overlap)
            for idx, piece in enumerate(pieces, start=1):
                chunks.append(
                    FatwaChunk(
                        chunk_id=f"PDF-{meta['fatwa_id']}-p{page_num + 1}-c{idx}",
                        fatwa_id=meta["fatwa_id"],
                        nomor_fatwa=meta["nomor_fatwa"],
                        judul=meta["judul"],
                        lembaga=meta["lembaga"],
                        tahun=meta["tahun"],
                        halaman=page_num + 1,
                        bagian=f"Halaman {page_num + 1} (PDF Resmi)",
                        kategori=meta["kategori"],
                        sumber_url=meta["sumber_url"],
                        dalil_utama=meta["dalil_utama"],
                        source_type="pdf_document",
                        text=piece,
                    )
                )
    return chunks


def load_all_corpus_chunks(
    json_path: Path | None = None,
    pdf_dir: Path | None = None,
) -> List[FatwaChunk]:
    """Menggabungkan seluruh potongan dari korpus JSON dan folder PDF Fatwa."""
    target_json = json_path or settings.corpus_json_path
    target_pdf_dir = pdf_dir or settings.pdf_dir

    all_chunks = load_json_corpus(target_json)
    if target_pdf_dir.exists():
        for pdf_file in sorted(target_pdf_dir.glob("*.pdf")):
            all_chunks.extend(load_pdf_file(pdf_file))
    return all_chunks
