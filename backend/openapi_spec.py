"""Spesifikasi OpenAPI 3.0 & Swagger UI untuk Dokumentasi REST API WasilahFiqh."""

from typing import Any, Dict

from backend.config import settings
from backend.schemas import (
    AskRequest,
    AskResponse,
    CorpusDocumentSummary,
    EscalateRequest,
    HITLTicket,
    ReviewRequest,
    ThreadCommentRequest,
    UstadzLoginRequest,
    UstadzLoginResponse,
)


def build_openapi_spec() -> Dict[str, Any]:
    """Menghasilkan dokumen spesifikasi OpenAPI 3.0 lengkap untuk seluruh endpoint WasilahFiqh."""
    return {
        "openapi": "3.0.3",
        "info": {
            "title": settings.app_name,
            "version": settings.app_version,
            "description": (
                "REST API Asisten AI Fikih Terbimbing berbasis Model Fatwa Hibrida "
                "(FAISS + BM25 RAG, Guardrail Maqashid Syariah, Source Citation Tracking, "
                "dan Human-in-the-Loop Review Queue)."
            ),
        },
        "servers": [{"url": settings.api_base_url, "description": "Local Development Server"}],
        "paths": {
            "/health": {
                "get": {
                    "tags": ["System"],
                    "summary": "Cek status kesehatan server & jumlah potongan fatwa terindeks",
                    "responses": {"200": {"description": "Server sehat"}},
                }
            },
            "/api/v1/ask": {
                "post": {
                    "tags": ["RAG & Sharia Guardrails"],
                    "summary": "Ajukan pertanyaan fikih ke Model Fatwa Hibrida",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {"schema": AskRequest.model_json_schema()}
                        },
                    },
                    "responses": {
                        "200": {
                            "description": "Jawaban berbasis korpus fatwa + laporan guardrail + sitasi",
                            "content": {
                                "application/json": {"schema": AskResponse.model_json_schema()}
                            },
                        },
                        "422": {"description": "Validasi input gagal"},
                    },
                }
            },
            "/api/v1/auth/ustadz/login": {
                "post": {
                    "tags": ["Autentikasi Role Ustadz"],
                    "summary": "Login khusus role Ustadz untuk mengakses verifikasi Panel HITL",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": UstadzLoginRequest.model_json_schema()}},
                    },
                    "responses": {
                        "200": {
                            "description": "Token sesi role Ustadz",
                            "content": {"application/json": {"schema": UstadzLoginResponse.model_json_schema()}},
                        },
                        "401": {"description": "Kredensial tidak valid"},
                    },
                }
            },
            "/api/v1/hitl/escalate": {
                "post": {
                    "tags": ["Human-in-the-Loop (HITL)"],
                    "summary": "Eskalasi manual pertanyaan pengguna ke Antrean Verifikasi Ustadz",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {"schema": EscalateRequest.model_json_schema()}
                        },
                    },
                    "responses": {"201": {"description": "Tiket verifikasi berhasil dibuat"}},
                }
            },
            "/api/v1/hitl/queue": {
                "get": {
                    "tags": ["Human-in-the-Loop (HITL)"],
                    "summary": "Daftar tiket antrean verifikasi Ustadz (filter: PENDING/APPROVED/CORRECTED/REJECTED/ALL)",
                    "parameters": [
                        {
                            "name": "status",
                            "in": "query",
                            "required": False,
                            "schema": {"type": "string", "default": "ALL"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Daftar tiket HITL",
                            "content": {
                                "application/json": {
                                    "schema": {"type": "array", "items": HITLTicket.model_json_schema()}
                                }
                            },
                        }
                    },
                }
            },
            "/api/v1/hitl/{ticket_id}/review": {
                "post": {
                    "tags": ["Human-in-the-Loop (HITL)"],
                    "summary": "Verifikator/Ustadz menyetujui, mengoreksi, atau menolak tiket HITL",
                    "parameters": [
                        {
                            "name": "ticket_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"},
                        }
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {"schema": ReviewRequest.model_json_schema()}
                        },
                    },
                    "responses": {
                        "200": {"description": "Tiket berhasil diverifikasi"},
                        "403": {"description": "Akses ditolak — memerlukan Bearer token role Ustadz"},
                        "404": {"description": "Tiket tidak ditemukan"},
                    },
                }
            },
            "/api/v1/sessions": {
                "get": {
                    "tags": ["Histori Chat & Interaksi Multi-Pengguna"],
                    "summary": "Daftar sesi percakapan persisten lintas pengguna di SQLite",
                    "responses": {"200": {"description": "Daftar sesi percakapan"}},
                }
            },
            "/api/v1/sessions/{session_id}": {
                "get": {
                    "tags": ["Histori Chat & Interaksi Multi-Pengguna"],
                    "summary": "Detail histori pesan, balasan resmi Ustadz, dan komentar diskusi",
                    "parameters": [
                        {"name": "session_id", "in": "path", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {
                        "200": {"description": "Detail sesi percakapan"},
                        "404": {"description": "Sesi tidak ditemukan"},
                    },
                }
            },
            "/api/v1/sessions/{session_id}/comments": {
                "post": {
                    "tags": ["Histori Chat & Interaksi Multi-Pengguna"],
                    "summary": "Tambahkan komentar diskusi pengguna atau balasan Ustadz pada sesi",
                    "parameters": [
                        {"name": "session_id", "in": "path", "required": True, "schema": {"type": "string"}}
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": ThreadCommentRequest.model_json_schema()}},
                    },
                    "responses": {"201": {"description": "Komentar berhasil disimpan"}},
                }
            },
            "/api/v1/corpus/documents": {
                "get": {
                    "tags": ["Korpus Fatwa"],
                    "summary": "Daftar dokumen fatwa yang terindeks di FAISS Vector Store",
                    "responses": {
                        "200": {
                            "description": "Daftar dokumen fatwa",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": CorpusDocumentSummary.model_json_schema(),
                                    }
                                }
                            },
                        }
                    },
                }
            },
            "/api/v1/corpus/upload-pdf": {
                "post": {
                    "tags": ["Korpus Fatwa"],
                    "summary": "Unggah file PDF Fatwa MUI resmi dan bangun ulang indeks FAISS",
                    "responses": {"200": {"description": "PDF berhasil diindeks"}},
                }
            },
            "/api/v1/corpus/reindex": {
                "post": {
                    "tags": ["Korpus Fatwa"],
                    "summary": "Bangun ulang indeks FAISS dari seluruh korpus JSON & PDF",
                    "responses": {"200": {"description": "Indeks berhasil dibangun ulang"}},
                }
            },
            "/api/v1/audit/logs": {
                "get": {
                    "tags": ["Audit & Transparansi"],
                    "summary": "Ambil riwayat log kueri & keputusan Guardrail Syariah",
                    "responses": {"200": {"description": "Daftar audit log"}},
                }
            },
            "/api/v1/audit/stats": {
                "get": {
                    "tags": ["Audit & Transparansi"],
                    "summary": "Ringkasan statistik metrik kepatuhan etika syariah & HITL",
                    "responses": {"200": {"description": "Statistik kepatuhan etika"}},
                }
            },
        },
    }


SWAGGER_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <title>WasilahFiqh API Docs (Swagger UI)</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css" />
  <style>body { margin: 0; background: #fafafa; }</style>
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    window.onload = () => {
      SwaggerUIBundle({ url: '/openapi.json', dom_id: '#swagger-ui' });
    };
  </script>
</body>
</html>
"""
