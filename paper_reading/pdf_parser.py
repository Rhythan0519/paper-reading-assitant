from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader

from paper_reading.models import Figure, Paper
from paper_reading.segmenter import build_sections
from paper_reading.utils import clean_heading_text, normalize_whitespace


FIGURE_PATTERN = re.compile(
    r"(?im)^\s*(?:fig(?:ure)?\.?)\s*(\d+)\s*[:.\-]?\s*(.+?)(?=\n(?:fig(?:ure)?\.?\s*\d+|table\s*\d+|algorithm\s*\d+|references|appendix|[IVXLCDM]+\.\s+[A-Z])\b|\Z)",
    re.DOTALL,
)


def parse_pdf(pdf_path: Path) -> Paper:
    reader = PdfReader(str(pdf_path))
    page_texts = [normalize_whitespace(page.extract_text() or "") for page in reader.pages]
    full_text = "\n\n".join(filter(None, page_texts))
    full_text = _trim_back_matter(full_text)

    title = _extract_title(reader, page_texts, pdf_path)
    abstract = _extract_abstract(full_text)
    figures = _extract_figures(full_text)
    sections = build_sections(full_text, page_texts)

    return Paper(
        title=title,
        source_pdf=pdf_path,
        abstract=abstract,
        full_text=full_text,
        sections=sections,
        figures=figures,
        page_texts=page_texts,
    )


def _trim_back_matter(full_text: str) -> str:
    patterns = [
        r"\nR\s*\n?EFERENCES\b",
        r"\nREFERENCES\b",
        r"\nACKNOWLEDGMENT\b",
        r"\nACKNOWLEDGEMENTS\b",
    ]
    cut_positions = []
    for pattern in patterns:
        match = re.search(pattern, full_text, flags=re.IGNORECASE)
        if match:
            cut_positions.append(match.start())
    if not cut_positions:
        return full_text
    return full_text[: min(cut_positions)].strip()


def _extract_title(reader: PdfReader, page_texts: list[str], pdf_path: Path) -> str:
    metadata_title = reader.metadata.get("/Title") if reader.metadata else None
    if metadata_title:
        return clean_heading_text(str(metadata_title))

    first_page = page_texts[0] if page_texts else ""
    lines = [clean_heading_text(line) for line in first_page.splitlines()]
    filtered = [
        line for line in lines
        if line
        and "IEEE" not in line.upper()
        and "VOL." not in line.upper()
        and "ABSTRACT" not in line.upper()
        and len(line.split()) > 4
    ]
    return filtered[0] if filtered else pdf_path.stem


def _extract_abstract(full_text: str) -> str:
    match = re.search(
        r"(?is)\babstract\b\s*[—\-:]*\s*(.+?)(?=\bindex terms\b|\bkeywords\b|\bI\.\s+)",
        full_text,
    )
    if not match:
        return ""
    return normalize_whitespace(match.group(1))


def _extract_figures(full_text: str) -> list[Figure]:
    figures: list[Figure] = []
    seen: set[int] = set()
    for match in FIGURE_PATTERN.finditer(full_text):
        number = int(match.group(1))
        if number in seen:
            continue
        seen.add(number)
        caption = normalize_whitespace(match.group(2))
        figures.append(Figure(number=number, caption=caption, page_index=-1))
    return figures
