import asyncio
import json
import time
import uuid
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Local Mock OpenAI Compatible Server")


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str = "Qwen/Qwen3-8B-Instruct"
    messages: list[Message]
    max_tokens: int = 64
    temperature: float = 0.1
    stream: bool = True


def synthetic_answer(prompt: str, max_tokens: int) -> str:
    words = (
        "mock response for qwen3 benchmark dashboard latency throughput ttft tpot cost "
        "openai compatible endpoint no local model weights downloaded"
    ).split()
    count = max(4, min(max_tokens, 96))
    return " ".join(words[i % len(words)] for i in range(count))


@app.get("/health")
def health() -> dict[str, object]:
    return {"status": "ok", "server": "mock_openai", "downloads_model_weights": False}


@app.get("/v1/models")
def models() -> dict:
    return {"object": "list", "data": [{"id": "Qwen/Qwen3-8B-Instruct", "object": "model", "owned_by": "mock"}]}


@app.post("/v1/chat/completions")
async def chat(req: ChatRequest):
    prompt = req.messages[-1].content if req.messages else ""
    answer = synthetic_answer(prompt, req.max_tokens)
    completion_id = f"chatcmpl-mock-{uuid.uuid4().hex[:10]}"
    if not req.stream:
        return {
            "id": completion_id,
            "object": "chat.completion",
            "created": int(time.time()),
            "model": req.model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": answer}, "finish_reason": "stop"}],
            "usage": {
                "prompt_tokens": max(1, len(prompt.split()) * 4 // 3),
                "completion_tokens": max(1, len(answer.split()) * 4 // 3),
                "total_tokens": max(1, (len(prompt.split()) + len(answer.split())) * 4 // 3),
            },
        }

    async def stream():
        for word in answer.split():
            await asyncio.sleep(0.015)
            data = {
                "id": completion_id,
                "object": "chat.completion.chunk",
                "created": int(time.time()),
                "model": req.model,
                "choices": [{"index": 0, "delta": {"content": word + " "}, "finish_reason": None}],
            }
            yield f"data: {json.dumps(data)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")
