"""Read and write memo rows through the SQLAlchemy session."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memo import Memo


class MemoRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self, title: str = "", limit: int | None = None) -> list[Memo]:
        statement = select(Memo).order_by(Memo.updated_at.desc(), Memo.id.desc())
        if title:
            statement = statement.where(Memo.title.contains(title, autoescape=True))
        if limit is not None:
            statement = statement.limit(limit)
        return list(self.session.scalars(statement))

    def get(self, memo_id: int) -> Memo | None:
        # The primary key is a positive SQLite signed 64-bit integer.
        if not 0 < memo_id < 2**63:
            return None
        return self.session.get(Memo, memo_id)

    def save(self, memo: Memo) -> Memo:
        self.session.add(memo)
        self.session.commit()
        return memo

    def delete(self, memo: Memo) -> None:
        self.session.delete(memo)
        self.session.commit()
