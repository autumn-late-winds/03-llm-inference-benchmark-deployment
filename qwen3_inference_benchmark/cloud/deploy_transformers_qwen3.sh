#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../serving/transformers_server"
docker build -t qwen3-transformers-baseline .
docker run --gpus all --rm -p 8001:8001 \
  -e ALLOW_MODEL_DOWNLOAD=true \
  -e MODEL_NAME="${MODEL_NAME:-Qwen/Qwen3-8B-Instruct}" \
  -e HF_HOME="${HF_HOME:-/data/huggingface}" \
  -v "${HF_HOME:-/data/huggingface}:${HF_HOME:-/data/huggingface}" \
  qwen3-transformers-baseline
