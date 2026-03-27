from __future__ import annotations

import re

from paper_reading.models import Part, Section
from paper_reading.utils import clean_heading_text, normalize_whitespace


SECTION_PATTERN = re.compile(
    r"(?m)^(?P<label>[IVXLCDM]+)\s*\.\s*(?P<title>[A-Z0-9 \-&,/'.’]+)$"
)
PART_PATTERN = re.compile(
    r"(?m)^(?P<label>[A-H])\s*\.\s*(?P<title>[A-Z][\w \-&,/'.’]+)$"
)


def build_sections(full_text: str, page_texts: list[str]) -> list[Section]:
    full_text = _merge_wrapped_headings(full_text)
    section_matches = list(SECTION_PATTERN.finditer(full_text))
    sections: list[Section] = []

    if not section_matches:
        return [Section(label="I", title="Full Paper", content=full_text, page_indexes=list(range(len(page_texts))))]

    for index, match in enumerate(section_matches):
        start = match.start()
        end = section_matches[index + 1].start() if index + 1 < len(section_matches) else len(full_text)
        label = match.group("label")
        title = clean_heading_text(match.group("title"))
        content = normalize_whitespace(full_text[match.end():end])
        page_indexes = _locate_pages(content, page_texts)
        parts = _build_parts(label, title, content, page_texts)
        sections.append(
            Section(
                label=label,
                title=title,
                content=content,
                parts=parts,
                page_indexes=page_indexes,
            )
        )
    return sections


def _build_parts(section_label: str, section_title: str, section_content: str, page_texts: list[str]) -> list[Part]:
    section_content = _merge_wrapped_headings(section_content)
    matches = list(PART_PATTERN.finditer(section_content))
    if not matches:
        return []

    parts: list[Part] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(section_content)
        title = clean_heading_text(match.group("title"))
        content = normalize_whitespace(section_content[match.end():end])
        if len(content) < 120:
            continue
        parts.append(
            Part(
                label=match.group("label"),
                title=title,
                section_label=section_label,
                section_title=section_title,
                content=content,
                page_indexes=_locate_pages(content, page_texts),
            )
        )
    return parts


def _locate_pages(content: str, page_texts: list[str]) -> list[int]:
    probe = normalize_whitespace(content)[:200]
    if not probe:
        return []

    pages: list[int] = []
    for page_index, page_text in enumerate(page_texts):
        if probe[:80] and probe[:80] in page_text:
            pages.append(page_index)
    return pages


def _merge_wrapped_headings(text: str) -> str:
    lines = text.splitlines()
    merged_lines: list[str] = []
    index = 0

    while index < len(lines):
        current = lines[index].strip()
        normalized = _normalize_heading_marker(current)
        if _is_heading_start(normalized):
            heading = normalized
            lookahead = index + 1
            while lookahead < len(lines):
                candidate = lines[lookahead].strip()
                if not _is_heading_continuation(candidate):
                    break
                heading = f"{heading} {candidate}"
                lookahead += 1
            merged_lines.append(heading)
            index = lookahead
            continue

        merged_lines.append(lines[index])
        index += 1

    return "\n".join(merged_lines)


def _is_heading_start(line: str) -> bool:
    return bool(SECTION_PATTERN.match(line) or PART_PATTERN.match(line))


def _is_heading_continuation(line: str) -> bool:
    if not line:
        return False
    if _is_heading_start(line):
        return False
    if line.endswith((".", ":", ";", ",")):
        return False
    words = line.split()
    if len(words) > 6:
        return False
    if re.search(r"\d{3,}", line):
        return False
    if words[0] in {"In", "The", "This", "We", "Our", "There", "Those", "These"}:
        return False
    if len(words) == 1 and len(line) == 1:
        return False
    if re.search(r"[,:;]$", line):
        return False
    if not re.fullmatch(r"[A-Za-z0-9 \-&,/'.’]+", line):
        return False

    # Wrapped heading lines in these PDFs are usually all-caps fragments
    # or a very short title-cased tail such as "Workflow".
    all_caps_like = line.upper() == line
    short_title_tail = len(words) <= 2 and all(re.fullmatch(r"[A-Z][a-zA-Z0-9-]*", word) for word in words)
    return all_caps_like or short_title_tail


def _normalize_heading_marker(line: str) -> str:
    return re.sub(r"^([IVXLCDM]+|[A-H])\s+\.\s*", r"\1. ", line)
