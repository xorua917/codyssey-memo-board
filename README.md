# 메모 보관함

메모를 작성하고 제목으로 찾는 개인 기록장입니다. 일상·학습·아이디어로 분류할 수 있습니다.

**Python 3.10+ · FastAPI · Jinja2 · SQLAlchemy · SQLite**

<!-- codyssey:toc:start -->
[빠른 시작](#빠른-시작) · [주요 기능](#주요-기능) · [실행 화면](#실행-화면) · [보너스 과제](#보너스-과제) · [요청과 저장 흐름](#요청과-저장-흐름) · [설계 확장](#설계-확장) · [테스트](#테스트)
<!-- codyssey:toc:end -->

![메모 작성과 목록 탐색, 최근 메모가 보이는 홈 화면](docs/home.webp)

예시 데이터를 입력한 뒤 `http://localhost:8000/`에 접속해 캡처한 홈 화면입니다.

## 빠른 시작

1. Python 3.10 이상으로 프로젝트 폴더에 가상환경을 만듭니다.
2. 가상환경의 Python으로 `requirements.txt`에 적힌 패키지를 설치합니다.
3. Uvicorn을 실행합니다. 터미널에 `Application startup complete.`가 표시되면 브라우저에서 접속합니다. [localhost:8000](http://localhost:8000/)

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

<details>
<summary>macOS / Linux 실행 명령</summary>

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

</details>

첫 실행 때 프로젝트 루트에 `database.db`가 생성됩니다.

## 주요 기능

| 동작 | 경로 | 화면 또는 응답 |
| --- | --- | --- |
| 홈 | `GET /` | 작성·목록 링크, 최근 메모 최대 3개 |
| 목록·검색 | `GET /memos?q=검색어` | 최근 수정순 목록과 제목 검색 |
| 등록 | `GET /memos/new` → `POST /memos` | 작성 폼에서 저장 후 상세로 이동 |
| 상세 | `GET /memos/{id}` | 번호·제목·내용·분류·작성 및 수정 시각 |
| 수정 | `GET /memos/{id}/edit` → `POST /memos/{id}/edit` | 기존 값을 채운 폼에서 저장 후 상세로 이동 |
| 삭제 | `GET /memos/{id}/delete` → `POST /memos/{id}/delete` | 확인 화면에서 삭제 후 목록으로 이동 |

작성·수정 폼에서 취소하면 목록으로 돌아갑니다. 메모를 찾지 못했을 때는 조회·수정·삭제 각각의 상황을 안내하는 404 화면에서 목록으로 이동할 수 있습니다.

## 실행 화면

![제목 검색과 분류별 메모가 보이는 목록](docs/list.webp)

메모 카드를 누르면 상세가 열립니다. 화면은 시스템의 밝은·어두운 테마 설정을 따릅니다.

<details>
<summary>모바일 상세와 어두운 테마</summary>

![작성 시각과 수정·삭제 버튼이 보이는 모바일 상세](docs/detail-mobile.webp)

![어두운 테마의 메모 목록과 제목 검색](docs/dark-list.webp)

</details>

<details>
<summary>등록·수정·삭제 화면</summary>

![제목, 분류, 내용을 입력한 새 메모 폼](docs/create.webp)

![저장된 메모의 값을 불러온 수정 폼](docs/edit.webp)

![메모 제목과 취소·삭제 버튼을 표시하는 확인 화면](docs/delete.webp)

</details>

## 보너스 과제

| 과제 | 구현 결과 | 검증 근거 |
| --- | --- | --- |
| `G-001` 제목 검색 | GET 쿼리 `q`를 받아 SQLAlchemy의 `contains(autoescape=True)`로 제목을 부분 검색합니다. `%`와 `_`도 입력한 문자 그대로 찾습니다. | [제목 필터와 특수문자 검색](tests/test_memo_board.py#L167) |
| `G-002` 서버 입력 검증 | 공백만 있는 제목·내용, 글자 수 초과, 허용 범위 밖의 분류를 검사합니다. 오류가 나면 422와 함께 폼에서 입력값과 필드별 안내를 보여 줍니다. | [필수값과 입력 유지](tests/test_memo_board.py#L188) · [길이와 분류 제한](tests/test_memo_board.py#L207) |
| `G-003` 수정·삭제 화면 | 상세에 수정·삭제 버튼을 두고, 삭제 확인 화면에 대상 제목과 상세로 돌아가는 취소 링크를 제공합니다. | [수정 후 새로고침](tests/test_memo_board.py#L132) · [삭제 확인·취소](tests/test_memo_board.py#L147) |

## 요청과 저장 흐름

### 프로젝트 구조

```text
app/
├── main.py          서버·라우터 구성, 404 화면
├── database.py      엔진과 요청별 DB 세션
├── routers/         URL·폼을 처리하고 응답을 선택
├── services/        입력 규칙과 메모 작업
├── repositories/    쿼리와 저장 트랜잭션
└── models/          SQLAlchemy Memo 매핑
templates/           Jinja2 화면
tests/               실제 HTTP와 SQLite 통합 테스트
```

```text
브라우저  →  라우터  →  서비스  →  저장소  →  SQLite
브라우저  ←  Jinja2 HTML  ←  라우터  ←  화면용 데이터
```

| 계층 | 담당하는 일 |
| --- | --- |
| [라우터](app/routers/memos.py) | URL·폼·상태 코드처럼 HTTP에 관한 결정을 담당합니다. |
| [서비스](app/services/memos.py) | 제목·내용·분류의 검증과 저장 시각처럼 메모에 적용할 규칙을 담당합니다. |
| [저장소](app/repositories/memos.py) | SQLAlchemy `Session`으로 쿼리·정렬·저장 트랜잭션을 담당합니다. |
| [모델](app/models/memo.py) · [DB 설정](app/database.py) | `Memo`의 테이블·컬럼 구조를 정의하고, `Depends`에 요청별 세션을 제공합니다. 요청이 끝나면 세션을 닫습니다. |
| [템플릿](templates/) | 화면용 데이터를 Jinja2 HTML로 표현합니다. |

예를 들어 `GET /memos/3`은 `MemoService.get(3)`을 호출합니다. 서비스가 ORM 행을 `MemoView`로 변환하면, 라우터가 이를 `memo`로 전달해 `TemplateResponse`가 `memo_detail.html`의 제목과 본문을 채웁니다. [상세 템플릿](templates/memo_detail.html)

### 폼 입력과 PRG

GET은 조회와 폼 표시용이고, POST는 데이터 변경용입니다. `GET /memos/new`는 작성 폼을 표시합니다. 사용자가 제목·내용·분류를 입력해 보내면 `POST /memos`의 `read_draft()`가 `Form()` 값 세 개를 `MemoDraft`로 묶습니다. 단순한 데이터 클래스에 입력 원문을 담으면 서비스가 공백과 길이, 분류를 함께 검사할 수 있고, 실패한 폼에도 입력값과 필드별 오류를 다시 표시할 수 있습니다.

필드 타입이나 요청 스키마를 선언할 때는 Pydantic 폼 모델도 사용할 수 있습니다. 파싱 단계에서 생긴 오류를 HTML 폼으로 보여 주려면 `RequestValidationError`를 받아 초안과 오류를 템플릿에 연결해야 합니다. 제목 공백과 허용 분류 같은 업무 규칙은 서비스에 두면 등록과 수정에서 함께 사용합니다. [FastAPI 폼 모델](https://fastapi.tiangolo.com/tutorial/request-form-models/) · [요청 검증 오류 처리](https://fastapi.tiangolo.com/tutorial/handling-errors/#override-request-validation-exceptions)

등록·수정·삭제가 성공하면 `RedirectResponse(status_code=303)`로 응답합니다. 예시 메모 3번을 만들면 브라우저는 `POST /memos → 303 → GET /memos/3?notice=created` 순서로 이동합니다. 새로고침은 마지막 GET을 실행하므로 같은 메모가 다시 등록되지 않습니다. POST 응답으로 HTML을 바로 보내면 브라우저가 새로고침 때 POST 재전송을 요청할 수 있고, 재전송을 허용하면 등록이 다시 실행될 수 있습니다. [새로고침과 행 수 검증](tests/test_memo_board.py#L113)

### ORM과 SQLite 직접 조회

`Memo`는 `memos` 테이블의 한 행을 나타냅니다. `id`는 기본 키, `title`과 `body`는 제목과 내용, `category`는 분류 문자열입니다. `created_at`과 `updated_at`은 UTC 작성·수정 시각입니다. 서비스에서 제목은 80자, 본문은 4,000자로 검사합니다.

1. **조회** 저장소가 `Session.get(Memo, id)`로 한 행을 읽고, 목록은 `select(Memo)`를 `Session.scalars()`로 실행합니다. 서비스가 화면용 `MemoView`로 변환합니다.
2. **저장** 등록 시 서비스가 새 `Memo`를 만들고, 수정 시 조회된 객체의 필드를 갱신합니다. 저장소는 `Session.add()`로 객체를 세션에 두고 `commit()`으로 변경을 DB에 반영합니다.
3. **삭제** 서비스가 삭제 대상을 찾으면 저장소가 `Session.delete()`로 표시하고 `commit()`으로 행 삭제를 확정합니다. [SQLAlchemy Session](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)

프로젝트 폴더에서 가상환경의 Python으로 SQLite 파일을 읽기 전용으로 조회합니다.

```console
python -c "import sqlite3; db = sqlite3.connect('file:database.db?mode=ro', uri=True); print(*db.execute('SELECT id, title, category, updated_at FROM memos ORDER BY id'), sep='\n'); db.close()"
```

같은 쿼리로 예시 메모를 저장한 SQLite 파일을 직접 조회한 결과입니다.

```text
(1, '주말 동네 산책', '일상', '2026-12-15 13:32:14.251809')
(2, '작은 독서 기록장', '아이디어', '2026-12-15 13:32:14.270114')
(3, 'FastAPI 요청 흐름 정리', '학습', '2026-12-15 13:32:14.270114')
```

## 설계 확장

### 레이어 분리와 유지보수

한 핸들러가 폼 파싱과 빈 제목 검사, SQL 실행, HTML까지 처리하면 등록과 수정에 같은 검증이 흩어집니다. 제목 제한을 바꿀 때 두 경로 중 하나만 수정하면 저장 규칙이 달라지고, 빈 제목 검사 하나를 재현하기 위해서도 서버와 DB를 함께 띄우게 됩니다.

이 앱은 `MemoService.create()`와 `update()`에서 `validate_draft()`를 함께 호출합니다. 검증 함수는 `MemoDraft`만 받아 서버나 DB 없이 테스트할 수 있습니다. 서비스 작업에서 저장 동작을 확인할 때는 생성자로 넘기는 저장소를 테스트 대역으로 교체할 수 있습니다. HTTP 통합 테스트에서는 SQLite를 연결해 422 응답과 행이 저장되지 않았는지를 함께 확인합니다. [검증 코드](app/services/memos.py) · [빈 입력 통합 테스트](tests/test_memo_board.py#L188)

### DB 교체 · SQLite에서 PostgreSQL로

| 변경 위치 | 적용할 작업 |
| --- | --- |
| `app/main.py`와 `app/database.py` | `MEMO_BOARD_DB`를 해석하는 파일 경로 설정과 디렉터리 생성을 SQLite에 한정합니다. PostgreSQL에서는 환경에서 읽은 `postgresql+psycopg://…` 접속 URL을 `create_engine()`에 넘기고, `check_same_thread`는 SQLite 연결에만 적용합니다. 새 환경에 Psycopg 3 드라이버를 설치합니다. |
| `app/models/memo.py`와 저장소 | `sqlite_autoincrement`에 대응하는 기본 키 생성 방식과 컬럼 범위를 정합니다. 날짜·문자열 타입과 `contains()`의 검색 결과를 새 DB에서 확인합니다. |
| 데이터 이관과 테스트 | 기존 행의 ID·작성/수정 시각을 포함해 새 DB로 옮기고, 다음 자동 ID가 기존 최대값과 충돌하지 않는지 확인합니다. PostgreSQL 테스트 DB에서 생성·조회·검색·수정·삭제와 재연결 후 조회를 재실행합니다. |

`get_session()`이 새 엔진에 연결된 SQLAlchemy `Session`을 주입하면, `MemoRepository`의 ORM CRUD와 `MemoService`의 검증을 재사용할 수 있습니다. [엔진 및 세션 설정](app/database.py) · [SQLAlchemy PostgreSQL 연결과 Psycopg](https://docs.sqlalchemy.org/en/20/dialects/postgresql.html#psycopg)

### 연관관계 추가 · 분류 테이블과 마이그레이션

현재 분류는 `Memo.category` 문자열입니다. 분류를 별도 관리하려면 `Category(id, name)`에 이름 유일 제약을 두고, `Memo.category_id`를 `categories.id`의 외래 키로 연결합니다. 하나의 분류가 여러 메모에 대응하므로 ORM에 `Category.memos`와 `Memo.category` 관계를 연결합니다. [SQLAlchemy 일대다 관계](https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html#one-to-many)

1. 기존 DB를 백업하고 Alembic 리비전에서 `categories`와 임시로 NULL을 허용하는 `category_id`를 추가합니다. SQLite 연결에는 외래 키 검사를 활성화합니다. [SQLite 외래 키 설정](https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#foreign-key-support)
2. 기존 메모의 분류 이름을 중복 없이 삽입하고, 이름을 기준으로 각 메모의 `category_id`를 채웁니다. 기존 행 수, 매핑 누락, 참조 무결성을 검증합니다.
3. 관계로 분류를 읽고 쓰도록 서비스와 저장소를 전환합니다. 분류 선택지는 ID를 제출하고 상세 화면은 이름을 표시합니다. `category_id`에 `NOT NULL`과 외래 키의 `ON DELETE RESTRICT`를 적용해 사용 중인 분류를 보호합니다. 전환을 검증한 뒤 기존 문자열 컬럼을 정리합니다.

현재 초기화의 `Base.metadata.create_all()`은 테이블 생성에 쓰입니다. 기존 스키마 변경은 리비전으로 적용하며, SQLite에서 제약을 바꿀 때는 Alembic 배치 모드로 데이터를 복사해 테이블을 재구성할 수 있습니다. [SQLAlchemy 스키마 마이그레이션](https://docs.sqlalchemy.org/en/20/core/metadata.html#altering-database-objects-through-migrations) · [Alembic SQLite 배치 모드](https://alembic.sqlalchemy.org/en/latest/batch.html)

### HTML SSR에서 JSON REST API로 전환

별도 `/api/memos` 라우터에서 JSON 요청을 Pydantic 스키마로 받고 `MemoDraft`로 변환합니다. `MemoService`의 목록·상세·등록·수정·삭제와 `MemoRepository`의 ORM 저장을 호출하고, `MemoView`를 응답 스키마로 직렬화합니다. JSON의 시각에는 UTC를 명시하고, 반환 필드는 FastAPI의 `response_model`로 선언합니다. [FastAPI 응답 모델](https://fastapi.tiangolo.com/tutorial/response-model/)

API 계약은 조회 `200`, 등록 `201`, 전체 수정 `PUT /api/memos/{id}`에 `200`, 삭제 `204`로 설계할 수 있습니다. `MemoNotFound`와 `InvalidMemo`는 각각 `404`, `422` JSON으로 매핑합니다. 화면을 별도 프런트엔드로 옮길 때는 Jinja2 폼과 303 화면 전환을 API 호출 후 화면 상태 갱신으로 바꿉니다. 기존 SSR 요청은 현재 라우터에서 처리하고, 전환 과정에서 API의 JSON 스키마와 오류 계약을 별도로 테스트합니다.

## 테스트

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

macOS에서는 `.venv/bin/python -m unittest discover -s tests -v`를 사용합니다. 테스트는 임시 SQLite 파일과 로컬 HTTP 서버로 동작합니다. [테스트 소스](tests/test_memo_board.py)

- 실제 HTML 응답과 CRUD, 저장 후 303과 새로고침, 없는 메모의 404
- 제목 검색과 필수값·길이 검증, 삭제 확인과 취소
- SQLite 직접 조회와 서버 재시작 후 데이터 유지
