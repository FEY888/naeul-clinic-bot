# 청킹 방법 비교해 본 기록

책자를 어떻게 잘라야(청킹) 검색이 잘 되는지 궁금해서, 방법 세 개를 같은 질문으로 비교해 봤다.
날짜: 2026-12-11

## 결과부터

| 방법                                    | 조각 수 | Hit Rate@3      | 커밋      |
| --------------------------------------- | ------- | --------------- | --------- |
| A. `##` 섹션 단위 (처음 방식)           | 28      | 22/29 (76%)     | `3f3862f` |
| B. `###` 소제목 단위                    | 40      | 25/29 (86%)     | `59b8ae3` |
| B + D. 소제목 단위 + 제목도 같이 임베딩 | 40      | **26/29 (90%)** | `237704a` |

최종으로 **B + D**를 쓰기로 했다.

## 어떻게 쟀나

- **질문 29개**를 만들고, 질문마다 "답이 책자 몇 번 섹션에 있는지"를 정답으로 적었다.
  같은 내용이 두 섹션에 있으면 둘 다 정답으로 쳤다. (예: 공진단은 6번 가격표, 20번 효능)
  책자 내용이 들어 있어서 `data/eval_questions.json`에 두고 git에는 안 올렸다.
- **Hit Rate@3**로 점수를 냈다. 정답 섹션이 검색 결과 상위 3개 안에 들어오면 맞힌 걸로 친다.
  봇이 GPT한테 조각을 3개 보내니까 3개 안에만 있으면 GPT가 답할 수 있다.
- 채점은 `app/services/evaluation.py`의 `is_hit`가 한다. 조각 제목이 `"0."`처럼 정답 번호 + 점으로 시작하면 맞힌 거다.
  처음엔 점 없이 비교하려 했는데, 그러면 `"12. 태반약침"`이 1번 섹션으로 잡혀서 점까지 붙였다. 테스트도 만들어 뒀다.
- **한 번에 하나만 바꿨다.** 질문, 임베딩 모델(`text-embedding-3-small`), 검색 방식, 검색 개수(3)는 그대로 두고 청킹만 바꿨다.
  여러 개를 같이 바꾸면 점수가 올라도 뭐 때문인지 모르니까.

## A. `##` 섹션 단위 (처음 방식)

책자를 `## ` 제목마다 잘랐다. 섹션 하나 = 조각 하나.

```python
# app/services/chunking.py
def split_into_chunks(brochure_text: str) -> list[BrochureChunk]:
    text = "\n" + brochure_text
    sections = text.split(SECTION_HEADING)  # "\n## "
    ...
```

```python
# scripts/load_brochure.py
chunks = split_into_chunks(brochure_text)
...
contents.append(chunk.content)  # 내용만 임베딩
```

**22/29 (76%)** 나왔다.

놓친 걸 보니까 7개 중 **5개가 전부 0번 섹션(한의원 기본 정보)** 이었다.
(차 세울 데 있어요?, 전화번호 알려주세요, 휠체어 타고 갈 수 있어요?, 교통사고 후유증도 치료하나요?, 예약할 수 있나요?)

0번 섹션에는 소개, 진료시간, 주소, 전화번호, 주차, 진료 분야, 의료진, 편의시설이 한 조각에 다 들어 있다.
그래서 이 조각이 "한의원 전반"을 가리키게 되고, 전화번호나 휠체어 같은 작은 정보로는 안 찾아지는 거였다.

특히 "차 세울 데 있어요?"는 쌍화탕, 생맥산이 나왔다. "차"를 자동차가 아니라 한방**차**로 알아들은 것 같다.

## B. `###` 소제목 단위

0번 섹션이 너무 크니까, 섹션 안에 `### ` 소제목이 있으면 한 번 더 잘랐다. 소제목이 없는 섹션은 그대로 둔다.
조각 제목은 `"0. 한의원 기본 정보 > 주차"`처럼 지었다. 여전히 `"0."`으로 시작해서 채점 함수를 그대로 쓸 수 있다.

```python
# app/services/chunking.py
SUBSECTION_HEADING = "\n### "


# 원래 함수에 heading만 추가했다. 기본값이 있어서 원래 쓰던 곳은 안 고쳐도 된다.
def split_into_chunks(
    brochure_text: str, heading: str = SECTION_HEADING
) -> list[BrochureChunk]:
    text = "\n" + brochure_text
    sections = text.split(heading)
    ...


def split_into_subsection_chunks(brochure_text: str) -> list[BrochureChunk]:
    chunks = []
    for section in split_into_chunks(brochure_text):
        subsections = split_into_chunks(section.content, heading=SUBSECTION_HEADING)

        if subsections:
            for subsection in subsections:
                chunks.append(
                    BrochureChunk(
                        title=f"{section.title} > {subsection.title}",
                        content=subsection.content,
                    )
                )
        else:
            chunks.append(section)
    return chunks
```

