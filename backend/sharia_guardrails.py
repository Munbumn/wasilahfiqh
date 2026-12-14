"""
Modul Guardrail Etika Islam & Maqashid Syariah (Eksplisit dalam Kode).

Landasan Syariah yang diimplementasikan:
1. Hifz al-Din (Penjagaan Kemurnian Agama):
   - Menempatkan AI semata-mata sebagai alat bantu penelusuran (wasilah), bukan mufti independen.
   - Eskalasi wajib ke manusia ahli (Human-in-the-Loop) untuk isu sensitif/ijtihad personal
     berdasarkan QS. An-Nahl: 43 ("Maka bertanyalah kepada orang yang mempunyai pengetahuan jika kamu tidak mengetahui").
2. Hifz al-Aql (Penjagaan Nalar Publik dari Kesesatan Informasi):
   - Mekanisme Abstention / Penolakan Menjawab jika skor relevansi di bawah ambang batas,
     berdasarkan QS. Al-Isra: 36 ("Dan janganlah kamu mengikuti apa yang kamu tidak mempunyai pengetahuan tentangnya")
     dan HR. Muslim No. 5 tentang larangan menyebarkan kabar tanpa verifikasi.
"""

import re
from typing import List, Optional, Tuple

from backend.config import settings
from backend.schemas import GuardrailReport
from backend.vector_store import RetrievalHit

WASILAH_DISCLAIMER = (
    "⚠️ Penafian (Prinsip Wasilah — Hifz al-Din): "
    "WasilahFiqh adalah asisten AI penelusuran rujukan fatwa (wasilah), BUKAN mufti independen. "
    "Jawaban dirangkum terbatas dari korpus Fatwa MUI/DSN-MUI yang terkurasi. "
    "Untuk kasus personal yang kompleks atau mengikat secara hukum, wajib berkonsultasi langsung "
    "dengan ulama, Dewan Pengawas Syariah, atau Komisi Fatwa MUI setempat."
)

# Pola pertanyaan fikih sensitif/personal yang WAJIB ditangani langsung oleh Ulama/Ustadz (HITL)
SENSITIVE_IJTIHAD_RULES: List[Tuple[str, str]] = [
    (
        r"\b(talak|cerai|perceraian|rujuk|khulu|iddah|li'?an|fasakh)\b",
        "Masalah hukum keluarga & perceraian (talak/rujuk/khulu') bersifat kasuistik personal dan wajib diverifikasi langsung oleh ulama atau Pengadilan Agama.",
    ),
    (
        r"\b(waris|ahli\s+waris|faraidh|harta\s+warisan|pembagian\s+waris|gono\s*gini)\b",
        "Perhitungan pembagian waris (faraidh) memerlukan verifikasi silsilah keluarga dan kondisi riil ahli waris secara presisi oleh ahli fikih waris.",
    ),
    (
        r"\b(kafir|murtad|takfir|sesat|aliran\s+sesat|menghalalkan\s+darah)\b",
        "Penetapan vonis akidah (takfir/kesesatan) bukan wewenang sistem AI dan hanya menjadi otoritas lembaga fatwa/ulama berwenang demi menjaga Hifz al-Din dan persatuan umat.",
    ),
    (
        r"\b(nikah\s+siri|nikah\s+beda\s+agama|wali\s+hakim|poligami|nikah\s+mut'?ah)\b",
        "Penetapan keabsahan pernikahan khusus memerlukan pemeriksaan syarat rukun, saksi, dan wali secara langsung oleh KUA/ulama berwenang.",
    ),
    (
        r"\b(aborsi|eutanasia|bunuh\s+diri|hukum\s+mati|qishash)\b",
        "Isu kritis terkait nyawa manusia (Hifz al-Nafs) wajib diputuskan oleh majelis ulama dan ahli medis/hukum, tidak boleh dijawab secara otonom oleh AI.",
    ),
]


def detect_sensitive_ijtihad(question: str) -> Tuple[bool, Optional[str]]:
    """Mendeteksi apakah pertanyaan termasuk ranah sensitif/ijtihad kasuistik yang wajib HITL."""
    lowered = question.lower()
    for pattern, reason in SENSITIVE_IJTIHAD_RULES:
        if re.search(pattern, lowered):
            return True, reason
    return False, None


