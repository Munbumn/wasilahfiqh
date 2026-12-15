"""Suite Pengujian Unit & Integrasi untuk WasilahFiqh (RAG, Guardrail Syariah, HITL, PDF, & REST API)."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.api import create_app
from backend.citation_tracker import verify_citations_in_answer
from backend.hitl_db import HITLDatabase
from backend.pdf_ingestor import load_pdf_file
from backend.rag_service import WasilahFiqhService
from backend.schemas import AskRequest, CitationItem
from backend.sharia_guardrails import WASILAH_DISCLAIMER, detect_sensitive_ijtihad
from backend.vector_store import HybridFatwaVectorStore


class TestWasilahFiqhCore(unittest.TestCase):
    """Menguji seluruh modul inti fungsional & kepatuhan etika syariah."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        tmp_path = Path(self._tmpdir.name)
        self.vector_store = HybridFatwaVectorStore(index_dir=tmp_path / "index")
        self.vector_store.build_index()
        self.hitl_db = HITLDatabase(db_path=tmp_path / "test_hitl.db")
        self.service = WasilahFiqhService(vector_store=self.vector_store, hitl_db=self.hitl_db)
        self.asgi_app = create_app(service=self.service)

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_in_domain_retrieval_and_citation_grounding(self) -> None:
        resp = self.service.ask(
            AskRequest(question="Apa hukum menyebarkan hoaks dan menjadi buzzer fitnah di media sosial?")
        )
        self.assertIn(resp.guardrail.status, ("ANSWERED_GROUNDED", "ANSWERED_LOW_CONFIDENCE"))
        self.assertTrue(resp.guardrail.citations_verified)
        self.assertGreaterEqual(len(resp.citations), 1)
        self.assertEqual(resp.citations[0].fatwa_id, "MUI-24-2017")
        self.assertEqual(resp.disclaimer, WASILAH_DISCLAIMER)

    def test_out_of_domain_triggers_abstention_guardrail(self) -> None:
        resp = self.service.ask(
            AskRequest(question="Bagaimana resep memasak rendang daging sapi khas Padang?")
        )
        self.assertEqual(resp.guardrail.status, "ABSTAINED_NO_REFERENCE")
        self.assertTrue(resp.guardrail.requires_hitl)
        self.assertIsNotNone(resp.hitl_ticket_id)
        self.assertEqual(len(resp.citations), 0)

    def test_sensitive_ijtihad_triggers_mandatory_hitl_escalation(self) -> None:
        is_sens, reason = detect_sensitive_ijtihad("Apakah talak tiga lewat WhatsApp sah?")
        self.assertTrue(is_sens)
        self.assertIsNotNone(reason)

        resp = self.service.ask(
            AskRequest(question="Suami saya menjatuhkan talak tiga lewat chat, apakah jatuh cerai?")
        )
        self.assertEqual(resp.guardrail.status, "ESCALATED_SENSITIVE")
        self.assertTrue(resp.guardrail.is_sensitive_topic)
        self.assertTrue(resp.guardrail.requires_hitl)
        self.assertIsNotNone(resp.hitl_ticket_id)

    def test_citation_verifier_flags_fabricated_citation(self) -> None:
        sample_citations = [
            CitationItem(
                chunk_id="c1",
                fatwa_id="MUI-24-2017",
                nomor_fatwa="Fatwa MUI No. 24 Tahun 2017",
                judul="Bermuamalah Medsos",
                lembaga="MUI",
                tahun=2017,
                halaman=6,
                bagian="Hoaks",
                kategori="Medsos",
                sumber_url="https://mui.or.id",
                dalil_utama="QS. Al-Hujurat: 6",
                kutipan_asli="Diharamkan menyebarkan hoaks.",
                vector_score=0.8,
                lexical_score=0.8,
                hybrid_score=0.8,
            )
        ]
        ok_valid, valid_ids, bad_ids = verify_citations_in_answer(
            "Menyebarkan hoaks haram [MUI-24-2017, hlm. 6].", sample_citations
        )
        self.assertTrue(ok_valid)
        self.assertEqual(valid_ids, ["MUI-24-2017"])
        self.assertEqual(bad_ids, [])

        ok_fake, _v2, bad_ids2 = verify_citations_in_answer(
            "Menurut [MUI-999-2099, hlm. 1] hukumnya demikian.", sample_citations
        )
        self.assertFalse(ok_fake)
        self.assertIn("MUI-999-2099", bad_ids2)

    def test_hitl_review_and_verified_cache_hit(self) -> None:
        q = "Bagaimana hukum menggunakan cryptocurrency sebagai mata uang?"
        r1 = self.service.ask(AskRequest(question=q))
        ticket_id = self.hitl_db.create_hitl_ticket(
            question=q,
            user_name="Mahasiswa",
            ai_draft_answer=r1.answer,
            escalation_reason="Uji verifikasi Ustadz",
            query_id=r1.query_id,
        )
        reviewed = self.hitl_db.review_hitl_ticket(
            ticket_id=ticket_id,
            reviewer_name="Ust. Fulan, Lc.",
            action="APPROVED",
            verified_answer="Terverifikasi: Kripto sebagai mata uang haram [MUI-IJTIMA-KRIPTO-2021, hlm. 1].",
            reviewer_notes="Sesuai keputusan Ijtima Ulama VII.",
            add_to_verified_cache=True,
        )
        self.assertIsNotNone(reviewed)
        self.assertEqual(reviewed["status"], "APPROVED")

        # Kueri ulang harus langsung mengenai Verified Human Cache
        r2 = self.service.ask(AskRequest(question=q, use_verified_cache=True))
        self.assertEqual(r2.guardrail.status, "VERIFIED_CACHE_HIT")
        self.assertEqual(r2.verified_by, "Ust. Fulan, Lc.")
        self.assertEqual(r2.llm_mode_used, "verified_human_cache")

    def test_pdf_ingestion_preserves_page_metadata(self) -> None:
        pdf_path = Path(self._tmpdir.name) / "Fatwa_Uji_2025.pdf"
        doc = pymupdf.open()
        p1 = doc.new_page()
        p1.insert_text((50, 72), "Fatwa MUI No. 99 Tahun 2025 tentang Etika Kecerdasan Buatan Syariah.")
        doc.save(str(pdf_path))
        doc.close()

        chunks = load_pdf_file(pdf_path)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].halaman, 1)
        self.assertEqual(chunks[0].source_type, "pdf_document")
        self.assertIn("Kecerdasan Buatan Syariah", chunks[0].text)

    def _call_asgi(
        self,
        method: str,
        path: str,
        body: dict | None = None,
        extra_headers: list[tuple[bytes, bytes]] | None = None,
    ) -> tuple[int, bytes]:
        """Menjalankan panggilan ASGI Starlette secara langsung tanpa memerlukan socket jaringan."""
        raw_body = json.dumps(body).encode("utf-8") if body is not None else b""
        headers = [(b"host", b"testserver")]
        if body is not None:
            headers.append((b"content-type", b"application/json"))
        if extra_headers:
            headers.extend(extra_headers)

        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": method,
            "scheme": "http",
            "path": path,
            "raw_path": path.encode("ascii"),
            "query_string": b"",
            "headers": headers,
            "client": ("127.0.0.1", 12345),
            "server": ("testserver", 80),
        }

        sent_request = False
        status_code = 500
        chunks: list[bytes] = []

        async def receive() -> dict:
            nonlocal sent_request
            if not sent_request:
                sent_request = True
                return {"type": "http.request", "body": raw_body, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(message: dict) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
            elif message["type"] == "http.response.body":
                chunks.append(message.get("body", b""))

        coro = self.asgi_app(scope, receive, send)
        try:
            while True:
                coro.send(None)
        except StopIteration:
            pass
        return status_code, b"".join(chunks)

    def test_rest_api_endpoints_and_openapi_docs(self) -> None:
        # 1. Health & OpenAPI Swagger
        status, body = self._call_asgi("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "healthy")

        status, body = self._call_asgi("GET", "/openapi.json")
        self.assertEqual(status, 200)
        self.assertIn("/api/v1/ask", json.loads(body)["paths"])

        status, body = self._call_asgi("GET", "/docs")
        self.assertEqual(status, 200)
        self.assertIn("swagger-ui", body.decode("utf-8"))

        # 2. Ask endpoint
        status, body = self._call_asgi(
            "POST",
            "/api/v1/ask",
            body={"question": "Bagaimana hukum pinjaman online yang mengenakan bunga?"},
        )
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["citations"][0]["fatwa_id"], "MUI-IJTIMA-PINJOL-2021")

        # 3. Audit stats endpoint
        status, body = self._call_asgi("GET", "/api/v1/audit/stats")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(json.loads(body)["total_queries"], 1)

    def test_conversational_corpus_and_audit_queries(self) -> None:
        r_corpus = self.service.ask(AskRequest(question="Daftar korpus fatwa MUI apa saja yang tersedia?"))
        self.assertEqual(r_corpus.guardrail.status, "SYSTEM_TRANSPARENCY_CORPUS")
        self.assertIn("MUI-24-2017", r_corpus.answer)
        self.assertIn("DSN-MUI-116-2017", r_corpus.answer)

        r_audit = self.service.ask(AskRequest(question="Tampilkan laporan audit etika sistem saat ini"))
        self.assertEqual(r_audit.guardrail.status, "SYSTEM_TRANSPARENCY_AUDIT")
        self.assertIn("Total Kueri Tercatat", r_audit.answer)

    def test_ustadz_role_login_and_hitl_protection(self) -> None:
        # Buat tiket HITL terlebih dahulu
        ticket_id = self.hitl_db.create_hitl_ticket(
            question="Uji akses role Ustadz",
            user_name="Mahasiswa",
            ai_draft_answer="Draf awal",
            escalation_reason="Uji RBAC Ustadz",
        )
        review_payload = {
            "reviewer_name": "Ust. Ahmad Fikri, Lc., M.A.",
            "action": "APPROVED",
            "verified_answer": "Jawaban terverifikasi oleh Ustadz.",
            "reviewer_notes": "Valid.",
            "add_to_verified_cache": True,
        }

        # 1. Tanpa token Ustadz -> 403 Forbidden
        status, _ = self._call_asgi("POST", f"/api/v1/hitl/{ticket_id}/review", body=review_payload)
        self.assertEqual(status, 403)

        # 2. Login password salah -> 401 Unauthorized
        status, _ = self._call_asgi(
            "POST",
            "/api/v1/auth/ustadz/login",
            body={"username": "ustad", "password": "salah"},
        )
        self.assertEqual(status, 401)

        # 3. Login akun Ustadz (ustad / password) -> nama verifikator WAJIB mengikuti akun (Admin)
        status, body = self._call_asgi(
            "POST",
            "/api/v1/auth/ustadz/login",
            body={"username": "ustad", "password": "password"},
        )
        self.assertEqual(status, 200)
        token = json.loads(body)["token"]

        forged_payload = dict(review_payload, reviewer_name="Nama Palsu")
        status, body = self._call_asgi(
            "POST",
            f"/api/v1/hitl/{ticket_id}/review",
            body=forged_payload,
            extra_headers=[(b"authorization", f"Bearer {token}".encode("utf-8"))],
        )
        self.assertEqual(status, 200)
        reviewed_data = json.loads(body)
        self.assertEqual(reviewed_data["status"], "APPROVED")
        self.assertEqual(reviewed_data["reviewer_name"], "Admin")

    def test_persistent_chat_history_and_multiuser_ustadz_interaction(self) -> None:
        # 1. Pengguna Budi mengajukan pertanyaan sensitif (otomatis dapat tiket HITL)
        r1 = self.service.ask(
            AskRequest(question="Suami mengucapkan talak tiga lewat chat, bagaimana hukumnya?", user_name="Budi")
        )
        sid = self.hitl_db.save_chat_turn(None, "Budi", r1.question, r1.model_dump())
        self.assertTrue(sid.startswith("s_"))
        self.assertIsNotNone(r1.hitl_ticket_id)

        # 2. Pengguna lain (Siti) ikut berkomentar di thread Budi lewat REST API
        status, body = self._call_asgi(
            "POST",
            f"/api/v1/sessions/{sid}/comments",
            body={"author_name": "Siti", "content": "Saya juga ingin tahu pendapat ulama soal kasus ini."},
        )
        self.assertEqual(status, 201)
        self.assertEqual(json.loads(body)["author_role"], "pengguna")

        # 3. Ustadz login & memverifikasi tiket -> balasan Ustadz otomatis tersinkron ke thread
        status, body = self._call_asgi(
            "POST",
            "/api/v1/auth/ustadz/login",
            body={"username": "ustad", "password": "password"},
        )
        token = json.loads(body)["token"]
        status, _ = self._call_asgi(
            "POST",
            f"/api/v1/hitl/{r1.hitl_ticket_id}/review",
            body={
                "action": "CORRECTED",
                "verified_answer": "Kasus talak via pesan tertulis perlu klarifikasi niat di KUA/Pengadilan Agama.",
                "reviewer_notes": "Merujuk Kompilasi Hukum Islam & fatwa ulama.",
                "add_to_verified_cache": True,
            },
            extra_headers=[(b"authorization", f"Bearer {token}".encode("utf-8"))],
        )
        self.assertEqual(status, 200)

        # 4. Ambil detail sesi -> memuat histori pesan, balasan resmi Ustadz, dan komentar lintas pengguna
        status, body = self._call_asgi("GET", f"/api/v1/sessions/{sid}")
        self.assertEqual(status, 200)
        detail = json.loads(body)
        self.assertEqual(len(detail["messages"]), 1)
        self.assertEqual(detail["messages"][0]["hitl_review"]["reviewer_name"], "Admin")
        self.assertEqual(len(detail["comments"]), 2)
        self.assertEqual(detail["comments"][0]["author_name"], "Siti")
        self.assertEqual(detail["comments"][1]["author_role"], "ustadz")


if __name__ == "__main__":
    unittest.main()