```diff
# scripts/load_brochure.py
-from app.services.chunking import split_into_chunks
+from app.services.chunking import split_into_subsection_chunks
 ...
-    chunks = split_into_chunks(brochure_text)
+    chunks = split_into_subsection_chunks(brochure_text)
```

테스트도 두 개 추가했다: `test_splits_by_subsection`, `test_section_without_subsection_stays_whole`

처음 돌렸을 때 점수가 A랑 **완전히 똑같이** 나왔다. 놓친 목록 제목까지 똑같아서 이상했는데, DB를 다시 안 채우고 바로 채점한 거였다 ㅋㅋ
청킹 코드를 바꿔도 `load_brochure`를 다시 돌리기 전까지는 DB에 옛날 조각이 그대로 있다.

DB 다시 채우고 재니까 **25/29 (86%)**. 0번 섹션 질문 3개(차 세울 데, 전화번호, 교통사고 후유증)를 새로 맞혔다.
"차 세울 데"가 드디어 맞았다.

사실 소제목으로 자르면 오히려 나빠지는 질문도 있을 줄 알았다. 예를 들어 우황청심원 조각은 내용에 "우황청심원"이라는 말이 없고 제목에만 있어서 못 찾을 것 같았다.
근데 재 보니까 나빠진 건 하나도 없었다. 예상은 틀릴 수 있으니까 재 봐야 한다.

약점도 하나 있다. 섹션 안에서 첫 `###` 앞에 있는 글은 버려진다.
지금 책자에서는 사진 파일 이름, 출처 메모, 광고 문구 한 줄 정도라 그냥 뒀다.

## B + D. 제목도 같이 임베딩

남은 실패를 보니까 공통점이 있었다. **답의 단서가 제목에만 있었다.**
"편의시설 및 서비스", "까스퀵 (한방소화약)", "장누수 증후군" 이런 식으로.
그래서 임베딩할 때 내용 앞에 제목을 붙였다. DB에 저장하는 `title`, `content`는 그대로고, 숫자로 바꿀 때 쓰는 글만 바뀐다.

```diff
# scripts/load_brochure.py
     contents = []
     for chunk in chunks:
-        contents.append(chunk.content)
+        contents.append(f"{chunk.title}\n{chunk.content}")
```

**26/29 (90%)**. 장누수 질문을 새로 맞혔다. 한 줄 바꿔서 한 문제 오름.

## 아직 못 맞히는 것

| 질문                      | 정답           | 왜 그런 것 같은지                                               |
| ------------------------- | -------------- | --------------------------------------------------------------- |
| 휠체어 타고 갈 수 있어요? | 0번 (편의시설) | 편의시설 조각이 짧은 목록이라 뭘 가리키는지 흐린 것 같다        |
| 예약할 수 있나요?         | 0번 (편의시설) | 위랑 같음                                                       |
| 체했을 때 먹는 약 있어요? | 7번 (소화약)   | 소화 얘기가 여러 섹션에 흩어져 있고, 이 섹션은 내용이 거의 표다 |

휠체어, 예약은 단어가 책자에 그대로 있어서 키워드 검색을 섞으면(하이브리드 검색) 잡을 수 있을 것 같다. 다음에 해 볼 후보.

## 여기서 멈춘 이유

- 틀린 질문을 보고 고치고, 또 **같은 질문으로** 재는 걸 계속하면 이 29문제만 잘 맞히는 봇이 된다.
  시험 문제만 외워서 점수 올리는 거랑 같다(과적합). 실제 환자는 다르게 물어본다.
- 질문이 29개뿐이라 한 문제가 3.4%나 된다. 한두 문제 차이는 진짜 좋아진 건지 우연인지 구분이 안 된다.
- 실제 환자 질문을 50~100개 모으면 그때 다시 해 볼 생각이다.

## 안 해 본 것

- C. 고정 길이로 자르기 (500자씩, 100자 겹치게)
- LangChain 텍스트 분할기랑 비교
- 검색 개수(3) 바꾸기, 다른 임베딩 모델

## 다시 해 보려면

```bash
# 청킹을 바꿨으면 꼭 DB부터 다시 채운다. 안 그러면 옛날 조각으로 채점된다.
uv run python -m scripts.load_brochure
uv run python -m scripts.evaluate_search

# 방법마다 바뀐 코드 보기
git show 59b8ae3   # B
git show 237704a   # B + D
```
