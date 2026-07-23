#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../serving/vllm"
export HF_HOME="${HF_HOME:-/data/huggingface}"
export MODEL_NAME="${MODEL_NAME:-Qwen/Qwen3-8B-Instruct}"
export PORT="${PORT:-8001}"
docker compose -f docker-compose.vllm.yml up -d
echo "vLLM Qwen3 server starting on port ${PORT}. Weights download/cache only on this cloud server: ${HF_HOME}"
