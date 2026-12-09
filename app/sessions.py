"""Gestión de sesiones de administrador."""

import hmac
import os
from datetime import datetime, timedelta

from .db import get_conn

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
SESSION_HOURS = int(os.getenv("SESSION_HOURS", "8"))
ADMIN_SESSION_HOURS = int(os.getenv("ADMIN_SESSION_HOURS", "12"))


def create_admin_session() -> str:
    import secrets
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=ADMIN_SESSION_HOURS)
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO admin_sessions (token, expires_at) VALUES (?, ?)",
            (token, expires_at.isoformat()),
        )
        conn.commit()
    return token


def is_admin(request) -> bool:
    from fastapi import Request
    if not isinstance(request, Request):
        return False
    token = request.cookies.get("admin_session")
    if not token:
        return False
    with get_conn() as conn:
        row = conn.execute(
            "SELECT expires_at FROM admin_sessions WHERE token = ?", (token,)
        ).fetchone()
    if not row:
        return False
    return datetime.fromisoformat(row["expires_at"]) > datetime.utcnow()


def delete_admin_session(token: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM admin_sessions WHERE token = ?", (token,))
        conn.commit()
