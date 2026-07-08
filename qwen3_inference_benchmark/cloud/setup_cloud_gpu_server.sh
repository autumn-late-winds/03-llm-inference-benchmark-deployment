#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
sudo apt-get install -y git curl python3 python3-venv python3-pip
sudo mkdir -p /data/huggingface /data/qwen3_benchmark/results /data/qwen3_benchmark/reports
sudo chown -R "$USER":"$USER" /data/huggingface /data/qwen3_benchmark
echo 'export HF_HOME=/data/huggingface' >> ~/.bashrc
echo "Cloud server base directories ready. Model weights will be cached under /data/huggingface."
