import os
import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen3-8B-Instruct")
ALLOW_MODEL_DOWNLOAD = os.getenv("ALLOW_MODEL_DOWNLOAD", "false").lower() == "true"

app = FastAPI(title="Transformers OpenAI-Compatible Baseline")
tokenizer = None
model = None


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str = MODEL_NAME
    messages: list[Message]
    max_tokens: int = 128
    temperature: float = 0.1
    stream: bool = False


def load_model():
    global tokenizer, model
    if tokenizer is not None and model is not None:
        return tokenizer, model
    if not ALLOW_MODEL_DOWNLOAD:
        raise HTTPException(
            status_code=503,
            detail="Real Transformers model loading is disabled. Set ALLOW_MODEL_DOWNLOAD=true only on the cloud GPU server.",
        )
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
        device_map="auto",
        trust_remote_code=True,
    )
    return tokenizer, model


@app.get("/health")
def health() -> dict[str, object]:
    return {
        "status": "ok",
        "backend": "transformers",
        "model": MODEL_NAME,
        "allow_model_download": ALLOW_MODEL_DOWNLOAD,
    }


@app.post("/v1/chat/completions")
def chat(req: ChatRequest) -> dict:
    tok, mdl = load_model()
    prompt = tok.apply_chat_template([m.model_dump() for m in req.messages], tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt").to(mdl.device)
    output = mdl.generate(**inputs, max_new_tokens=req.max_tokens, do_sample=req.temperature > 0, temperature=req.temperature)
    text = tok.decode(output[0][inputs["input_ids"].shape[-1]:], skip_special_tokens=True)
    return {
        "id": f"chatcmpl-transformers-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": req.model,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
        "usage": {
            "prompt_tokens": int(inputs["input_ids"].numel()),
            "completion_tokens": max(1, len(text.split()) * 4 // 3),
            "total_tokens": int(inputs["input_ids"].numel()) + max(1, len(text.split()) * 4 // 3),
        },
    }
