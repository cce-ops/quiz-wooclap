"""Consola de administración para Quiz Wooclap."""

import hmac

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import sessions, settings_store
from .. import config

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def _check_credentials(username: str, password: str) -> bool:
    return (
        hmac.compare_digest(username, config.ADMIN_USERNAME)
        and hmac.compare_digest(password, config.ADMIN_PASSWORD)
    )


@router.get("/admin/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "admin_login.html", {"error": None})


@router.post("/admin/login")
async def login(request: Request):
    form = await request.form()
    if not _check_credentials(form.get("username", ""), form.get("password", "")):
        return templates.TemplateResponse(
            request, "admin_login.html", {"error": "Credenciales inválidas."},
            status_code=401,
        )
    token = sessions.create_admin_session()
    response = RedirectResponse(url="/admin", status_code=303)
    response.set_cookie("admin_session", token, httponly=True, samesite="lax",
                        max_age=config.ADMIN_SESSION_HOURS * 3600)
    return response


@router.post("/admin/logout")
def logout(request: Request):
    token = request.cookies.get("admin_session")
    if token:
        sessions.delete_admin_session(token)
    response = RedirectResponse(url="/admin/login", status_code=303)
    response.delete_cookie("admin_session")
    return response


@router.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    if not sessions.is_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    return templates.TemplateResponse(request, "admin.html", {
        "settings": settings_store.public_view(),
        "configured": settings_store.is_configured(),
        "lti_launch_url": config.LTI_LAUNCH_URL,
        "saved": request.query_params.get("saved") == "1",
    })


@router.post("/admin/settings")
async def save_settings(request: Request):
    if not sessions.is_admin(request):
        return JSONResponse({"error": "no autorizado"}, status_code=401)
    form = await request.form()

    for key in ("lamb_api_base", "lti_consumer_key", "ia_base_url", "ia_model"):
        value = (form.get(key) or "").strip()
        if value:
            settings_store.set_value(key, value)

    for key in ("lamb_api_key", "lti_secret", "ia_api_key"):
        value = (form.get(key) or "").strip()
        if value:
            settings_store.set_value(key, value)

    return RedirectResponse(url="/admin?saved=1", status_code=303)
