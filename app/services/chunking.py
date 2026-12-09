from pydantic import BaseModel

SECTION_HEADING = "\n## "


class BrochureChunk(BaseModel):
    title: str
    content: str


def split_into_chunks(brochure_text: str) -> list[BrochureChunk]:
    text = "\n" + brochure_text
    sections = text.split(SECTION_HEADING)

    chunks = []
    for section in sections[1:]:
        lines = section.split("\n")
        title = lines[0].strip()
        content = "\n".join(lines[1:]).strip()
        if content:
            chunks.append(BrochureChunk(title=title, content=content))
    return chunks
