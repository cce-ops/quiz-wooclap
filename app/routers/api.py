"""Endpoint proxy de IA para Quiz Wooclap."""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from .. import settings_store

router = APIRouter()


@router.post("/api/analizar")
async def api_analizar(request: Request):
    ia_base = settings_store.get("ia_base_url")
    ia_key = settings_store.get("ia_api_key")
    ia_model = settings_store.get("ia_model")

    if not all([ia_base, ia_key, ia_model]):
        return JSONResponse(
            {"error": "Servicio de IA no configurado."},
            status_code=500,
        )

    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Cuerpo inválido."}, status_code=400)

    texto = body.get("texto", "")
    num_preguntas = body.get("num_preguntas", 5)

    # Plantilla compatible con Gemini
    import httpx
    url = f"{ia_base.rstrip('/')}/models/{ia_model}:generateContent?key={ia_key}"

    prompt = (
        f"Genera {num_preguntas} preguntas tipo test con 4 opciones cada una "
        f"basándote en el siguiente texto. Devuelve JSON con: "
        f"{{\"preguntas\": [{{\"pregunta\": \"...\", \"opciones\": [\"A\",\"B\",\"C\",\"D\"], "
        f"\"correcta\": 0, \"explicacion\": \"...\"}}]}}. "
        f"Texto: {texto}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 2000},
    }

    try:
        async with httpx.AsyncClient(timeout=90.0) as client:
            resp = await client.post(url, json=payload)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=502)

    if resp.status_code >= 400:
        return JSONResponse({"error": f"IA respondió {resp.status_code}"}, status_code=502)

    try:
        data = resp.json()
    except Exception:
        return JSONResponse({"error": "Respuesta inválida de IA."}, status_code=502)

    # Extraer texto de respuesta Gemini
    texto_respuesta = ""
    try:
        texto_respuesta = data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        texto_respuesta = str(data)

    return JSONResponse({"texto": texto_respuesta, "num_preguntas": num_preguntas})
