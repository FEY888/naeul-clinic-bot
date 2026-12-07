# 설계 지침: kr-fin-sentiment에서 배운 점

참고 저장소: https://github.com/Bum-Soo-Kim/kr-fin-sentiment (2026-12-07 기준으로 읽음)

이 문서는 위 저장소의 설계에서 **가져올 점**과 **따라 하지 않을 점**을 정리한 지침이다.
적용 대상은 두 프로젝트다.

- **한의원 봇:** 나을한의원 안내책자 Q&A 봇 (RAG)
- **Pharma AX:** 식약처 공공데이터 기반 식별약 프로젝트 (외부 API + 에이전트)

기준은 하나다. **신입이 쓴 것처럼 누가 봐도 쉬운 코드, 그리고 면접에서 한 줄씩 설명할 수 있는 설계.**

---

## 1. 저장소 구조 요약

| 파일 | 역할 | 외부 의존 |
| --- | --- | --- |
| `scoring.py` | 점수 계산 (순수 로직) | 없음 |
| `finbert.py` | 모델 추론, 네이버 뉴스 호출 | torch, transformers, requests |
| `app.py` | FastAPI 엔드포인트 | fastapi |
| `tests/test_scoring.py` | `scoring.py`만 테스트 | pytest |
| `Dockerfile` | CPU용 torch, 모델 가중치를 이미지에 포함 | |
| `.github/workflows/test.yml` | push마다 테스트 | |

핵심은 **계산 로직(`scoring.py`)에 외부 의존이 하나도 없다**는 점이다.
그래서 테스트가 모델도 네트워크도 없이 돌아가고, CI는 수 GB짜리 torch 없이 pytest만 설치한다.

---

## 2. 가져올 점

### 규칙 1. 판단은 `services/`, 외부 호출은 `clients/`로 나눈다

가장 중요한 규칙이다.

- **`services/`**: 입력을 받아 결과를 돌려주는 순수 함수. 네트워크, DB, LLM을 직접 부르지 않는다.
- **`clients/`**: LLM, 외부 API를 부르는 얇은 함수. 판단 로직을 넣지 않는다.
- **`routers/`**: 둘을 이어 붙인다.

이렇게 나누면 판단 로직은 LLM과 API 없이 빠르게 테스트할 수 있다.
테스트에서 유료 API를 부르지 않는다는 원칙도 자연스럽게 지켜진다.

| 프로젝트 | `services/` (순수 로직) | `clients/` (외부 호출) |
| --- | --- | --- |
| 한의원 봇 | 책자 나누기(chunking), 진단 질문 거르기(가드레일), 프롬프트 만들기 | LLM 호출, 임베딩 호출 |
| Pharma AX | 사용자 설명을 검색 조건으로 바꾸기, 식약처 응답 정리 | 식약처 API 호출, LLM 호출 |

**판단 기준:** 이 함수를 테스트하려면 인터넷이 필요한가? 필요하면 `clients/`, 아니면 `services/`.

### 규칙 2. 테스트 이름은 "무엇을 보장하는지" 문장으로 짓는다

참고 저장소 예시:

- `test_neutral_article_does_not_move_the_score`
- `test_older_article_weighs_half`
- `test_market_headline_keeps_a_quarter_weight`

테스트 목록만 읽어도 규칙 설명서가 된다.

| 프로젝트 | 예시 |
| --- | --- |
| 한의원 봇 | `test_diagnosis_question_is_refused`, `test_long_section_is_split_into_chunks`, `test_prompt_includes_only_retrieved_chunks` |
| Pharma AX | `test_white_round_tablet_becomes_color_and_shape_filter`, `test_missing_imprint_is_left_out_of_filter`, `test_empty_api_result_returns_empty_list` |

### 규칙 3. 테스트 데이터는 도우미 함수로 만든다

참고 저장소는 `article(title, label, score, confidence, time_w)` 하나로 가짜 기사를 만든다.
테스트마다 긴 dict를 직접 쓰지 않아서, 각 테스트에서 **무엇이 다른지**만 눈에 들어온다.

