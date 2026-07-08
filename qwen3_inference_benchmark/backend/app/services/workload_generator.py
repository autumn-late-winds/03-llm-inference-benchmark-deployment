import json
from pathlib import Path


SHORT_PROMPTS = [
    "Explain TTFT and TPOT to a backend engineer in five concise bullet points.",
    "Write a short incident note for an LLM inference service with elevated p95 latency.",
    "Compare vLLM continuous batching with a naive Transformers generation loop.",
    "Draft a checklist for safely exposing an OpenAI-compatible endpoint.",
]

MEDIUM_CONTEXT = """You are reviewing an LLM serving system. The service exposes /v1/chat/completions,
supports streaming, records request latency, and stores benchmark results as JSON and CSV.
The team wants to compare BF16 vLLM, a Transformers baseline, and optional TensorRT LLM.
Summarize the operational risks and the metrics that should be monitored."""

LONG_CONTEXT_BLOCK = """Synthetic retrieved evidence block. In production LLM inference, throughput depends on
prefill cost, decode cost, KV cache pressure, batching strategy, GPU memory bandwidth, and scheduling policy.
Measurements should separate client network latency from server-side compute latency where possible."""


def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()) * 4 // 3)


def make_prompt(category: str, target_context_length: int, index: int) -> str:
    if category == "short_chat":
        return SHORT_PROMPTS[index % len(SHORT_PROMPTS)]
    if category == "medium_context":
        return MEDIUM_CONTEXT
    if category in {"long_context", "rag_style", "summarization"}:
        repeats = max(1, target_context_length // 90)
        body = "\n\n".join(f"[Block {i}] {LONG_CONTEXT_BLOCK}" for i in range(repeats))
        task = "Answer with a concise deployment recommendation and cite the most important bottlenecks."
        return f"{body}\n\nQuestion: {task}"
    if category == "coding_light":
        return "Write a minimal FastAPI health endpoint and explain why it is useful for deployment probes."
    return SHORT_PROMPTS[index % len(SHORT_PROMPTS)]


def load_prompt_file(path: str | None, category: str, target_context_length: int, count: int) -> list[str]:
    if path:
        prompt_path = Path(path)
        prompts = []
        for line in prompt_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            prompts.append(row.get("prompt") or row.get("messages", [{}])[-1].get("content", ""))
        if prompts:
            return [prompts[i % len(prompts)] for i in range(count)]
    return [make_prompt(category, target_context_length, i) for i in range(count)]


def context_bucket(tokens: int) -> str:
    if tokens < 1024:
        return "short_chat"
    if tokens < 4096:
        return "medium_context"
    if tokens < 8192:
        return "long_context"
    return "very_long_context"
