"""Common Jinja rendering and template paths."""
from pathlib import Path

from fastapi import Request
from fastapi.responses import Response
from fastapi.templating import Jinja2Templates

PROJECT = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(directory=PROJECT / "templates")


def render(request: Request, template: str, *, status_code: int = 200, **context: object) -> Response:
    return templates.TemplateResponse(
        request=request, name=template, context=context, status_code=status_code,
    )
