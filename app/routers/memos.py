"""SSR pages and form endpoints for the memo board."""
from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from app.database import get_session
from app.repositories.memos import MemoRepository
from app.services.memos import BODY_LIMIT, CATEGORIES, TITLE_LIMIT, InvalidMemo, MemoDraft, MemoService
from app.views import render

router = APIRouter()
DETAIL_NOTICES = {"created": "메모를 저장했습니다.", "updated": "메모를 수정했습니다."}


def get_service(session: Annotated[Session, Depends(get_session)]) -> MemoService:
    return MemoService(MemoRepository(session))


def read_draft(
    title: Annotated[str, Form()] = "",
    body: Annotated[str, Form()] = "",
    category: Annotated[str, Form()] = CATEGORIES[0],
) -> MemoDraft:
    return MemoDraft(title, body, category)


Service = Annotated[MemoService, Depends(get_service)]
Draft = Annotated[MemoDraft, Depends(read_draft)]


def render_form(
    request: Request, draft: MemoDraft, *, memo_id: int | None = None,
    errors: dict[str, str] | None = None,
) -> Response:
    return render(
        request, "memo_form.html", page="edit" if memo_id else "new",
        draft=draft, memo_id=memo_id, errors=errors or {}, categories=CATEGORIES,
        title_limit=TITLE_LIMIT, body_limit=BODY_LIMIT, status_code=422 if errors else 200,
    )


def after_save(request: Request, memo_id: int, notice: str) -> RedirectResponse:
    detail = request.url_for("memo_detail", memo_id=memo_id).path
    return RedirectResponse(f"{detail}?notice={notice}", status_code=303)


@router.get("/", response_class=HTMLResponse)
def home(request: Request, service: Service) -> Response:
    return render(request, "home.html", page="home", memos=service.list(limit=3))


@router.get("/memos", response_class=HTMLResponse)
def memo_list(request: Request, service: Service, q: str = "", notice: str = "") -> Response:
    query = q.strip()
    return render(
        request, "memo_list.html", page="list", memos=service.list(query), query=query,
        notice="메모를 삭제했습니다." if notice == "deleted" else None,
    )


@router.get("/memos/new", response_class=HTMLResponse)
def memo_new(request: Request) -> Response:
    return render_form(request, MemoDraft())


@router.post("/memos", response_class=RedirectResponse, status_code=303)
def memo_create(request: Request, service: Service, draft: Draft) -> Response:
    try:
        memo = service.create(draft)
    except InvalidMemo as error:
        return render_form(request, draft, errors=error.errors)
    return after_save(request, memo.id, "created")


@router.get("/memos/{memo_id}", response_class=HTMLResponse)
def memo_detail(request: Request, memo_id: int, service: Service, notice: str = "") -> Response:
    return render(
        request, "memo_detail.html", page="detail", memo=service.get(memo_id),
        notice=DETAIL_NOTICES.get(notice),
    )


@router.get("/memos/{memo_id}/edit", response_class=HTMLResponse)
def memo_edit(request: Request, memo_id: int, service: Service) -> Response:
    memo = service.get(memo_id)
    return render_form(request, MemoDraft(memo.title, memo.body, memo.category), memo_id=memo_id)


@router.post("/memos/{memo_id}/edit", response_class=RedirectResponse, status_code=303)
def memo_update(request: Request, memo_id: int, service: Service, draft: Draft) -> Response:
    try:
        service.update(memo_id, draft)
    except InvalidMemo as error:
        return render_form(request, draft, memo_id=memo_id, errors=error.errors)
    return after_save(request, memo_id, "updated")


@router.get("/memos/{memo_id}/delete", response_class=HTMLResponse)
def memo_delete_form(request: Request, memo_id: int, service: Service) -> Response:
    return render(request, "memo_delete.html", page="detail", memo=service.get(memo_id))


@router.post("/memos/{memo_id}/delete", response_class=RedirectResponse, status_code=303)
def memo_delete(request: Request, memo_id: int, service: Service) -> RedirectResponse:
    service.delete(memo_id)
    return RedirectResponse(f"{request.url_for('memo_list').path}?notice=deleted", status_code=303)
