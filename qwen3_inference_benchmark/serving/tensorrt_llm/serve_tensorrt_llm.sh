#!/usr/bin/env bash
set -euo pipefail

ENGINE_DIR="${ENGINE_DIR:-/data/tensorrt_llm/qwen3_engine}"
PORT="${PORT:-8001}"

if [[ ! -d "${ENGINE_DIR}" ]]; then
  echo "Engine directory not found: ${ENGINE_DIR}"
  exit 2
fi

echo "Start your TensorRT LLM OpenAI-compatible server on port ${PORT}."
echo "This placeholder intentionally does not hide compatibility issues."
