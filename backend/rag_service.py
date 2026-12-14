"""Orkestrator Pipeline RAG Hibrida + Guardrail Syariah + Human-in-the-Loop (WasilahFiqh)."""

import re
import time
from typing import List, Optional, Tuple

from backend.citation_tracker import hits_to_citations, verify_citations_in_answer
from backend.config import settings
from backend.hitl_db import HITLDatabase
from backend.llm_client import generate_grounded_answer
from backend.schemas import AskRequest, AskResponse, GuardrailReport
from backend.sharia_guardrails import (
    WASILAH_DISCLAIMER,
    build_abstention_answer,
    build_sensitive_escalation_answer,
    detect_sensitive_ijtihad,
    evaluate_guardrails,
)
from backend.vector_store import HybridFatwaVectorStore

# Pola pertanyaan transparansi langsung dari pengguna mengenai Korpus Fatwa & Audit Etika di backend
CORPUS_META_PATTERN = re.compile(
    r"(daftar\s+(?:korpus\s+)?fatwa|korpus\s+fatwa|fatwa\s+apa\s+saja|list\s+fatwa|"
    r"ada\s+berapa\s+fatwa|sumber\s+fatwa\s+apa|dokumen\s+fatwa\s+(?:apa|yang)|"
    r"isi\s+korpus|rujukan\s+fatwa\s+yang\s+tersedia)",
    re.IGNORECASE,
)

AUDIT_META_PATTERN = re.compile(
    r"(audit\s+etika|log\s+audit|audit\s+trail|statistik\s+(?:etika|sistem|guardrail|kueri|hitl)|"
    r"laporan\s+(?:audit|kepatuhan\s+etika|transparansi)|berapa\s+(?:kueri|pertanyaan)\s+yang\s+(?:ditolak|dieskalasi|tercatat))",
    re.IGNORECASE,
)


