# Paper Reading Pipeline

This project builds a structured reading workspace from a paper PDF.

## What it does

- Extracts text and basic metadata from a PDF paper
- Splits the paper into sections and subsection parts
- Builds a reading folder tree for:
  - overall index
  - section or part deep-reading notes
  - figure explanations
- Optionally uses an LLM API for richer deep-reading output

## Quick start

1. Create or reuse the local virtual environment:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

2. Run the pipeline on a PDF:

```bash
.venv/bin/python main.py "paper/your-paper.pdf"
```

3. Optional: enable LLM-enhanced notes with OpenAI:

```bash
export OPENAI_API_KEY=your_key
.venv/bin/python main.py "paper/your-paper.pdf" --llm
```

4. Use an OpenAI-compatible endpoint:

```bash
export LLM_BASE_URL=https://your-endpoint.example/v1
export LLM_API_KEY=your_key
.venv/bin/python main.py "paper/your-paper.pdf" --llm --provider openai-compatible --model your-model
```

5. Use a local server such as Ollama or vLLM:

```bash
export LOCAL_LLM_BASE_URL=http://localhost:11434/v1
.venv/bin/python main.py "paper/your-paper.pdf" --llm --provider local --model qwen2.5:14b
```

## Output layout

```text
Paper Title/
  Index/
    Paper Title.md
  section 1/
    part a.md
    part b.md
  section 2/
    section 2.md
  figs/
    fig1.md
    fig2.md
```

## Notes

- The first version uses text extraction heuristics from `pypdf`.
- Figure explanations currently rely on captions and nearby text.
- If no usable LLM configuration is found, the program still generates extractive notes.
- `openai-compatible` and `local` both use the OpenAI Python SDK with a custom `base_url`.
