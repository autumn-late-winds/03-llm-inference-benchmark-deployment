#!/usr/bin/env bash
set -euo pipefail

MODEL_NAME="${MODEL_NAME:-Qwen/Qwen3-8B-Instruct}"
ENGINE_DIR="${ENGINE_DIR:-/data/tensorrt_llm/qwen3_engine}"

if ! command -v trtllm-build >/dev/null 2>&1; then
  echo "TensorRT LLM CLI not found. Install a compatible TensorRT LLM release on the cloud GPU server."
  exit 2
fi

echo "Compatibility check passed for CLI. Qwen3 converter support still depends on your TensorRT LLM version."
echo "Model: ${MODEL_NAME}"
echo "Engine dir: ${ENGINE_DIR}"
echo "TODO: adapt conversion command to the exact TensorRT LLM version and Qwen3 support matrix."
