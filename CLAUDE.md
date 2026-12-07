# 나을한의원 Q&A 봇 - 프로젝트 지침

전역 지침(`~/.claude/CLAUDE.md`)을 따르고, 이 프로젝트에만 해당하는 규칙을 여기에 둔다. 충돌하면 이 파일이 우선한다.

## 무엇을 만드나
- 나을한의원 안내책자 내용으로만 답하는 Q&A 봇. 포트폴리오이자 실제 한의원에서 쓸 서비스.
- 순서: 프로젝트 준비 → 책자 텍스트 정리 → LLM 호출 → RAG(pgvector) → 평가·가드레일 → 배포.

## 코드 기준
- 실무 방식을 따르되 **신입이 쓴 것처럼 누가 봐도 쉬운 코드**. 영리한 코드, 미리 만드는 추상화(Repository 패턴, 추상 클래스, 인터페이스)는 쓰지 않는다.
- 설계 지침: `docs/design-lessons.md`. 새 기능을 만들 때 4장 체크리스트를 확인한다.
- 데이터는 dict 대신 Pydantic/SQLModel 모델로 주고받는다. 이름은 풀어서 쓴다.
- 코드 주석은 "왜"만 쓴다. 한 줄씩 설명은 코드가 아니라 채팅에서 한다.

## 폴더 역할
필요해질 때 파일을 추가한다. 지금 없는 폴더를 미리 만들지 않는다.

| 위치 | 역할 | NestJS로 치면 |
| --- | --- | --- |
| `app/main.py` | 앱 생성, 라우터 등록 | `main.ts` + `AppModule` |
| `app/config.py` | `.env` 설정 읽기 | `ConfigModule` |
| `app/db.py` | DB 엔진, `SessionDep` | `TypeOrmModule` |
| `app/models.py` | DB 테이블 (SQLModel) | Entity |
| `app/schemas.py` | 요청/응답 모양 | DTO |
| `app/routers/` | API 주소 | Controller |
| `app/services/` | 판단·계산 (순수 로직) | Service |
| `app/clients/` | 외부 호출 (LLM, 임베딩) | HttpService 래퍼 |

**핵심 규칙:** 판단은 `services/`, 외부 호출은 `clients/`.
기준은 "이 함수를 테스트하려면 인터넷이 필요한가?"다. 필요하면 `clients/`, 아니면 `services/`.

## 데이터와 답변 원칙
- 데이터는 **원장님이 허락한 안내책자 내용만** 쓴다. 환자 정보(예약, 상담 기록 등)는 절대 넣지 않는다.
- 봇은 책자에 있는 내용(진료 시간, 위치, 프로그램 안내 등)만 답한다. **진단, 처방, 증상 상담처럼 보이는 질문은 거절**한다 (의료법 위험).
- 사용자 질문 원문을 로그에 남기지 않는다.

## 테스트
- 순수 로직(`services/`)은 단위 테스트, API는 `TestClient`로 테스트한다.
- 테스트에서 LLM·임베딩 등 외부 유료 API를 부르지 않는다. mock을 쓴다.
- 테스트 이름은 무엇을 보장하는지 문장으로 짓는다. 예: `test_diagnosis_question_is_refused`

## 명령
파이썬 도구는 항상 `uv run`을 붙여 `.venv` 안에서 실행한다.
```bash
cp .env.example .env      # 처음 한 번, 값 채우기
uv sync                   # 패키지 설치
docker compose up -d      # PostgreSQL 17 + pgvector (127.0.0.1:5470)
uv run fastapi dev        # 개발 서버 (http://127.0.0.1:8000, 문서는 /docs)
uv run pytest             # 테스트
uv run ruff check .       # 린트
uv run ruff format .      # 포맷 (커밋 전에)
```
- DB 호스트 포트는 5470이다. 5440·5441·5445·5450·5460은 다른 프로젝트가 쓴다. 바꾸면 `compose.yaml`, `app/config.py`, `tests/test_config.py`를 같이 고친다.
- `app/__init__.py`는 지우지 않는다. 없으면 `fastapi dev`가 `app` 패키지를 못 찾는다.
