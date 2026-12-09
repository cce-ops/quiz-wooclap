"""Ajustes en tiempo de ejecución para Quiz Wooclap."""

import os

from .db import get_conn

RUNTIME_KEYS = (
    "lamb_api_base", "lamb_api_key", "lti_consumer_key", "lti_secret",
    "ia_base_url", "ia_api_key", "ia_model",
)
SECRET_KEYS = ("lamb_api_key", "lti_secret", "ia_api_key")

_ENV_SEED = {
    "lamb_api_base": "LAMB_API_BASE",
    "lamb_api_key": "LAMB_API_KEY",
    "lti_consumer_key": "LTI_CONSUMER_KEY",
    "lti_secret": "LTI_SECRET",
    "ia_base_url": "IA_BASE_URL",
    "ia_api_key": "IA_API_KEY",
    "ia_model": "IA_MODEL",
}


def get(key: str) -> str | None:
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def set_value(key: str, value: str) -> None:
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO settings (key, value) VALUES (?, ?)
               ON CONFLICT (key) DO UPDATE SET value = excluded.value""",
            (key, value),
        )


def is_configured() -> bool:
    return all(get(k) for k in RUNTIME_KEYS)


def public_view() -> dict:
    view = {}
    for key in RUNTIME_KEYS:
        value = get(key)
        if key in SECRET_KEYS:
            view[key + "_set"] = bool(value)
        else:
            view[key] = value or ""
    return view


def seed_from_env() -> None:
    for key, env_name in _ENV_SEED.items():
        if get(key) is None:
            env_value = os.getenv(env_name, "").strip()
            if env_value:
                set_value(key, env_value)
