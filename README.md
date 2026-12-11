# 나을한의원 Q&A 봇

[![test](https://github.com/FEY888/naeul-clinic-bot/actions/workflows/test.yml/badge.svg)](https://github.com/FEY888/naeul-clinic-bot/actions/workflows/test.yml)

한의원 안내책자 내용으로만 답하는 RAG Q&A API입니다.
원장님 허락을 받은 안내책자만 사용하고, 실제 한의원에서 쓰는 것을 목표로 만들었습니다.

- **시범 채팅 화면:** http://54.206.137.166:3000/
- **API 문서:** http://54.206.137.166:3000/docs (Swagger에서 `POST /ask`로 바로 질문해 볼 수 있습니다)
- 예시 질문: `주차 돼요?`, `차 세울 데 있어요?`, `배 아픈데 침 맞아도 되나요?`

<img src="docs/demo.gif" alt="채팅 화면에서 주차 질문을 보내고 답변을 받는 모습" width="300">

## 무엇을 하나

| 질문 | 봇의 동작 |
| --- | --- |
| 진료 시간, 위치, 주차, 프로그램 안내 | 책자에서 관련 부분을 찾아 2~3문장으로 답합니다 |
| 책자에 없는 내용 | "안내문에 없는 내용이에요. 한의원으로 직접 문의해 주세요."라고 답합니다 |
| 진단, 처방, 증상 상담 | 답하지 않고 내원을 안내합니다 (의료법 때문) |

## 동작 흐름

```mermaid
flowchart LR
    Q[질문] --> G{가드레일<br/>진단·처방 질문?}
    G -- 예 --> R1[내원 안내문]
    G -- 아니요 --> E[질문 임베딩]
    E --> S[pgvector에서<br/>비슷한 조각 3개 검색]
    S --> P[프롬프트 만들기<br/>자료 + 질문]
    P --> L[GPT 답변]
```

책자는 미리 한 번 DB에 넣어 둡니다 (`scripts/load_brochure.py`).
책자를 소제목 단위로 자르고(40조각), 조각마다 임베딩을 만들어 PostgreSQL(pgvector)에 저장합니다.

## 기술 스택과 고른 이유

| 기술 | 이유 |
| --- | --- |
| FastAPI | 타입 힌트로 요청 검증과 API 문서(Swagger)가 자동으로 만들어집니다 |
| PostgreSQL + pgvector | 일반 DB와 벡터 검색을 한 곳에서 합니다. 벡터 DB를 따로 두지 않아도 됩니다 |
| SQLModel | 테이블 모델과 Pydantic 검증을 한 클래스로 씁니다 |
| OpenAI `text-embedding-3-small`, `gpt-5.4-mini` | 한국어 품질과 비용의 균형 |
| uv | 패키지 설치와 버전 고정(`uv.lock`)이 빠르고 간단합니다 |
| LangChain 미사용 | RAG 원리를 이해하려고 청킹, 검색, 프롬프트를 직접 구현했습니다 |

## 폴더 구조

```
app/
  routers/ask.py      POST /ask
  services/           판단·계산 (인터넷 불필요): 청킹, 검색, 프롬프트, 가드레일, 채점
  clients/llm.py      외부 호출 (인터넷 필요): OpenAI 임베딩, GPT
  models.py           DB 테이블 (StoredChunk, vector(1536))
scripts/
  load_brochure.py    책자 → 조각 → 임베딩 → DB 저장
  evaluate_search.py  검색 정확도(Hit Rate@3) 측정
```

기준은 "이 함수를 테스트하려면 인터넷이 필요한가?"입니다. 필요하면 `clients/`, 아니면 `services/`에 둡니다.
그래서 `services/`는 mock 없이 바로 테스트할 수 있습니다.

## 검색 정확도 실험

평가 질문 29개를 만들고, 정답 섹션이 검색 결과 상위 3개 안에 들어오는지(Hit Rate@3)로 청킹 방법을 비교했습니다.

| 방법 | Hit Rate@3 |
| --- | --- |
| A. `##` 섹션 단위 | 22/29 (76%) |
| B. `###` 소제목 단위 | 25/29 (86%) |
| B + 조각 제목도 같이 임베딩 | **26/29 (90%)** |

처음 방식에서는 "차 세울 데 있어요?"가 한방**차** 섹션을 찾았습니다.
주차 정보가 큰 "기본 정보" 섹션 안에 묻혀 있었기 때문이고, 소제목 단위로 자르면서 해결했습니다.
자세한 과정과 바뀐 코드는 [docs/chunking-experiment.md](docs/chunking-experiment.md)에 있습니다.

## 가드레일

1. **키워드 필터** (`app/services/guardrail.py`): "먹어도 되", "맞아도 되", "무슨 병" 같은 표현이 있으면 GPT를 부르지 않고 바로 내원을 안내합니다. 띄어쓰기를 지우고 비교합니다.
2. **프롬프트 규칙** (`app/services/prompt.py`): 키워드로 못 잡은 질문은 GPT에게 "자료로만 답하고, 진단·처방은 하지 말라"는 규칙으로 한 번 더 막습니다.

## 테스트와 CI

- 테스트 27개. OpenAI와 DB는 mock으로 바꿔서 **API 비용 없이** 빠르게 돌아갑니다.
- push할 때마다 GitHub Actions에서 `ruff check`, `ruff format --check`, `pytest`를 실행합니다.
  테스트가 외부 호출을 하지 않아서 CI에는 진짜 API 키를 넣지 않았습니다.

## 배포

```
EC2 (Ubuntu) ── Docker 컨테이너 (FastAPI) ──▶ RDS PostgreSQL 17 + pgvector
                         └──▶ OpenAI API
```

- 서버에서 `docker build` 후 `docker run --env-file .env`로 실행합니다. `--restart unless-stopped`로 재부팅 후에도 자동으로 켜집니다.
- DB 주소, 비밀번호, API 키는 모두 환경 변수입니다. 로컬과 운영이 **같은 코드, 같은 이미지**이고 `.env`만 다릅니다.
- 안내책자는 git과 Docker 이미지에 넣지 않았습니다. 서버에 잠깐 올려 DB에 넣은 뒤 바로 지웠습니다.

## 로컬에서 실행

```bash
cp .env.example .env        # 값 채우기 (OPENAI_API_KEY 등)
uv sync
docker compose up -d        # PostgreSQL 17 + pgvector (127.0.0.1:5470)
uv run python -m scripts.load_brochure   # data/brochure.md 필요
uv run fastapi dev          # http://127.0.0.1:8000/docs
```

안내책자(`data/`)는 비공개라 저장소에 없습니다. 직접 실행하려면 같은 형식(`##` 섹션, `###` 소제목)의 마크다운을 `data/brochure.md`에 두면 됩니다.

```bash
uv run pytest               # 테스트
uv run ruff check .         # 린트
```

## 한계와 다음에 할 것

- **남은 검색 실패 3개** ("휠체어 타고 갈 수 있어요?", "예약할 수 있나요?", "체했을 때 먹는 약 있어요?"): 단어가 책자에 그대로 있는 질문이라, 키워드 검색을 섞는 **하이브리드 검색**이 다음 후보입니다.
- **평가 질문이 29개뿐**입니다. 한 문제가 약 3.4%라, 실제 환자 질문을 더 모은 뒤 다시 실험할 계획입니다.
- **키워드 가드레일은 우회될 수 있습니다.** "두통이 계속되는데 괜찮을까요?"처럼 목록에 없는 표현은 GPT 규칙에 기대고 있습니다.
- 운영 개선: HTTPS, 요청 횟수 제한, 앱 전용 DB 사용자(최소 권한), 모니터링.
