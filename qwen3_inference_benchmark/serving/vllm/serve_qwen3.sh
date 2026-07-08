#!/usr/bin/env bash
set -euo pipefail

MODEL_NAME="${MODEL_NAME:-Qwen/Qwen3-8B-Instruct}"
SERVED_MODEL_NAME="${SERVED_MODEL_NAME:-qwen3}"
PORT="${PORT:-8001}"
DTYPE="${DTYPE:-bfloat16}"
TENSOR_PARALLEL_SIZE="${TENSOR_PARALLEL_SIZE:-1}"
MAX_MODEL_LEN="${MAX_MODEL_LEN:-32768}"
GPU_MEMORY_UTILIZATION="${GPU_MEMORY_UTILIZATION:-0.90}"
QUANTIZATION="${QUANTIZATION:-}"
HF_HOME="${HF_HOME:-/data/huggingface}"

mkdir -p "${HF_HOME}"

args=(
  --host 0.0.0.0
  --port "${PORT}"
  --model "${MODEL_NAME}"
  --served-model-name "${SERVED_MODEL_NAME}"
  --dtype "${DTYPE}"
  --tensor-parallel-size "${TENSOR_PARALLEL_SIZE}"
  --max-model-len "${MAX_MODEL_LEN}"
  --gpu-memory-utilization "${GPU_MEMORY_UTILIZATION}"
)

if [[ -n "${QUANTIZATION}" && "${QUANTIZATION}" != "none" ]]; then
  args+=(--quantization "${QUANTIZATION}")
fi

echo "Starting vLLM on cloud GPU. Model weights/cache path: ${HF_HOME}"
python -m vllm.entrypoints.openai.api_server "${args[@]}"
