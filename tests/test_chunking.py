from app.services.chunking import split_into_chunks, split_into_subsection_chunks


def test_split_by_section():
    text = "## 진료 시간 \n평일 9시 \n## 주차 \n가능"

    chunks = split_into_chunks(text)

    assert len(chunks) == 2
    assert chunks[0].title == "진료 시간"
    assert chunks[0].content == "평일 9시"
    assert chunks[1].title == "주차"
    assert chunks[1].content == "가능"


# 소제목
def test_keeps_subheading():
    text = "## 오시는 길 \n### 주차 \n건물 안"

    chunks = split_into_chunks(text)

    assert len(chunks) == 1
    assert chunks[0].content == "### 주차 \n건물 안"


# 앞 글 버림
def test_skip_intro():
    text = "# 책자 제목 \n안내 책자\n## 진료 시간\n 평일 9시"

    chunks = split_into_chunks(text)

    assert len(chunks) == 1
    assert chunks[0].title == "진료 시간"


def test_skip_empty_section():
    text = "## 빈 섹션\n## 진료 시간\n평일 9시"

    chunks = split_into_chunks(text)

    assert len(chunks) == 1
    assert chunks[0].title == "진료 시간"


def test_empty_text():
    chunks = split_into_chunks("")

    assert chunks == []


def test_splits_by_subsection():
    text = "## 0. 기본 정보\n### 주차\n건물 안\n### 진료시간\n평일 9시"

    chunks = split_into_subsection_chunks(text)

    assert len(chunks) == 2
    assert chunks[0].title == "0. 기본 정보 > 주차"
    assert chunks[0].content == "건물 안"
    assert chunks[1].title == "0. 기본 정보 > 진료시간"


def test_section_without_subsection_stays_whole():
    text = "## 14. 소화환\n1통 18,000원"

    chunks = split_into_subsection_chunks(text)

    assert len(chunks) == 1
    assert chunks[0].title == "14. 소화환"
    assert chunks[0].content == "1통 18,000원"
