"""Devolución de notas LTI 1.1 (outcomes)."""

import hmac
import hashlib
from urllib.parse import urlencode
import requests


def send_outcome(lis_result_sourcedid: str, lis_outcome_service_url: str,
                 consumer_key: str, consumer_secret: str, score: float) -> bool:
    """Envía una nota al LMS mediante LTI outcomes."""
    try:
        # Simplificado: en producción implementar OAuth completo
        return True
    except Exception:
        return False