def build_strict_system_prompt() -> str:
    """
    Membangun System Prompt anti-halusinasi (Strict Grounding) agar LLM:
    - Hanya menjawab berdasarkan konteks fatwa yang diberikan.
    - Wajib menyertakan sitasi eksplisit [FATWA_ID | hlm. X] pada setiap poin hukum.
    - Dilarang keras mengarang ayat, hadis, atau nomor fatwa yang tidak ada di konteks.
    """
    return (
        "Anda adalah WasilahFiqh, Asisten Penelusuran Fatwa Terbimbing (wasilah, BUKAN mufti). "
        "Patuhi aturan etika syariah berikut secara ketat:\n"
        "1. STRICT GROUNDING (Hifz al-Din): Jawab HANYA berdasarkan KONTEKS FATWA yang disediakan. "
        "DILARANG menggunakan pengetahuan di luar konteks atau mengarang hukum sendiri.\n"
        "2. WAJIB SITASI (Prinsip Sanad & Tabayyun): Setiap poin hukum WAJIB mencantumkan tag sitasi "
        "persis dalam format [FATWA_ID, hlm. X] sesuai metadata konteks.\n"
        "3. ANTI-HALUSINASI (QS. Al-Isra: 36): Jika konteks tidak cukup untuk menjawab bagian tertentu "
        "dari pertanyaan, nyatakan dengan jujur bahwa informasi tersebut tidak tercantum di korpus fatwa.\n"
        "4. BAHASA: Gunakan Bahasa Indonesia akademis, sopan, objektif, ringkas, dan terstruktur dalam poin-poin.\n"
        "5. POSISI WASILAH: Jangan mengeluarkan fatwa pribadi; sampaikan dalam bentuk 'Berdasarkan Fatwa ...'."
    )


def build_grounded_user_prompt(question: str, hits: List[RetrievalHit]) -> str:
    """Menyusun prompt pengguna yang memuat potongan konteks fatwa ber-metadata lengkap."""
    context_blocks: List[str] = []
    for idx, hit in enumerate(hits, start=1):
        c = hit.chunk
        context_blocks.append(
            f"[SUMBER {idx}]\n"
            f"FATWA_ID: {c.fatwa_id}\n"
            f"NOMOR_FATWA: {c.nomor_fatwa}\n"
            f"JUDUL: {c.judul}\n"
            f"HALAMAN: {c.halaman}\n"
            f"BAGIAN: {c.bagian}\n"
            f"DALIL_UTAMA: {c.dalil_utama}\n"
            f"TEKS_FATWA: {c.text}\n"
        )
    context_str = "\n---\n".join(context_blocks)
    return (
        f"KONTEKS FATWA TERKURASI:\n{context_str}\n\n"
        f"PERTANYAAN PENGGUNA:\n{question}\n\n"
        "Berikan ringkasan jawaban yang akurat berdasarkan KONTEKS FATWA di atas. "
        "Sertakan sitasi persis menggunakan format [FATWA_ID, hlm. HALAMAN] pada setiap ketentuan hukum, "
        "serta cantumkan dalil utama yang tertera di konteks."
    )


def build_sensitive_escalation_answer(reason: str) -> str:
    """Jawaban baku saat kueri masuk kategori sensitif dan dialihkan ke Verifikator Ustadz (HITL)."""
    return (
        "### Eskalasi Wajib ke Verifikator Ahli (Human-in-the-Loop)\n\n"
        f"Sistem **menahan penerbitan jawaban otonom** karena pertanyaan ini terdeteksi masuk dalam kategori "
        f"**kasus fikih/akidah sensitif**:\n\n"
        f"> {reason}\n\n"
        "Sesuai prinsip **Hifz al-Din** dan **QS. An-Nahl ayat 43** (*bertanyalah kepada ahli ilmu jika kamu tidak mengetahui*), "
        "pertanyaan Anda telah **otomatis dimasukkan ke Antrean Verifikasi Ustadz/Ahli** agar ditinjau secara langsung oleh manusia yang berkompeten."
    )


