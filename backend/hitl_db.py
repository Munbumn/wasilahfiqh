"""
Database SQLite untuk Mekanisme Human-in-the-Loop (HITL), Verified Fatwa Cache,
dan Audit Trail Transparansi Etika Syariah.
"""

from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from typing import Any, Dict, Iterator, List, Optional

from backend.config import settings
from backend.text_utils import normalize_text


class HITLDatabase:
    """Pengelola persistensi SQLite untuk antrean verifikasi Ustadz, cache terverifikasi, dan log audit."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db_path = db_path or settings.db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(str(self.db_path))) as conn:
            conn.row_factory = sqlite3.Row
            with conn:
                yield conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS query_audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_name TEXT NOT NULL,
                    question TEXT NOT NULL,
                    normalized_question TEXT NOT NULL,
                    guardrail_status TEXT NOT NULL,
                    confidence_level TEXT NOT NULL,
                    top_score REAL NOT NULL,
                    llm_mode TEXT NOT NULL,
                    citations_json TEXT NOT NULL,
                    citations_verified INTEGER NOT NULL,
                    requires_hitl INTEGER NOT NULL,
                    latency_ms REAL NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS hitl_queue (
                    ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query_id INTEGER,
                    question TEXT NOT NULL,
                    normalized_question TEXT NOT NULL,
                    user_name TEXT NOT NULL,
                    ai_draft_answer TEXT NOT NULL,
                    escalation_reason TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'PENDING',
                    reviewer_name TEXT,
                    verified_answer TEXT,
                    reviewer_notes TEXT,
                    created_at TEXT NOT NULL,
                    reviewed_at TEXT
                );

                CREATE TABLE IF NOT EXISTS verified_qa_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    normalized_question TEXT UNIQUE NOT NULL,
                    original_question TEXT NOT NULL,
                    verified_answer TEXT NOT NULL,
                    reviewer_name TEXT NOT NULL,
                    reviewer_notes TEXT,
                    source_ticket_id INTEGER,
                    updated_at TEXT NOT NULL
                );
                """
            )

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def log_query(
        self,
        user_name: str,
        question: str,
        guardrail_status: str,
        confidence_level: str,
        top_score: float,
        llm_mode: str,
        citation_ids: List[str],
        citations_verified: bool,
        requires_hitl: bool,
        latency_ms: float,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO query_audit_logs (
                    user_name, question, normalized_question, guardrail_status,
                    confidence_level, top_score, llm_mode, citations_json,
                    citations_verified, requires_hitl, latency_ms, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_name,
                    question,
                    normalize_text(question),
                    guardrail_status,
                    confidence_level,
                    float(top_score),
                    llm_mode,
                    json.dumps(citation_ids, ensure_ascii=False),
                    1 if citations_verified else 0,
                    1 if requires_hitl else 0,
                    round(float(latency_ms), 2),
                    self._now_iso(),
                ),
            )
            return int(cur.lastrowid)

    def create_hitl_ticket(
        self,
        question: str,
        user_name: str,
        ai_draft_answer: str,
        escalation_reason: str,
        query_id: Optional[int] = None,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO hitl_queue (
                    query_id, question, normalized_question, user_name,
                    ai_draft_answer, escalation_reason, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?)
                """,
                (
                    query_id,
                    question,
                    normalize_text(question),
                    user_name,
                    ai_draft_answer,
                    escalation_reason,
                    self._now_iso(),
                ),
            )
            return int(cur.lastrowid)

    def list_hitl_tickets(self, status: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            if status and status.upper() != "ALL":
                rows = conn.execute(
                    "SELECT * FROM hitl_queue WHERE status = ? ORDER BY ticket_id DESC LIMIT ?",
                    (status.upper(), limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM hitl_queue ORDER BY ticket_id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [dict(r) for r in rows]

    def get_hitl_ticket(self, ticket_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM hitl_queue WHERE ticket_id = ?",
                (ticket_id,),
            ).fetchone()
            return dict(row) if row else None

    def review_hitl_ticket(
        self,
        ticket_id: int,
        reviewer_name: str,
        action: str,
        verified_answer: str,
        reviewer_notes: str = "",
        add_to_verified_cache: bool = True,
    ) -> Optional[Dict[str, Any]]:
        ticket = self.get_hitl_ticket(ticket_id)
        if not ticket:
            return None

        now = self._now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE hitl_queue
                SET status = ?, reviewer_name = ?, verified_answer = ?,
                    reviewer_notes = ?, reviewed_at = ?
                WHERE ticket_id = ?
                """,
                (action, reviewer_name, verified_answer, reviewer_notes, now, ticket_id),
            )

            if add_to_verified_cache and action in ("APPROVED", "CORRECTED"):
                conn.execute(
                    """
                    INSERT INTO verified_qa_cache (
                        normalized_question, original_question, verified_answer,
                        reviewer_name, reviewer_notes, source_ticket_id, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(normalized_question) DO UPDATE SET
                        verified_answer = excluded.verified_answer,
                        reviewer_name = excluded.reviewer_name,
                        reviewer_notes = excluded.reviewer_notes,
                        source_ticket_id = excluded.source_ticket_id,
                        updated_at = excluded.updated_at
                    """,
                    (
                        ticket["normalized_question"],
                        ticket["question"],
                        verified_answer,
                        reviewer_name,
                        reviewer_notes,
                        ticket_id,
                        now,
                    ),
                )

        return self.get_hitl_ticket(ticket_id)

    def lookup_verified_cache(self, question: str) -> Optional[Dict[str, Any]]:
        norm = normalize_text(question)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM verified_qa_cache WHERE normalized_question = ?",
                (norm,),
            ).fetchone()
            return dict(row) if row else None

    def list_audit_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM query_audit_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            results = []
            for r in rows:
                d = dict(r)
                d["citations"] = json.loads(d.pop("citations_json", "[]"))
                d["citations_verified"] = bool(d["citations_verified"])
                d["requires_hitl"] = bool(d["requires_hitl"])
                results.append(d)
            return results

    def get_ethics_stats(self) -> Dict[str, Any]:
        """Statistik audit kepatuhan etika syariah untuk dasbor & laporan ilmiah."""
        with self._connect() as conn:
            total_queries = conn.execute("SELECT COUNT(*) FROM query_audit_logs").fetchone()[0]
            status_rows = conn.execute(
                "SELECT guardrail_status, COUNT(*) AS cnt FROM query_audit_logs GROUP BY guardrail_status"
            ).fetchall()
            avg_latency = conn.execute("SELECT COALESCE(AVG(latency_ms), 0) FROM query_audit_logs").fetchone()[0]
            avg_score = conn.execute("SELECT COALESCE(AVG(top_score), 0) FROM query_audit_logs").fetchone()[0]

            hitl_rows = conn.execute(
                "SELECT status, COUNT(*) AS cnt FROM hitl_queue GROUP BY status"
            ).fetchall()
            verified_cache_count = conn.execute("SELECT COUNT(*) FROM verified_qa_cache").fetchone()[0]

        status_breakdown = {row["guardrail_status"]: row["cnt"] for row in status_rows}
        hitl_breakdown = {row["status"]: row["cnt"] for row in hitl_rows}

        return {
            "total_queries": total_queries,
            "status_breakdown": status_breakdown,
            "avg_latency_ms": round(float(avg_latency), 2),
            "avg_top_similarity": round(float(avg_score), 4),
            "hitl_breakdown": hitl_breakdown,
            "hitl_pending": hitl_breakdown.get("PENDING", 0),
            "verified_cache_count": verified_cache_count,
        }
