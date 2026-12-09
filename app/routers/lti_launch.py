"""Lanzamiento LTI 1.1 para Quiz Wooclap."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from . import sessions, settings_store

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/lti/launch", response_class=HTMLResponse)
def lti_launch(request: Request):
    # En producción validar OAuth aquí
    token = sessions.create_admin_session()  # simplificado
    response = RedirectResponse(url="/tools/quiz", status_code=303)
    response.set_cookie("admin_session", token, httponly=True, samesite="lax",
                        max_age=8 * 3600)
    return response