- 한의원 봇: `make_chunk(text, section="진료 안내")`
- Pharma AX: `make_pill(name="타이레놀정", color="하양", shape="원형")`

### 규칙 4. 경계값을 테스트한다

참고 저장소의 `test_score_ends`는 가장 부정적일 때 0점, 중립일 때 5점, 가장 긍정적일 때 10점을 확인한다.
양 끝과 가운데를 확인하면 계산식 실수를 대부분 잡는다.

- 한의원 봇: 빈 질문, 책자에 없는 질문, 아주 긴 질문
- Pharma AX: 검색 결과 0건, 1건, 아주 많은 건

### 규칙 5. 외부 호출에는 항상 timeout을 건다

참고 저장소는 모든 요청에 `timeout=10`을 붙였다.
timeout이 없으면 상대 서버가 응답하지 않을 때 내 서버도 같이 멈춘다.

- 이름 있는 상수로 둔다. 예: `EXTERNAL_API_TIMEOUT_SECONDS = 10`
- LLM 호출, 식약처 API 호출 모두 적용한다.

### 규칙 6. 시간대를 명시한다

참고 저장소는 `ZoneInfo("Asia/Seoul")`로 한국 시간을 명시했다.
서버(Docker, 클라우드)는 보통 UTC로 돌아서, 시간대를 안 쓰면 9시간이 어긋난다.

- 한의원 봇: 질문 기록 시각, "오늘 진료하나요?" 같은 질문 처리
- Pharma AX: 데이터 수집 시각

### 규칙 7. 무거운 것은 처음 필요할 때 읽고, `/health`는 가볍게 둔다

참고 저장소는 모델을 첫 요청 때 읽고, `/health`는 모델 없이 바로 응답한다.
배포 환경은 서버가 살아 있는지 `/health`로 자주 확인하므로 여기서 무거운 작업을 하면 안 된다.

- 두 프로젝트 모두 `GET /health`는 `{"status": "ok"}`만 돌려준다.
- DB 연결 확인이 필요하면 나중에 따로 만든다.

### 규칙 8. 동시 요청을 생각한다

참고 저장소는 모델 추론에 잠금을 걸고, 주석에 이유를 적었다.

> Sync handlers run on FastAPI's threadpool. Share one forward at a time.

FastAPI의 `def` 엔드포인트는 여러 스레드에서 동시에 실행된다.
전역 변수나 공유 객체를 바꾸는 코드는 동시에 실행돼도 안전한지 확인한다.

- 기본 해결책은 **전역 상태를 만들지 않는 것**이다. 데이터는 DB에, 연결은 `Depends()`로 받는다.
- 잠금이 꼭 필요하면 주석으로 이유를 적는다.

### 규칙 9. README에 방법과 한계를 정직하게 쓴다

참고 저장소 README는 점수 공식을 그대로 설명하고, 틀릴 수 있는 경우도 적었다.

> `삼성`처럼 종목명보다 짧게 적힌 기사는 시황으로 들어갈 수 있다.

두 프로젝트 README에 들어갈 항목:

1. 무엇을 하는가 (한 줄)
2. 실행 방법 (명령 하나)
3. 테스트 방법 (명령 하나)
4. 어떻게 동작하는가 (답을 찾는 방법, 점수나 검색 방식)
5. **한계** (어떤 질문은 못 하는지, 어디서 틀릴 수 있는지)
6. 실행 예시 (날짜와 함께)

한계를 먼저 밝히면 면접에서 오히려 강점이 된다.

### 규칙 10. CI는 테스트에 필요한 것만 설치한다

참고 저장소 CI는 `poetry install --only dev`로 pytest만 설치한다.
규칙 1을 지켰기 때문에 가능하다. 테스트가 무거운 패키지를 요구하지 않는다.

- 두 프로젝트 모두 GitHub Actions에서 push마다 `pytest`를 돌린다.
- 테스트는 LLM이나 외부 API를 부르지 않는다 (mock 사용).

