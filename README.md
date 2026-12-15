# 메모 보관함

오늘 배운 것과 떠오른 생각을 기록하는 작은 게시판입니다. 메모를 작성하고 제목으로 찾은 뒤, 상세 화면에서 수정하거나 삭제할 수 있습니다.

**Python 3.10+ · FastAPI · Jinja2 · SQLAlchemy · SQLite**

[빠른 시작](#빠른-시작) · [주요 기능](#주요-기능) · [보너스 과제](#보너스-과제) · [요청과 저장 흐름](#요청과-저장-흐름) · [테스트](#테스트)

![메모 작성과 목록 탐색, 최근 메모가 보이는 홈 화면](docs/home.webp)

예시 메모를 작성한 뒤 캡처한 화면입니다. [메모 목록](docs/list.webp) · [모바일 상세 화면](docs/detail-mobile.webp)

## 빠른 시작

Python 3.10 이상으로 프로젝트 폴더에서 아래 순서대로 실행합니다.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**macOS / Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

터미널에 `Application startup complete.`가 표시되면 [localhost:8000](http://localhost:8000/)을 엽니다. 첫 실행 때 프로젝트 루트에 `database.db`가 생성됩니다.

## 주요 기능

| 동작 | 경로 | 화면 또는 응답 |
| --- | --- | --- |
| 홈 | `GET /` | 작성·목록 링크, 최근 메모 최대 3개 |
| 목록·검색 | `GET /memos?q=검색어` | 최근 수정순 목록과 제목 검색 |
| 등록 | `GET /memos/new` → `POST /memos` | 작성 폼에서 저장 후 상세로 이동 |
| 상세 | `GET /memos/{id}` | 번호·제목·내용·분류·작성 및 수정 시각 |
| 수정 | `GET /memos/{id}/edit` → `POST /memos/{id}/edit` | 기존 값을 채운 폼에서 저장 후 상세로 이동 |
| 삭제 | `GET /memos/{id}/delete` → `POST /memos/{id}/delete` | 확인 화면에서 삭제 후 목록으로 이동 |

작성·수정 폼에 목록으로 돌아가는 취소 링크가 있습니다. 메모가 없거나 삭제된 경우에는 목록 링크가 있는 404 안내 화면을 표시합니다.

## 보너스 과제

| 과제 | 구현 결과 | 검증 근거 |
| --- | --- | --- |
| `G-001` 제목 검색 | GET 쿼리 `q`를 받아 SQLAlchemy의 `contains(autoescape=True)`로 제목을 부분 검색합니다. `%`와 `_`도 입력한 문자 그대로 찾습니다. | [제목 필터와 특수문자 검색](tests/test_memo_board.py#L167) |
| `G-002` 서버 입력 검증 | 공백만 있는 제목·내용, 글자 수 초과, 허용 범위 밖의 분류를 검사합니다. 오류가 나면 422와 함께 폼에서 입력값과 필드별 안내를 보여 줍니다. | [필수값과 입력 유지](tests/test_memo_board.py#L188) · [길이와 분류 제한](tests/test_memo_board.py#L207) |
| `G-003` 수정·삭제 화면 | 상세에 수정·삭제 버튼을 두고, 삭제 확인 화면에 대상 제목과 상세로 돌아가는 취소 링크를 제공합니다. | [수정 후 새로고침](tests/test_memo_board.py#L132) · [삭제 확인·취소](tests/test_memo_board.py#L147) |

## 요청과 저장 흐름

```text
브라우저  →  라우터  →  서비스  →  저장소  →  SQLite
브라우저  ←  Jinja2 HTML  ←  라우터  ←  화면용 데이터
```

| 계층 | 담당하는 일 |
| --- | --- |
| [라우터](app/routers/memos.py) | GET에서 화면을 요청하고 POST에서 HTML 폼의 `Form()` 값을 받습니다. 결과에 따라 Jinja2 화면이나 리다이렉트를 반환합니다. |
| [서비스](app/services/memos.py) | 제목·내용·분류를 검사하고 시각을 기록합니다. `MemoDraft`로 폼 입력을 받고 `MemoView`로 화면에 전달할 값을 만듭니다. |
| [저장소](app/repositories/memos.py) | SQLAlchemy `Session`으로 `Memo` 조회와 변경 저장을 담당합니다. |
| [모델](app/models/memo.py) · [DB 설정](app/database.py) | 단일 ORM 모델을 `memos` 테이블에 매핑합니다. `Depends`로 요청별 세션을 주입하고 요청이 끝나면 세션을 닫습니다. |
| [템플릿](templates/) | `TemplateResponse`가 렌더링할 홈·목록·상세·폼·삭제 확인·404 화면을 정의합니다. |

GET은 조회와 폼 표시용이고, POST는 데이터 변경용입니다. 등록·수정·삭제가 성공하면 `RedirectResponse(status_code=303)`로 응답합니다. 브라우저가 이동한 화면은 GET 응답이므로 새로고침해도 직전 POST가 다시 전송되지 않습니다.

기본 DB 파일의 저장 내용을 읽기 전용으로 확인할 수 있습니다. 작성·수정 시각은 UTC입니다.

```console
python -c "import sqlite3; db = sqlite3.connect('file:database.db?mode=ro', uri=True); print(*db.execute('SELECT id, title, category, updated_at FROM memos ORDER BY id'), sep='\n'); db.close()"
```

관련 문서 [FastAPI HTML 폼](https://fastapi.tiangolo.com/tutorial/request-forms/) · [Jinja2 템플릿 연결](https://fastapi.tiangolo.com/advanced/templates/) · [SQLAlchemy Session](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)

## 테스트

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

macOS에서는 `.venv/bin/python -m unittest discover -s tests -v`를 사용합니다. 테스트는 임시 SQLite 파일과 로컬 HTTP 서버로 동작합니다. [테스트 소스](tests/test_memo_board.py)

- 실제 HTML 응답과 CRUD, 저장 후 303과 새로고침, 없는 메모의 404
- 제목 검색과 필수값·길이 검증, 삭제 확인과 취소
- SQLite 직접 조회와 서버 재시작 후 데이터 유지