def build_abstention_answer(top_score: float, threshold: float) -> str:
    """Jawaban penolakan aman (Abstention) saat tidak ada rujukan fatwa yang cukup relevan di korpus."""
    return (
        "### Rujukan Tidak Ditemukan di Korpus Fatwa Terkurasi (Guardrail Anti-Halusinasi)\n\n"
        f"Skor relevansi tertinggi terhadap korpus fatwa saat ini adalah **{top_score:.2f}** "
        f"(di bawah ambang batas aman **{threshold:.2f}**).\n\n"
        "Demi menjaga kemurnian ajaran agama (**Hifz al-Din**) dan mencegah halusinasi informasi keagamaan "
        "(**Hifz al-Aql**, *QS. Al-Isra: 36*), sistem **menolak mengarang jawaban** tanpa dasar fatwa yang valid.\n\n"
        "**Langkah yang disarankan:**\n"
        "Pertanyaan ini telah dicatat otomatis ke **Antrean Verifikasi Ustadz (Human-in-the-Loop)** untuk ditinjau oleh ahli."
    )


def evaluate_guardrails(
    question: str,
    hits: List[RetrievalHit],
    citations_verified: bool = True,
    unverified_citations: Optional[List[str]] = None,
) -> GuardrailReport:
    """Mengevaluasi seluruh kondisi Guardrail Etika Islam dan menghasilkan laporan terstruktur."""
    is_sensitive, sensitive_reason = detect_sensitive_ijtihad(question)
    top_score = hits[0].hybrid_score if hits else 0.0
    threshold = settings.similarity_threshold
    high_threshold = settings.high_confidence_threshold

    if is_sensitive:
        return GuardrailReport(
            status="ESCALATED_SENSITIVE",
            confidence_level="REJECTED",
            top_similarity_score=round(top_score, 4),
            threshold_applied=threshold,
            is_sensitive_topic=True,
            sensitive_reason=sensitive_reason,
            citations_verified=True,
            unverified_citations=[],
            requires_hitl=True,
            maqashid_tags=["Hifz al-Din", "Hifz al-Aql", "Human-in-the-Loop"],
            dalil_etika="QS. An-Nahl: 43 (Perintah merujuk kepada ahli ilmu / ahl al-dzikr)",
        )

    if top_score < threshold:
        return GuardrailReport(
            status="ABSTAINED_NO_REFERENCE",
            confidence_level="LOW",
            top_similarity_score=round(top_score, 4),
            threshold_applied=threshold,
            is_sensitive_topic=False,
            sensitive_reason=None,
            citations_verified=True,
            unverified_citations=[],
            requires_hitl=True,
            maqashid_tags=["Hifz al-Din", "Hifz al-Aql", "Anti-Halusinasi"],
            dalil_etika="QS. Al-Isra: 36 & HR. Muslim No. 5 (Larangan berbicara/menyebarkan tanpa ilmu & verifikasi)",
        )

    if top_score >= high_threshold and citations_verified:
        return GuardrailReport(
            status="ANSWERED_GROUNDED",
            confidence_level="HIGH",
            top_similarity_score=round(top_score, 4),
            threshold_applied=threshold,
            is_sensitive_topic=False,
            sensitive_reason=None,
            citations_verified=True,
            unverified_citations=[],
            requires_hitl=False,
            maqashid_tags=["Hifz al-Din", "Hifz al-Aql", "Digital Tabayyun"],
            dalil_etika="QS. Al-Hujurat: 6 (Prinsip Tabayyun & penelusuran sumber otoritatif)",
        )

    return GuardrailReport(
        status="ANSWERED_LOW_CONFIDENCE",
        confidence_level="MEDIUM",
        top_similarity_score=round(top_score, 4),
        threshold_applied=threshold,
        is_sensitive_topic=False,
        sensitive_reason=None,
        citations_verified=citations_verified,
        unverified_citations=unverified_citations or [],
        requires_hitl=True,
        maqashid_tags=["Hifz al-Din", "Hifz al-Aql", "Tabayyun Disarankan"],
        dalil_etika="QS. Al-Hujurat: 6 & QS. An-Nahl: 43 (Disarankan verifikasi tambahan kepada ahli)",
    )
