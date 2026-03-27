from __future__ import annotations

from pathlib import Path

from paper_reading.models import Figure, Paper, Part, Section
from paper_reading.utils import slugify_title


def build_output_tree(
    paper: Paper,
    output_root: Path,
    index_body: str,
    section_bodies: dict[str, str],
    figure_bodies: dict[int, str],
) -> Path:
    paper_dir = output_root / slugify_title(paper.title)
    index_dir = paper_dir / "Index"
    figs_dir = paper_dir / "figs"

    index_dir.mkdir(parents=True, exist_ok=True)
    figs_dir.mkdir(parents=True, exist_ok=True)

    (index_dir / f"{slugify_title(paper.title)}.md").write_text(index_body, encoding="utf-8")

    for section in paper.sections:
        section_dir = paper_dir / f"section {section.label.lower()}"
        section_dir.mkdir(parents=True, exist_ok=True)
        if section.parts:
            for part in section.parts:
                key = _part_key(section, part)
                filename = f"part {part.label.lower()}.md"
                (section_dir / filename).write_text(section_bodies[key], encoding="utf-8")
        else:
            key = _section_key(section)
            filename = f"section {section.label.lower()}.md"
            (section_dir / filename).write_text(section_bodies[key], encoding="utf-8")

    for figure in paper.figures:
        body = figure_bodies[figure.number]
        (figs_dir / f"fig{figure.number}.md").write_text(body, encoding="utf-8")

    return paper_dir


def default_index_body(paper: Paper) -> str:
    lines = [
        f"# {paper.title}",
        "",
        "## Source",
        f"- PDF: `{paper.source_pdf}`",
        "",
        "## Abstract",
        paper.abstract or "Abstract not found from the PDF extraction.",
        "",
        "## Section Map",
    ]
    for section in paper.sections:
        lines.append(f"- {section.label}. {section.title}")
        if section.parts:
            for part in section.parts:
                lines.append(f"  - {part.label}. {part.title}")
    lines.extend(
        [
            "",
            "## Technical Highlights",
            "- This index was generated from the extracted PDF text.",
            "- If `OPENAI_API_KEY` is configured and `--llm` is enabled, the note will be richer and more interpretive.",
        ]
    )
    return "\n".join(lines).strip() + "\n"


def default_section_body(paper: Paper, section: Section, part: Part | None = None) -> str:
    title = f"{section.label}. {section.title}" if part is None else f"{section.label}.{part.label} {part.title}"
    content = section.content if part is None else part.content
    page_indexes = section.page_indexes if part is None else part.page_indexes
    page_text = ", ".join(str(index + 1) for index in page_indexes) if page_indexes else "unknown"

    lines = [
        f"# {title}",
        "",
        "## Reading Position",
        f"- Paper: {paper.title}",
        f"- Pages: {page_text}",
        "",
        "## Core Reading Note",
        _extractive_note(content),
        "",
        "## Original Excerpt",
        content[:5000].strip(),
    ]
    return "\n".join(lines).strip() + "\n"


def default_figure_body(paper: Paper, figure: Figure) -> str:
    lines = [
        f"# Figure {figure.number}",
        "",
        "## Caption",
        figure.caption or "Caption not found from extracted text.",
        "",
        "## Reading Note",
        _caption_based_figure_note(paper, figure),
    ]
    if figure.image_paths:
        lines.extend(
            [
                "",
                "## Extracted Images",
                *[f"- `{path}`" for path in figure.image_paths],
            ]
        )
    return "\n".join(lines).strip() + "\n"


def _extractive_note(content: str) -> str:
    paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
    first = paragraphs[0] if paragraphs else content[:800]
    second = paragraphs[1] if len(paragraphs) > 1 else ""
    return "\n".join(
        [
            "### 本部分要解决的问题",
            first[:600],
            "",
            "### 关键技术细节",
            second[:900] if second else "当前版本基于 PDF 文本抽取，建议配合 LLM 模式生成更完整的技术解读。",
            "",
            "### 阅读提示",
            "先关注这一部分的输入输出、优化目标、约束条件以及它与前一节的衔接。",
        ]
    )


def _caption_based_figure_note(paper: Paper, figure: Figure) -> str:
    return (
        f"这份说明基于图注自动生成。Figure {figure.number} 很可能用于支撑 `{paper.title}` 中某个系统模型、算法流程、"
        f"优化结果或实验对比。建议结合图注中的对象、坐标轴、曲线或模块关系阅读，并回到正文里搜索 `Fig. {figure.number}` "
        "查看作者在什么论证节点引用了这张图。"
    )


def _section_key(section: Section) -> str:
    return f"{section.label}"


def _part_key(section: Section, part: Part) -> str:
    return f"{section.label}.{part.label}"