### 규칙 11. Docker 이미지에 무거운 준비물을 미리 넣는다

참고 저장소는 모델 가중치를 빌드할 때 받아 두고, 실행 중에는 인터넷에서 받지 않게 막았다.
컨테이너를 새로 띄울 때마다 다시 받지 않아서 시작이 빠르다.

- 한의원 봇에서 로컬 임베딩 모델을 쓰게 되면 같은 방식을 쓴다.
- 외부 LLM API만 쓰면 해당 없음.

---

## 3. 따라 하지 않을 점

| 참고 저장소 | 우리 방식 | 이유 |
| --- | --- | --- |
| 데이터를 dict로 주고받음 | **Pydantic 모델** 사용 | 필드 이름 오타를 잡고, FastAPI 응답 검증과 `/docs` 문서가 자동으로 된다 |
| `to_json()`으로 응답을 직접 변환 | **반환 타입 / `response_model`** | FastAPI가 걸러 주고 직렬화해 준다 |
| 짧은 변수명 (`H`, `r`, `w`, `num`, `den`, `art`) | 풀어서 쓴다 (`headers`, `response`, `weight`) | 처음 보는 사람이 바로 읽을 수 있어야 한다 |
| 네이버 비공식 API | **식약처 공식 공공데이터 API** | 비공식 API는 예고 없이 바뀌고, 이용 약관 문제가 생길 수 있다 |
| 실패해도 200 + `errors` 배열 | 실패는 **4xx/5xx 상태 코드** | 클라이언트가 상태 코드만 보고 성공과 실패를 구분한다 |
| `KeyError`를 넓게 잡음 | 예상한 예외만 잡고, 메시지를 분명히 | 다른 버그까지 같이 숨겨진다 |
| 모델 정확도 평가 없음 | **평가 데이터셋으로 정답률 측정** | "어떻게 검증했나요?"가 AI 개발자 면접 단골 질문이다 |
| Poetry | **uv** | 더 빠르고, FastAPI 공식 권장 도구다 |

---

## 4. 프로젝트별 적용 체크리스트

### 한의원 봇

- [ ] `services/chunking.py`: 책자를 조각으로 나누는 순수 함수 + 테스트
- [ ] `services/guardrail.py`: 진단, 처방, 증상 상담 질문을 거르는 순수 함수 + 테스트
- [ ] `services/prompt.py`: 검색된 조각으로 프롬프트를 만드는 순수 함수 + 테스트
- [ ] `clients/llm.py`: LLM 호출만 담당, timeout 적용
- [ ] 테스트에서 LLM은 mock
- [ ] `GET /health`는 가볍게
- [ ] 질문 기록 시각은 한국 시간대 명시
- [ ] 평가: 책자 기반 질문 20~30개와 기대 답으로 정답률 측정
- [ ] README에 "답할 수 있는 것 / 거절하는 것 / 틀릴 수 있는 경우" 작성

### Pharma AX

- [ ] `services/pill_filter.py`: 사용자 설명(색, 모양, 각인)을 검색 조건으로 바꾸는 순수 함수 + 테스트
- [ ] `services/pill_result.py`: 식약처 응답을 Pydantic 모델로 정리하는 순수 함수 + 테스트
- [ ] `clients/mfds_api.py`: 식약처 API 호출만 담당, timeout 적용, API 키는 환경 변수
- [ ] 테스트에서 식약처 API와 LLM은 mock (저장해 둔 응답 예시 사용)
- [ ] 검색 결과 0건, 1건, 여러 건 경계값 테스트
- [ ] 평가: 알려진 낱알 사진/설명 → 식별 결과 정확도 측정
- [ ] README에 "식별 가능한 정보 / 한계(각인 없는 약 등)" 작성

---

## 5. 한 줄 요약

**판단은 순수 함수로 빼서 테스트하고, 외부 호출은 얇게 감싸서 mock한다.
데이터는 Pydantic으로, 이름은 풀어서, 한계는 README에 정직하게.**
