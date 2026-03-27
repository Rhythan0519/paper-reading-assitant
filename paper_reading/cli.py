from __future__ import annotations

import argparse
from pathlib import Path

from paper_reading.config import PipelineConfig
from paper_reading.pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a structured reading workspace from a PDF paper.")
    parser.add_argument("pdf", type=Path, help="Path to the source PDF paper")
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("output"),
        help="Root directory for generated reading notes",
    )
    parser.add_argument(
        "--llm",
        action="store_true",
        help="Enable LLM-backed deep-reading output",
    )
    parser.add_argument(
        "--provider",
        choices=["openai", "openai-compatible", "local"],
        default="openai",
        help="LLM provider mode",
    )
    parser.add_argument(
        "--model",
        default="gpt-4.1-mini",
        help="Model name used when --llm is enabled",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="Custom API base URL for openai-compatible or local providers",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Optional API key override",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    config = PipelineConfig(
        pdf_path=args.pdf,
        output_root=args.output_root,
        use_llm=args.llm,
        model=args.model,
        provider=args.provider,
        base_url=args.base_url,
        api_key_override=args.api_key,
    )
    output_dir = run_pipeline(config)
    print(output_dir)
    return 0
