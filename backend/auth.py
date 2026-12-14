"""Modul Autentikasi & Kontrol Akses Role Khusus Ustadz / Verifikator (HITL)."""

import hashlib
import hmac
import secrets
from typing import Dict, List, Optional

from backend.config import settings


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class UstadzAuthManager:
    """
    Mengelola akun & sesi login khusus role Ustadz untuk Panel Verifikator HITL.
    Nama verifikator otomatis mengikuti identitas akun yang sedang login (anti-spoofing).
    """

    def __init__(self) -> None:
        self._accounts: Dict[str, Dict[str, str]] = {
            settings.ustadz_username.lower(): {
                "username": settings.ustadz_username,
                "password_hash": _sha256(settings.ustadz_password),
                "display_name": settings.ustadz_display_name,
                "bidang": "Verifikator Fatwa",
                "role": "ustadz",
            },
        }
        self._active_tokens: Dict[str, Dict[str, str]] = {}

    def authenticate(self, username: str, password: str) -> Optional[Dict[str, str]]:
        """Memverifikasi kredensial akun Ustadz dan mengembalikan sesi bertoken."""
        acct = self._accounts.get(username.strip().lower())
        if not acct:
            return None
        if not hmac.compare_digest(_sha256(password), acct["password_hash"]):
            return None

        token = secrets.token_urlsafe(24)
        session = {
            "token": token,
            "username": acct["username"],
            "display_name": acct["display_name"],
            "bidang": acct["bidang"],
            "role": acct["role"],
        }
        self._active_tokens[token] = session
        return session

    def validate_token(self, token: Optional[str]) -> Optional[Dict[str, str]]:
        if not token:
            return None
        return self._active_tokens.get(token.strip())

    def logout(self, token: Optional[str]) -> bool:
        if token and token in self._active_tokens:
            del self._active_tokens[token]
            return True
        return False

    def list_public_accounts(self) -> List[Dict[str, str]]:
        return [
            {
                "username": a["username"],
                "display_name": a["display_name"],
                "bidang": a["bidang"],
            }
            for a in self._accounts.values()
        ]


ustadz_auth = UstadzAuthManager()
