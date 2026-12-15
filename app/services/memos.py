"""Validation, memo operations, and the data passed to views."""
from dataclasses import dataclass
from datetime import datetime, timezone

from app.models.memo import Memo
from app.repositories.memos import MemoRepository

CATEGORIES = ("일상", "학습", "아이디어")
TITLE_LIMIT = 80
BODY_LIMIT = 4_000


@dataclass(frozen=True)
class MemoDraft:
    title: str = ""
    body: str = ""
    category: str = CATEGORIES[0]


@dataclass(frozen=True)
class MemoView:
    id: int
    title: str
    body: str
    category: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_record(cls, memo: Memo) -> "MemoView":
        return cls(memo.id, memo.title, memo.body, memo.category, memo.created_at, memo.updated_at)


class MemoNotFound(Exception):
    """The requested memo has no matching database row."""


class InvalidMemo(Exception):
    def __init__(self, errors: dict[str, str]) -> None:
        super().__init__("Invalid memo")
        self.errors = errors


def validate_draft(draft: MemoDraft) -> MemoDraft:
    normalized = MemoDraft(draft.title.strip(), draft.body.strip(), draft.category.strip())
    errors = {}
    if not normalized.title:
        errors["title"] = "제목을 입력해 주세요."
    elif len(normalized.title) > TITLE_LIMIT:
        errors["title"] = f"제목은 {TITLE_LIMIT}자까지 작성할 수 있습니다."
    if not normalized.body:
        errors["body"] = "내용을 입력해 주세요."
    elif len(normalized.body) > BODY_LIMIT:
        errors["body"] = f"내용은 {BODY_LIMIT:,}자까지 작성할 수 있습니다."
    if normalized.category not in CATEGORIES:
        errors["category"] = "목록에서 분류를 선택해 주세요."
    if errors:
        raise InvalidMemo(errors)
    return normalized


def utc_now() -> datetime:
    """Store UTC clock values without an offset in SQLite."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class MemoService:
    def __init__(self, repository: MemoRepository) -> None:
        self.repository = repository

    def list(self, query: str = "", limit: int | None = None) -> list[MemoView]:
        return [MemoView.from_record(memo) for memo in self.repository.list(query.strip(), limit)]

    def _require_memo(self, memo_id: int) -> Memo:
        memo = self.repository.get(memo_id)
        if memo is None:
            raise MemoNotFound
        return memo

    def get(self, memo_id: int) -> MemoView:
        return MemoView.from_record(self._require_memo(memo_id))

    def create(self, draft: MemoDraft) -> MemoView:
        clean = validate_draft(draft)
        now = utc_now()
        memo = Memo(
            title=clean.title,
            body=clean.body,
            category=clean.category,
            created_at=now,
            updated_at=now,
        )
        return MemoView.from_record(self.repository.save(memo))

    def update(self, memo_id: int, draft: MemoDraft) -> MemoView:
        memo = self._require_memo(memo_id)
        clean = validate_draft(draft)
        memo.title = clean.title
        memo.body = clean.body
        memo.category = clean.category
        memo.updated_at = utc_now()
        return MemoView.from_record(self.repository.save(memo))

    def delete(self, memo_id: int) -> None:
        self.repository.delete(self._require_memo(memo_id))
