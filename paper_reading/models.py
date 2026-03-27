from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Figure:
    number: int
    caption: str
    page_index: int
    mentions: list[str] = field(default_factory=list)
    image_paths: list[Path] = field(default_factory=list)


@dataclass
class Part:
    label: str
    title: str
    section_label: str
    section_title: str
    content: str
    page_indexes: list[int] = field(default_factory=list)


@dataclass
class Section:
    label: str
    title: str
    content: str
    parts: list[Part] = field(default_factory=list)
    page_indexes: list[int] = field(default_factory=list)


@dataclass
class Paper:
    title: str
    source_pdf: Path
    abstract: str
    full_text: str
    sections: list[Section]
    figures: list[Figure]
    page_texts: list[str] = field(default_factory=list)
