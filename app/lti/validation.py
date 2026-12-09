"""Validación OAuth de LTI 1.1."""

import hmac
import hashlib
from urllib.parse import urlencode, urlparse


def validate_launch(consumer_key: str, consumer_secret: str, params: dict) -> bool:
    """Valida la firma OAuth de un lanzamiento LTI 1.1."""
    oauth_signature = params.get("oauth_signature", "")
    params_copy = {k: v for k, v in params.items() if k != "oauth_signature"}

    # Normalizar parámetros
    sorted_params = sorted(params_copy.items())
    encoded_params = urlencode(sorted_params)

    # Construir la cadena base
    method = "POST"
    url = params.get("launch_presentation_return_url", "")
    if not url:
        url = "https://example.com/lti"
    base_string = f"{method}&{urlparse(url).geturl()}&{encoded_params}"

    # Calcular firma esperada
    key = f"{consumer_secret}&"
    expected = hmac.new(key.encode(), base_string.encode(), hashlib.sha1).hexdigest()

    return hmac.compare_digest(oauth_signature, expected)
