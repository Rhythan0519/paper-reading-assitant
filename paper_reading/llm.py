from __future__ import annotations

from openai import OpenAI

from paper_reading.config import PipelineConfig
from paper_reading.models import Figure, Paper, Part, Section


class DeepReadingGenerator:
    def __init__(self, config: PipelineConfig) -> None:
        self.config = config
        self.client = (
            OpenAI(api_key=config.api_key, base_url=config.resolved_base_url)
            if config.llm_enabled
            else None
        )

    def paper_index(self, paper: Paper) -> str:
        prompt = f"""
You are helping create a detailed technical reading note for a research paper.

Paper title:
{paper.title}

Abstract:
{paper.abstract}

Section list:
{chr(10).join(f"- {s.label}. {s.title}" for s in paper.sections)}

Write a markdown note in Chinese with these sections:
1. 论文目标
2. 核心方法
3. 技术路线
4. 关键创新点
5. 章节导读
6. 值得精读的技术细节

Be concrete and technical.
""".strip()
        return self._complete(prompt) if self.client else ""

    def section_or_part_note(self, paper: Paper, section: Section, part: Part | None = None) -> str:
        target_title = f"{section.label}. {section.title}" if part is None else f"{section.label}.{part.label} {part.title}"
        content = section.content if part is None else part.content
        excerpt = content[: self.config.max_excerpt_chars]

        prompt = f"""
You are writing a close reading note for one portion of a research paper.

Paper title:
{paper.title}

Target section:
{target_title}

Paper abstract:
{paper.abstract}

Source excerpt:
{excerpt}

Write in Chinese markdown with these headings:
1. 本部分要解决的问题
2. 核心思路
3. 关键技术细节
4. 公式或变量理解
5. 与上下文的关系
6. 我的重述
7. 易忽略的点

If formulas are not visible, explicitly say the current extraction is text-based.
""".strip()
        return self._complete(prompt) if self.client else ""

    def figure_note(self, paper: Paper, figure: Figure) -> str:
        prompt = f"""
You are explaining one figure in a research paper.

Paper title:
{paper.title}

Figure number:
Figure {figure.number}

Caption:
{figure.caption}

Write a Chinese markdown note with:
1. 这张图画了什么
2. 应该怎么读
3. 这张图支撑了论文哪部分观点
4. 读图时要注意什么
""".strip()
        return self._complete(prompt) if self.client else ""

    def _complete(self, prompt: str) -> str:
        if not self.client:
            return ""
        response = self.client.responses.create(
            model=self.config.model,
            input=prompt,
        )
        return response.output_text.strip()
