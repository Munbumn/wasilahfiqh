"""Skema Pydantic v2 untuk kontrak REST API WasilahFiqh."""

from typing import List, Optional
from pydantic import BaseModel, Field


class CitationItem(BaseModel):
    """Representasi satu sitasi sumber fatwa (Prinsip Sanad & Tabayyun)."""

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
    kutipan_asli: str
    vector_score: float = Field(ge=0.0, le=1.0)
    lexical_score: float = Field(ge=0.0, le=1.0)
    hybrid_score: float = Field(ge=0.0, le=1.0)


class GuardrailReport(BaseModel):
    """Laporan transparan hasil evaluasi Guardrail Etika Islam pada kueri."""

    status: str = Field(
        description=(
            "ANSWERED_GROUNDED | ANSWERED_LOW_CONFIDENCE | VERIFIED_CACHE_HIT | "
            "ABSTAINED_NO_REFERENCE | ESCALATED_SENSITIVE"
        )
    )
    confidence_level: str = Field(description="HIGH | MEDIUM | LOW | REJECTED")
    top_similarity_score: float
    threshold_applied: float
    is_sensitive_topic: bool
    sensitive_reason: Optional[str] = None
    citations_verified: bool
    unverified_citations: List[str] = Field(default_factory=list)
    requires_hitl: bool
    maqashid_tags: List[str] = Field(default_factory=list)
    dalil_etika: str


class AskRequest(BaseModel):
    """Payload permintaan pertanyaan fikih dari pengguna."""

    question: str = Field(..., min_length=3, max_length=1500, description="Pertanyaan fikih dari pengguna")
    user_name: str = Field(default="Pengguna", max_length=100)
    top_k: Optional[int] = Field(default=None, ge=1, le=10)
    use_verified_cache: bool = Field(default=True, description="Gunakan jawaban terverifikasi Ustadz jika cocok")


class AskResponse(BaseModel):
    """Respons terstruktur dari Model Fatwa Hibrida WasilahFiqh."""

    query_id: int
    question: str
    answer: str
    disclaimer: str
    llm_mode_used: str
    latency_ms: float
    guardrail: GuardrailReport
    citations: List[CitationItem]
    hitl_ticket_id: Optional[int] = None
    verified_by: Optional[str] = None


class EscalateRequest(BaseModel):
    """Permintaan eskalasi manual pengguna ke Verifikator / Ustadz (HITL)."""

    query_id: Optional[int] = None
    question: str = Field(..., min_length=3, max_length=1500)
    ai_draft_answer: str = Field(default="")
    user_name: str = Field(default="Pengguna", max_length=100)
    reason: str = Field(default="Permintaan verifikasi manual oleh pengguna (Tabayyun)")


class ReviewRequest(BaseModel):
    """Keputusan Verifikator / Ustadz pada tiket Human-in-the-Loop."""

    reviewer_name: Optional[str] = Field(
        default=None,
        max_length=120,
        description="Opsional — otomatis diisi sesuai akun Ustadz yang sedang login",
    )
    action: str = Field(..., pattern="^(APPROVED|CORRECTED|REJECTED)$")
    verified_answer: str = Field(..., min_length=5, description="Jawaban final hasil verifikasi atau koreksi")
    reviewer_notes: str = Field(default="", description="Catatan dalil / rujukan tambahan dari verifikator")
    add_to_verified_cache: bool = Field(
        default=True,
        description="Simpan ke Verified Cache agar pertanyaan serupa langsung dijawab rujukan terverifikasi",
    )


class HITLTicket(BaseModel):
    """Model tiket antrean Human-in-the-Loop."""

    ticket_id: int
    query_id: Optional[int]
    question: str
    user_name: str
    ai_draft_answer: str
    escalation_reason: str
    status: str
    reviewer_name: Optional[str] = None
    verified_answer: Optional[str] = None
    reviewer_notes: Optional[str] = None
    created_at: str
    reviewed_at: Optional[str] = None


class UstadzLoginRequest(BaseModel):
    """Payload login khusus role Ustadz / Verifikator HITL."""

    username: str = Field(..., min_length=2, max_length=64)
    password: str = Field(..., min_length=3, max_length=128)


class UstadzLoginResponse(BaseModel):
    """Respons autentikasi role Ustadz."""

    token: str
    username: str
    display_name: str
    role: str


class ThreadCommentRequest(BaseModel):
    """Payload komentar interaksi antar pengguna atau Ustadz pada suatu percakapan."""

    author_name: str = Field(..., min_length=1, max_length=100)
    content: str = Field(..., min_length=2, max_length=2000)


class CorpusDocumentSummary(BaseModel):
    """Ringkasan dokumen fatwa yang terindeks di korpus."""

    fatwa_id: str
    nomor_fatwa: str
    judul: str
    lembaga: str
    tahun: int
    kategori: str
    source_type: str
    chunk_count: int
    sumber_url: str
