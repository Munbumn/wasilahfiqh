"""REST API Server WasilahFiqh berbasis Starlette ASGI + Pydantic v2 + Swagger UI."""

from pathlib import Path
import re
from typing import Optional

from pydantic import ValidationError
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

from backend.auth import ustadz_auth
from backend.config import settings
from backend.openapi_spec import SWAGGER_HTML, build_openapi_spec
from backend.rag_service import WasilahFiqhService
from backend.schemas import (
    AskRequest,
    EscalateRequest,
    ReviewRequest,
    ThreadCommentRequest,
    UstadzLoginRequest,
)


def _extract_bearer_token(request: Request) -> Optional[str]:
    auth_header = request.headers.get("authorization", "")
    if auth_header.lower().startswith("bearer "):
        return auth_header[7:].strip()
    return None


def create_app(service: Optional[WasilahFiqhService] = None) -> Starlette:
    """Factory ASGI application agar mudah diuji (dependency injection)."""
    rag_service = service or WasilahFiqhService()

    async def root(_request: Request) -> JSONResponse:
        return JSONResponse(
            {
                "app": settings.app_name,
                "version": settings.app_version,
                "docs_url": "/docs",
                "openapi_url": "/openapi.json",
                "health_url": "/health",
            }
        )

    async def health(_request: Request) -> JSONResponse:
        docs = rag_service.list_documents()
        return JSONResponse(
            {
                "status": "healthy",
                "app": settings.app_name,
                "indexed_documents": len(docs),
                "indexed_chunks": len(rag_service.vector_store.chunks),
                "llm_provider_config": settings.llm_provider,
                "similarity_threshold": settings.similarity_threshold,
            }
        )

    async def openapi_json(_request: Request) -> JSONResponse:
        return JSONResponse(build_openapi_spec())

    async def swagger_ui(_request: Request) -> HTMLResponse:
        return HTMLResponse(SWAGGER_HTML)

    async def ask_endpoint(request: Request) -> JSONResponse:
        try:
            payload = await request.json()
            ask_req = AskRequest.model_validate(payload)
        except ValidationError as exc:
            return JSONResponse({"detail": exc.errors()}, status_code=422)
        except Exception:
            return JSONResponse({"detail": "Body JSON tidak valid."}, status_code=400)

        resp = rag_service.ask(ask_req)
        return JSONResponse(resp.model_dump())

    async def escalate_endpoint(request: Request) -> JSONResponse:
        try:
            payload = await request.json()
            esc_req = EscalateRequest.model_validate(payload)
        except ValidationError as exc:
            return JSONResponse({"detail": exc.errors()}, status_code=422)
        except Exception:
            return JSONResponse({"detail": "Body JSON tidak valid."}, status_code=400)

        ticket_id = rag_service.hitl_db.create_hitl_ticket(
            question=esc_req.question,
            user_name=esc_req.user_name,
            ai_draft_answer=esc_req.ai_draft_answer,
            escalation_reason=esc_req.reason,
            query_id=esc_req.query_id,
        )
        ticket = rag_service.hitl_db.get_hitl_ticket(ticket_id)
        return JSONResponse(ticket, status_code=201)

    async def list_hitl_endpoint(request: Request) -> JSONResponse:
        status = request.query_params.get("status", "ALL")
        limit = int(request.query_params.get("limit", "50"))
        tickets = rag_service.hitl_db.list_hitl_tickets(status=status, limit=limit)
        return JSONResponse({"tickets": tickets, "total": len(tickets)})

    async def ustadz_login_endpoint(request: Request) -> JSONResponse:
        try:
            payload = await request.json()
            login_req = UstadzLoginRequest.model_validate(payload)
        except ValidationError as exc:
            return JSONResponse({"detail": exc.errors()}, status_code=422)
        except Exception:
            return JSONResponse({"detail": "Body JSON tidak valid."}, status_code=400)

        session = ustadz_auth.authenticate(login_req.username, login_req.password)
        if not session:
            return JSONResponse({"detail": "Username atau kata sandi Ustadz tidak valid."}, status_code=401)
        return JSONResponse(session)

    async def ustadz_logout_endpoint(request: Request) -> JSONResponse:
        token = _extract_bearer_token(request)
        ustadz_auth.logout(token)
        return JSONResponse({"message": "Logout role Ustadz berhasil."})

    async def review_hitl_endpoint(request: Request) -> JSONResponse:
        session = ustadz_auth.validate_token(_extract_bearer_token(request))
        if not session or session.get("role") != "ustadz":
            return JSONResponse(
                {"detail": "Akses ditolak. Diperlukan login khusus role Ustadz (Bearer token)."},
                status_code=403,
            )

        ticket_id = int(request.path_params["ticket_id"])
        try:
            payload = await request.json()
            rev_req = ReviewRequest.model_validate(payload)
        except ValidationError as exc:
            return JSONResponse({"detail": exc.errors()}, status_code=422)
        except Exception:
            return JSONResponse({"detail": "Body JSON tidak valid."}, status_code=400)

        # Nama verifikator WAJIB mengikuti identitas akun Ustadz yang terautentikasi (anti-spoofing)
        authenticated_reviewer = session["display_name"]
        updated = rag_service.hitl_db.review_hitl_ticket(
            ticket_id=ticket_id,
            reviewer_name=authenticated_reviewer,
            action=rev_req.action,
            verified_answer=rev_req.verified_answer,
            reviewer_notes=rev_req.reviewer_notes,
            add_to_verified_cache=rev_req.add_to_verified_cache,
        )
        if not updated:
            return JSONResponse({"detail": f"Tiket HITL #{ticket_id} tidak ditemukan."}, status_code=404)
        rag_service.hitl_db.sync_ustadz_review_to_session(
            ticket_id=ticket_id,
            reviewer_name=authenticated_reviewer,
            action=rev_req.action,
            verified_answer=rev_req.verified_answer,
            reviewer_notes=rev_req.reviewer_notes,
        )
        return JSONResponse(updated)

    async def list_sessions_endpoint(request: Request) -> JSONResponse:
        limit = int(request.query_params.get("limit", "30"))
        sessions = rag_service.hitl_db.list_chat_sessions(limit=limit)
        return JSONResponse({"sessions": sessions, "total": len(sessions)})

    async def get_session_endpoint(request: Request) -> JSONResponse:
        session_id = request.path_params["session_id"]
        detail = rag_service.hitl_db.get_session_detail(session_id)
        if not detail:
            return JSONResponse({"detail": "Sesi percakapan tidak ditemukan."}, status_code=404)
        return JSONResponse(detail)

    async def add_comment_endpoint(request: Request) -> JSONResponse:
        session_id = request.path_params["session_id"]
        if not rag_service.hitl_db.get_session_detail(session_id):
            return JSONResponse({"detail": "Sesi percakapan tidak ditemukan."}, status_code=404)
        try:
            payload = await request.json()
            req_comment = ThreadCommentRequest.model_validate(payload)
        except ValidationError as exc:
            return JSONResponse({"detail": exc.errors()}, status_code=422)
        except Exception:
            return JSONResponse({"detail": "Body JSON tidak valid."}, status_code=400)

        # Jika memakai token Ustadz valid, otomatis tandai role='ustadz' & nama sesuai akun
        session_auth = ustadz_auth.validate_token(_extract_bearer_token(request))
        if session_auth and session_auth.get("role") == "ustadz":
            author_name = session_auth["display_name"]
            author_role = "ustadz"
        else:
            author_name = req_comment.author_name
            author_role = "pengguna"

        saved = rag_service.hitl_db.add_thread_comment(
            session_id=session_id,
            author_name=author_name,
            author_role=author_role,
            content=req_comment.content,
        )
        return JSONResponse(saved, status_code=201)

    async def list_corpus_endpoint(_request: Request) -> JSONResponse:
        docs = rag_service.list_documents()
        return JSONResponse(
            {
                "documents": docs,
                "total_documents": len(docs),
                "total_chunks": len(rag_service.vector_store.chunks),
            }
        )

    async def upload_pdf_endpoint(request: Request) -> JSONResponse:
        form = await request.form()
        upload = form.get("file")
        if upload is None or not hasattr(upload, "filename"):
            return JSONResponse({"detail": "Field 'file' PDF wajib diisi."}, status_code=400)

        filename = Path(str(upload.filename)).name
        if not filename.lower().endswith(".pdf"):
            return JSONResponse({"detail": "Hanya file berekstensi .pdf yang diizinkan."}, status_code=400)

        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", filename)
        settings.pdf_dir.mkdir(parents=True, exist_ok=True)
        dest_path = settings.pdf_dir / safe_name
        content = await upload.read()
        dest_path.write_bytes(content)

        total_chunks = rag_service.rebuild_corpus_index()
        return JSONResponse(
            {
                "message": f"PDF '{safe_name}' berhasil disimpan dan diindeks ke FAISS.",
                "saved_path": str(dest_path),
                "total_chunks": total_chunks,
                "total_documents": len(rag_service.list_documents()),
            }
        )

    async def reindex_endpoint(_request: Request) -> JSONResponse:
        total_chunks = rag_service.rebuild_corpus_index()
        return JSONResponse(
            {
                "message": "Indeks FAISS berhasil dibangun ulang.",
                "total_chunks": total_chunks,
                "total_documents": len(rag_service.list_documents()),
            }
        )

    async def audit_logs_endpoint(request: Request) -> JSONResponse:
        limit = int(request.query_params.get("limit", "50"))
        logs = rag_service.hitl_db.list_audit_logs(limit=limit)
        return JSONResponse({"logs": logs, "total": len(logs)})

    async def audit_stats_endpoint(_request: Request) -> JSONResponse:
        stats = rag_service.hitl_db.get_ethics_stats()
        return JSONResponse(stats)

    routes = [
        Route("/", root, methods=["GET"]),
        Route("/health", health, methods=["GET"]),
        Route("/openapi.json", openapi_json, methods=["GET"]),
        Route("/docs", swagger_ui, methods=["GET"]),
        Route("/api/v1/ask", ask_endpoint, methods=["POST"]),
        Route("/api/v1/auth/ustadz/login", ustadz_login_endpoint, methods=["POST"]),
        Route("/api/v1/auth/ustadz/logout", ustadz_logout_endpoint, methods=["POST"]),
        Route("/api/v1/hitl/escalate", escalate_endpoint, methods=["POST"]),
        Route("/api/v1/hitl/queue", list_hitl_endpoint, methods=["GET"]),
        Route("/api/v1/hitl/{ticket_id:int}/review", review_hitl_endpoint, methods=["POST"]),
        Route("/api/v1/sessions", list_sessions_endpoint, methods=["GET"]),
        Route("/api/v1/sessions/{session_id:str}", get_session_endpoint, methods=["GET"]),
        Route("/api/v1/sessions/{session_id:str}/comments", add_comment_endpoint, methods=["POST"]),
        Route("/api/v1/corpus/documents", list_corpus_endpoint, methods=["GET"]),
        Route("/api/v1/corpus/upload-pdf", upload_pdf_endpoint, methods=["POST"]),
        Route("/api/v1/corpus/reindex", reindex_endpoint, methods=["POST"]),
        Route("/api/v1/audit/logs", audit_logs_endpoint, methods=["GET"]),
        Route("/api/v1/audit/stats", audit_stats_endpoint, methods=["GET"]),
    ]

    app = Starlette(debug=False, routes=routes)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return app


app = create_app()
