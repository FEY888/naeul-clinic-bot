from pydantic import BaseModel

SECTION_HEADING = "\n## "
SUBSECTION_HEADING = "\n### "


class BrochureChunk(BaseModel):
    title: str
    content: str


def split_into_chunks(
    brochure_text: str, heading: str = SECTION_HEADING
) -> list[BrochureChunk]:
    text = "\n" + brochure_text
    sections = text.split(heading)

    chunks = []
    for section in sections[1:]:
        lines = section.split("\n")
        title = lines[0].strip()
        content = "\n".join(lines[1:]).strip()
        if content:
            chunks.append(BrochureChunk(title=title, content=content))
    return chunks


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
