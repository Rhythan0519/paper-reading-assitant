from __future__ import annotations

import re


def normalize_whitespace(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def slugify_title(title: str) -> str:
    title = re.sub(r"[\\/:*?\"<>|]", "", title)
    title = re.sub(r"\s+", " ", title).strip()
    return title or "paper"


def clean_heading_text(text: str) -> str:
    text = normalize_whitespace(text)
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl")
    text = re.sub(r"\s+", " ", text).strip()

    connectors = {"AND", "OR", "OF", "FOR", "IN", "ON", "TO", "WITH", "BASED", "UNDER"}
    raw_tokens = text.split()
    repaired_chunks: list[str] = []
    chunk: list[str] = []

    def flush_chunk() -> None:
        nonlocal chunk
        if not chunk:
            return

        if len(chunk) == 1:
            repaired_chunks.append(chunk[0])
            chunk = []
            return

        merged_words: list[str] = []
        index = 0
        while index < len(chunk):
            token = chunk[index]
            next_token = chunk[index + 1] if index + 1 < len(chunk) else None

            should_start_merge = (
                len(token) == 1
                or (next_token is not None and len(next_token) <= 2)
                or (len(token) <= 3 and next_token is not None and len(next_token) <= 4)
            )

            if should_start_merge:
                merged = token
                index += 1
                while index < len(chunk):
                    merged += chunk[index]
                    prev = chunk[index]
                    nxt = chunk[index + 1] if index + 1 < len(chunk) else None
                    index += 1
                    if not (nxt is not None and (len(prev) <= 3 or len(nxt) <= 2)):
                        break
                merged_words.append(merged)
            else:
                merged_words.append(token)
                index += 1

        repaired_chunks.append(" ".join(merged_words))
        chunk = []

    for token in raw_tokens:
        upper = token.upper()
        if upper in connectors:
            flush_chunk()
            repaired_chunks.append(token)
            continue
        chunk.append(token)
    flush_chunk()

    text = " ".join(repaired_chunks)
    text = re.sub(r"\bUA V\b", "UAV", text)
    text = re.sub(r"\bUAVs\b", "UAVs", text)
    text = re.sub(r"\bLLM S\b", "LLMs", text)
    text = re.sub(r"\bV2X Communicatio\b", "V2X Communications", text)

    if text.isupper():
        text = text.title()

    text = re.sub(r"(?<=[a-z])(?=[A-Z]{2,})", " ", text)
    text = re.sub(r"(?<=[a-z])(?=[A-Z][a-z])", " ", text)
    text = re.sub(r"\bLlms\b", "LLMs", text)
    text = re.sub(r"\bDdqn\b", "DDQN", text)
    text = re.sub(r"\bGnn\b", "GNN", text)
    text = re.sub(r"\bRelatedwork\b", "Related Work", text)
    text = re.sub(r"\bProblemFormulation\b", "Problem Formulation", text)
    text = re.sub(r"\bPaymentVerification\b", "Payment Verification", text)
    text = re.sub(r"\bOptimize Llm\b", "Optimize LLM", text)
    text = re.sub(r"\bLlm Inference\b", "LLM Inference", text)
    text = re.sub(r"\bLlminference\b", "LLM Inference", text)
    text = re.sub(r"\bGnn-Ddqnmodel\b", "GNN-DDQN Model", text)
    text = re.sub(r"\bDDQNmodel\b", "DDQN Model", text)
    text = re.sub(r"\bGNN-Ddqnmodel\b", "GNN-DDQN Model", text)
    text = re.sub(r"\bAnal Ysis\b", "Analysis", text)
    text = re.sub(r"\bMotiv Ations\b", "Motivations", text)
    text = re.sub(r"\bInferenceat Edge\b", "Inference at Edge", text)
    text = re.sub(r"\bUAVTrajectories\b", "UAV Trajectories", text)
    text = re.sub(r"\bFormula Tion\b", "Formulation", text)
    text = re.sub(r"\bLy Apunov\b", "Lyapunov", text)
    text = re.sub(r"\bOptimiza Tionframework\b", "Optimization Framework", text)
    text = re.sub(r"\bOptimiza Tionalgorithm\b", "Optimization Algorithm", text)
    text = re.sub(r"\bStra Tegy\b", "Strategy", text)
    text = re.sub(r"\bUAVDeployment\b", "UAV Deployment", text)
    text = re.sub(r"\bUAVs’Deployment\b", "UAVs’ Deployment", text)
    text = re.sub(r"\bUser-UAVAssociation\b", "User-UAV Association", text)
    text = re.sub(r"\bMobi Split\b", "MobiSplit", text)
    text = re.sub(r"\bEdge Shard\b", "EdgeShard", text)

    return text.strip()
