"""
Modul Source Citation Tracking & Verifikasi Sanad (Prinsip Digital Tabayyun).

Memastikan setiap jawaban AI dapat dilacak langsung ke nomor fatwa, halaman,
dan kutipan asli (verbatim), serta memverifikasi bahwa LLM tidak memalsukan sitasi.
"""

import re
from typing import List, Set, Tuple

from backend.schemas import CitationItem
from backend.vector_store import RetrievalHit

# Mencocokkan pola tag sitasi seperti [MUI-24-2017, hlm. 6] atau [DSN-MUI-116-2017, hlm. 4]
CITATION_TAG_REGEX = re.compile(r"\[([A-Z0-9][A-Z0-9\-]+)(?:,\s*hlm\.?\s*\d+)?\]")


def hits_to_citations(hits: List[RetrievalHit], min_score: float = 0.15) -> List[CitationItem]:
    """Mengonversi hasil retrieval FAISS+BM25 menjadi objek CitationItem terstruktur."""
    citations: List[CitationItem] = []
    for hit in hits:
        if hit.hybrid_score < min_score and citations:
            continue
        c = hit.chunk
        citations.append(
            CitationItem(
                chunk_id=c.chunk_id,
                fatwa_id=c.fatwa_id,
                nomor_fatwa=c.nomor_fatwa,
                judul=c.judul,
                lembaga=c.lembaga,
                tahun=c.tahun,
                halaman=c.halaman,
                bagian=c.bagian,
                kategori=c.kategori,
                sumber_url=c.sumber_url,
                dalil_utama=c.dalil_utama,
                kutipan_asli=c.text,
                vector_score=hit.vector_score,
                lexical_score=hit.lexical_score,
                hybrid_score=hit.hybrid_score,
            )
        )
    return citations


def verify_citations_in_answer(
    answer_text: str,
    citations: List[CitationItem],
) -> Tuple[bool, List[str], List[str]]:
    """
    Memverifikasi integritas sitasi (sanad) pada teks jawaban LLM:
    - Mengekstrak seluruh tag [FATWA_ID, ...] di jawaban.
    - Memastikan tidak ada FATWA_ID fiktif yang tidak termasuk dalam hasil retrieval.
    - Mengembalikan: (is_valid, found_valid_ids, unverified_ids).
    """
    allowed_ids: Set[str] = {c.fatwa_id for c in citations}
    mentioned_ids = CITATION_TAG_REGEX.findall(answer_text)

    if not mentioned_ids:
        # Jika jawaban tidak mencantumkan sitasi eksplisit sama sekali, dianggap belum terverifikasi sitasinya
        return False, [], ["NO_EXPLICIT_CITATION_FOUND"]

    valid_found: List[str] = []
    unverified: List[str] = []
    for cid in mentioned_ids:
        if cid in allowed_ids:
            if cid not in valid_found:
                valid_found.append(cid)
        else:
            if cid not in unverified:
                unverified.append(cid)

    return len(unverified) == 0 and len(valid_found) > 0, valid_found, unverified