class WasilahFiqhService:
    """Layanan inti Model Fatwa Hibrida (Curated RAG + Sharia Guardrails + HITL)."""

    def __init__(
        self,
        vector_store: Optional[HybridFatwaVectorStore] = None,
        hitl_db: Optional[HITLDatabase] = None,
    ) -> None:
        self.vector_store = vector_store or HybridFatwaVectorStore()
        self.hitl_db = hitl_db or HITLDatabase()
        self.vector_store.load_or_build()

    def _detect_transparency_query(self, question: str) -> Optional[str]:
        """Mendeteksi apakah pengguna menanyakan langsung data Korpus Fatwa atau Audit Etika dari backend."""
        if AUDIT_META_PATTERN.search(question):
            return "audit"
        if CORPUS_META_PATTERN.search(question):
            return "corpus"
        return None

    def _build_corpus_transparency_answer(self) -> Tuple[str, GuardrailReport]:
        docs = self.list_documents()
        total_chunks = len(self.vector_store.chunks)
        pdf_docs = [d for d in docs if "pdf_document" in str(d.get("source_type", ""))]

        lines = [
            "### Daftar Korpus Fatwa Terkurasi (Indeks FAISS Backend)\n",
            f"Saat ini **WasilahFiqh** mengindeks **{len(docs)} Fatwa Resmi MUI & DSN-MUI** "
            f"(**{total_chunks} potongan teks / chunks** di indeks vektor FAISS, termasuk **{len(pdf_docs)} dokumen PDF resmi verbatim**):\n",
            "| No | Kode Fatwa | Judul & Kategori | Tahun | Sumber |",
            "| :---: | :--- | :--- | :---: | :--- |",
        ]
        for idx, d in enumerate(docs, start=1):
            src_label = "JSON + PDF Resmi" if "pdf_document" in str(d["source_type"]) else "JSON Terkurasi"
            lines.append(
                f"| {idx} | `{d['fatwa_id']}` | **{d['judul']}** (*{d['kategori']}*) | {d['tahun']} | {src_label} |"
            )

        lines.append(
            "\nAnda dapat langsung menanyakan hukum dari topik-topik di atas, dan sistem akan melampirkan "
            "nomor fatwa, halaman, serta kutipan aslinya (*Digital Tabayyun*)."
        )

        guardrail = GuardrailReport(
            status="SYSTEM_TRANSPARENCY_CORPUS",
            confidence_level="HIGH",
            top_similarity_score=1.0,
            threshold_applied=settings.similarity_threshold,
            is_sensitive_topic=False,
            sensitive_reason=None,
            citations_verified=True,
            unverified_citations=[],
            requires_hitl=False,
            maqashid_tags=["Hifz al-Din", "Transparansi Korpus", "Digital Tabayyun"],
            dalil_etika="QS. Al-Hujurat: 6 (Keterbukaan sumber rujukan otoritatif bagi pengguna)",
        )
        return "\n".join(lines), guardrail

    def _build_audit_transparency_answer(self) -> Tuple[str, GuardrailReport]:
        stats = self.hitl_db.get_ethics_stats()
        logs = self.hitl_db.list_audit_logs(limit=5)
        breakdown = stats.get("status_breakdown", {})

        lines = [
            "### Laporan Transparansi & Audit Etika Syariah (Live Backend)\n",
            "Berikut statistik kepatuhan *guardrail* Maqashid Syariah yang tercatat di basis data audit sistem:\n",
            f"- **Total Kueri Tercatat:** `{stats.get('total_queries', 0)}`",
            f"- **Rata-rata Latensi Respons:** `{stats.get('avg_latency_ms', 0)} ms`",
            f"- **Rata-rata Skor Relevansi:** `{stats.get('avg_top_similarity', 0):.3f}`",
            f"- **Antrean Verifikasi Ustadz (HITL Pending):** `{stats.get('hitl_pending', 0)}`",
            f"- **Jawaban Terverifikasi Ulama (Verified Cache):** `{stats.get('verified_cache_count', 0)}`",
        ]

        if breakdown:
            lines.append("\n**Distribusi Keputusan Guardrail Syariah:**")
            for status_key, count in breakdown.items():
                lines.append(f"- `{status_key}`: **{count}** kueri")

        if logs:
            lines.append("\n**5 Aktivitas Audit Terbaru:**")
            lines.append("| Waktu (UTC) | Status Guardrail | Skor | HITL |")
            lines.append("| :--- | :--- | :---: | :---: |")
            for item in logs:
                lines.append(
                    f"| `{item['created_at']}` | `{item['guardrail_status']}` | "
                    f"{item['top_score']:.2f} | {'Ya' if item['requires_hitl'] else 'Tidak'} |"
                )

        guardrail = GuardrailReport(
            status="SYSTEM_TRANSPARENCY_AUDIT",
            confidence_level="HIGH",
            top_similarity_score=1.0,
            threshold_applied=settings.similarity_threshold,
            is_sensitive_topic=False,
            sensitive_reason=None,
            citations_verified=True,
            unverified_citations=[],
            requires_hitl=False,
            maqashid_tags=["Hifz al-Aql", "Audit Etika", "Akuntabilitas"],
            dalil_etika="QS. Al-Isra: 36 & Prinsip Amanah (Transparansi audit kepatuhan sistem AI)",
        )
        return "\n".join(lines), guardrail

    def ask(self, req: AskRequest) -> AskResponse:
        """Menjalankan seluruh tahapan pipeline penelusuran fatwa secara transparan dan terukur."""
        start_time = time.perf_counter()
        top_k = req.top_k or settings.top_k_retrieval

        # 0. Cek pertanyaan transparansi langsung mengenai Korpus Fatwa / Audit Etika backend
        meta_intent = self._detect_transparency_query(req.question)
        if meta_intent is not None:
            if meta_intent == "corpus":
                answer, guardrail = self._build_corpus_transparency_answer()
                llm_mode = "backend_corpus_registry"
            else:
                answer, guardrail = self._build_audit_transparency_answer()
                llm_mode = "backend_ethics_audit"

            latency_ms = (time.perf_counter() - start_time) * 1000.0
            query_id = self.hitl_db.log_query(
                user_name=req.user_name,
                question=req.question,
                guardrail_status=guardrail.status,
                confidence_level=guardrail.confidence_level,
                top_score=1.0,
                llm_mode=llm_mode,
                citation_ids=[],
                citations_verified=True,
                requires_hitl=False,
                latency_ms=latency_ms,
            )
            return AskResponse(
                query_id=query_id,
                question=req.question,
                answer=answer,
                disclaimer=WASILAH_DISCLAIMER,
                llm_mode_used=llm_mode,
                latency_ms=round(latency_ms, 2),
                guardrail=guardrail,
                citations=[],
            )

        # 1. Cek Verified Cache (jawaban yang sudah diverifikasi langsung oleh Ustadz/Verifikator HITL)
        if req.use_verified_cache:
            cached = self.hitl_db.lookup_verified_cache(req.question)
            if cached:
                hits = self.vector_store.search(req.question, top_k=top_k)
                citations = hits_to_citations(hits)
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                guardrail = GuardrailReport(
                    status="VERIFIED_CACHE_HIT",
                    confidence_level="HIGH",
                    top_similarity_score=hits[0].hybrid_score if hits else 1.0,
                    threshold_applied=settings.similarity_threshold,
                    is_sensitive_topic=False,
                    sensitive_reason=None,
                    citations_verified=True,
                    unverified_citations=[],
                    requires_hitl=False,
                    maqashid_tags=["Hifz al-Din", "Hifz al-Aql", "Terverifikasi Ulama"],
                    dalil_etika="QS. An-Nahl: 43 (Jawaban telah diverifikasi langsung oleh ahli/verifikator)",
                )
                query_id = self.hitl_db.log_query(
                    user_name=req.user_name,
                    question=req.question,
                    guardrail_status=guardrail.status,
                    confidence_level=guardrail.confidence_level,
                    top_score=guardrail.top_similarity_score,
                    llm_mode="verified_human_cache",
                    citation_ids=[c.fatwa_id for c in citations],
                    citations_verified=True,
                    requires_hitl=False,
                    latency_ms=latency_ms,
                )
                verified_answer = cached["verified_answer"]
                if cached.get("reviewer_notes"):
                    verified_answer += f"\n\n**Catatan Verifikator ({cached['reviewer_name']}):** {cached['reviewer_notes']}"

                return AskResponse(
                    query_id=query_id,
                    question=req.question,
                    answer=verified_answer,
                    disclaimer=WASILAH_DISCLAIMER,
                    llm_mode_used="verified_human_cache",
                    latency_ms=round(latency_ms, 2),
                    guardrail=guardrail,
                    citations=citations,
                    hitl_ticket_id=cached.get("source_ticket_id"),
                    verified_by=cached["reviewer_name"],
                )

        # 2. Deteksi Topik Sensitif / Ijtihad Personal (Wajib Eskalasi HITL — Hifz al-Din)
        is_sensitive, sensitive_reason = detect_sensitive_ijtihad(req.question)
        if is_sensitive and sensitive_reason:
            guardrail = evaluate_guardrails(req.question, hits=[])
            answer = build_sensitive_escalation_answer(sensitive_reason)
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            query_id = self.hitl_db.log_query(
                user_name=req.user_name,
                question=req.question,
                guardrail_status=guardrail.status,
                confidence_level=guardrail.confidence_level,
                top_score=0.0,
                llm_mode="guardrail_escalated",
                citation_ids=[],
                citations_verified=True,
                requires_hitl=True,
                latency_ms=latency_ms,
            )
            ticket_id = self.hitl_db.create_hitl_ticket(
                question=req.question,
                user_name=req.user_name,
                ai_draft_answer=answer,
                escalation_reason=f"Otomatis (Topik Sensitif): {sensitive_reason}",
                query_id=query_id,
            )
            return AskResponse(
                query_id=query_id,
                question=req.question,
                answer=answer,
                disclaimer=WASILAH_DISCLAIMER,
                llm_mode_used="guardrail_escalated",
                latency_ms=round(latency_ms, 2),
                guardrail=guardrail,
                citations=[],
                hitl_ticket_id=ticket_id,
            )

        # 3. Hybrid Retrieval (FAISS Cosine Vector + BM25 Lexical)
        hits = self.vector_store.search(req.question, top_k=top_k)
        top_score = hits[0].hybrid_score if hits else 0.0

        # 4. Guardrail Anti-Halusinasi (Abstention jika tidak ada rujukan relevan)
        if top_score < settings.similarity_threshold:
            guardrail = evaluate_guardrails(req.question, hits=hits)
            answer = build_abstention_answer(top_score, settings.similarity_threshold)
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            query_id = self.hitl_db.log_query(
                user_name=req.user_name,
                question=req.question,
                guardrail_status=guardrail.status,
                confidence_level=guardrail.confidence_level,
                top_score=top_score,
                llm_mode="guardrail_abstained",
                citation_ids=[],
                citations_verified=True,
                requires_hitl=True,
                latency_ms=latency_ms,
            )
            ticket_id = self.hitl_db.create_hitl_ticket(
                question=req.question,
                user_name=req.user_name,
                ai_draft_answer=answer,
                escalation_reason=(
                    f"Otomatis (Abstention / Di Luar Korpus): skor kemiripan {top_score:.2f} "
                    f"< threshold {settings.similarity_threshold:.2f}"
                ),
                query_id=query_id,
            )
            return AskResponse(
                query_id=query_id,
                question=req.question,
                answer=answer,
                disclaimer=WASILAH_DISCLAIMER,
                llm_mode_used="guardrail_abstained",
                latency_ms=round(latency_ms, 2),
                guardrail=guardrail,
                citations=[],
                hitl_ticket_id=ticket_id,
            )

        # 5. Grounded Answer Generation + Verifikasi Integritas Sitasi (Sanad)
        citations = hits_to_citations(hits, min_score=settings.similarity_threshold * 0.6)
        answer, llm_mode = generate_grounded_answer(req.question, hits)
        citations_ok, _valid_ids, unverified_ids = verify_citations_in_answer(answer, citations)

        guardrail = evaluate_guardrails(
            question=req.question,
            hits=hits,
            citations_verified=citations_ok,
            unverified_citations=unverified_ids,
        )

        # Jika LLM menghasilkan sitasi yang tidak terverifikasi, tambahkan peringatan eksplisit
        if not citations_ok:
            answer += (
                "\n\n> ⚠️ **Peringatan Verifikasi Sitasi (Tabayyun):** "
                "Sebagian sitasi dalam draf AI memerlukan pengecekan manual terhadap kutipan asli di bawah "
                "atau verifikasi Ustadz."
            )

        latency_ms = (time.perf_counter() - start_time) * 1000.0
        query_id = self.hitl_db.log_query(
            user_name=req.user_name,
            question=req.question,
            guardrail_status=guardrail.status,
            confidence_level=guardrail.confidence_level,
            top_score=top_score,
            llm_mode=llm_mode,
            citation_ids=[c.fatwa_id for c in citations],
            citations_verified=citations_ok,
            requires_hitl=guardrail.requires_hitl,
            latency_ms=latency_ms,
        )

        hitl_ticket_id: Optional[int] = None
        if guardrail.requires_hitl:
            hitl_ticket_id = self.hitl_db.create_hitl_ticket(
                question=req.question,
                user_name=req.user_name,
                ai_draft_answer=answer,
                escalation_reason=(
                    f"Otomatis (Confidence Menengah / Sitasi Perlu Cek): skor {top_score:.2f}"
                ),
                query_id=query_id,
            )

        return AskResponse(
            query_id=query_id,
            question=req.question,
            answer=answer,
            disclaimer=WASILAH_DISCLAIMER,
            llm_mode_used=llm_mode,
            latency_ms=round(latency_ms, 2),
            guardrail=guardrail,
            citations=citations,
            hitl_ticket_id=hitl_ticket_id,
        )

    def rebuild_corpus_index(self) -> int:
        """Membangun ulang indeks FAISS dari korpus JSON + seluruh file PDF di data/pdfs/."""
        return self.vector_store.build_index()

    def list_documents(self) -> List[dict]:
        return self.vector_store.list_documents()
