# TensorRT LLM Optional Path

TensorRT LLM support for Qwen3 depends on the installed TensorRT LLM version, CUDA version, GPU architecture, model converter support, and quantization format.

This project keeps TensorRT LLM optional:

1. Use vLLM first for a reliable OpenAI-compatible Qwen3 endpoint.
2. Try TensorRT LLM only on the cloud GPU server.
3. If the installed version does not support Qwen3 conversion, record the backend as unsupported instead of falling back silently.

Expected workflow:

```bash
cd serving/tensorrt_llm
bash build_engine_qwen3.sh
bash serve_tensorrt_llm.sh
```

Expose the final server as an OpenAI-compatible endpoint if your TensorRT LLM runtime provides one, or place a small adapter in front of it.
