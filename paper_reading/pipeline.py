from __future__ import annotations

from pathlib import Path

from paper_reading.config import PipelineConfig
from paper_reading.llm import DeepReadingGenerator
from paper_reading.pdf_parser import parse_pdf
from paper_reading.writer import (
    build_output_tree,
    default_figure_body,
    default_index_body,
    default_section_body,
)


def run_pipeline(config: PipelineConfig) -> Path:
    paper = parse_pdf(config.pdf_path)
    generator = DeepReadingGenerator(config)

    index_body = generator.paper_index(paper) or default_index_body(paper)

    section_bodies: dict[str, str] = {}
    for section in paper.sections:
        if section.parts:
            for part in section.parts:
                key = f"{section.label}.{part.label}"
                section_bodies[key] = (
                    generator.section_or_part_note(paper, section, part)
                    or default_section_body(paper, section, part)
                )
        else:
            key = section.label
            section_bodies[key] = (
                generator.section_or_part_note(paper, section)
                or default_section_body(paper, section)
            )

    figure_bodies: dict[int, str] = {}
    for figure in paper.figures:
        figure_bodies[figure.number] = generator.figure_note(paper, figure) or default_figure_body(paper, figure)

    return build_output_tree(
        paper=paper,
        output_root=config.output_root,
        index_body=index_body,
        section_bodies=section_bodies,
        figure_bodies=figure_bodies,
    )
