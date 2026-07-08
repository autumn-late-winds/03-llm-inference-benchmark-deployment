#!/usr/bin/env bash
set -euo pipefail

echo "== NVIDIA GPU =="
nvidia-smi || true
echo "== CUDA compiler =="
nvcc --version || true
echo "== Docker =="
docker --version || true
echo "== NVIDIA Container Toolkit =="
docker info 2>/dev/null | grep -i nvidia || true
