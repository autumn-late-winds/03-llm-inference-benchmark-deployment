import json
import time
from dataclasses import dataclass
import httpx


@dataclass
class CompletionResult:
    text: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    ttft_ms: float | None


class OpenAICompatibleClient:
    def __init__(self, base_url: str, api_key: str, timeout_seconds: int = 60):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout_seconds

    async def chat_completion(self, model: str, prompt: str, max_tokens: int, stream: bool) -> CompletionResult:
        url = f"{self.base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.1,
            "stream": stream,
        }
        start = time.perf_counter()
        ttft_ms = None
        chunks: list[str] = []
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            if stream:
                async with client.stream("POST", url, headers=headers, json=payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        data = line.removeprefix("data: ").strip()
                        if data == "[DONE]":
                            break
                        if ttft_ms is None:
                            ttft_ms = (time.perf_counter() - start) * 1000
                        delta = json.loads(data)["choices"][0].get("delta", {})
                        chunks.append(delta.get("content", ""))
            else:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                chunks.append(data["choices"][0]["message"]["content"])
        latency_ms = (time.perf_counter() - start) * 1000
        text = "".join(chunks)
        return CompletionResult(
            text=text,
            input_tokens=max(1, len(prompt.split()) * 4 // 3),
            output_tokens=max(1, len(text.split()) * 4 // 3),
            latency_ms=latency_ms,
            ttft_ms=ttft_ms,
        )
