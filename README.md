# Qwen3 LLM Inference Benchmark and Deployment Dashboard

Practical MVP for benchmarking Qwen3 serving backends without downloading Qwen3 weights to a local laptop.

Default model: `Qwen/Qwen3-8B-Instruct`. Optional model: `Qwen/Qwen3-14B-Instruct`.

## Web Preview

![Qwen3 inference benchmark dashboard](docs/images/dashboard.png)

## Visual Demo Flow

![Register an endpoint, run a workload matrix, and compare results](docs/images/workflow.svg)

## What Is Included

- Local dashboard mode: frontend + backend + mock OpenAI-compatible server.
- Cloud GPU serving mode: vLLM and Transformers baseline scripts.
- Cloud benchmark mode: backend can run on the cloud server to avoid client network noise.
- Benchmark dimensions: concurrency, batch size label, context length, output length, warmup, measured requests, precision labels, quantization labels.
- Metrics: TTFT, TPOT, p50/p90/p95/p99 latency, RPS, tokens/s, GPU metric placeholders, and estimated cost.
- Exports: JSON, CSV, Markdown report.

Local mode does not call `from_pretrained` and does not download Qwen3 model weights. The only local model endpoint is `serving/mock_openai`.

## Architecture

```text
Local laptop
  frontend dashboard :3000
  backend control API :8000
  mock OpenAI endpoint :8001
       |
       | optional SSH tunnel / private network
       v
Cloud GPU server
  vLLM or Transformers OpenAI-compatible endpoint :8001
  optional backend benchmark runner :8000
  model weights cached under /data/huggingface
```

## Run Locally Without Downloading Qwen3

```bash
cd qwen3_inference_benchmark
cp .env.example .env
docker compose -f docker-compose.local.yml up --build
```

Open:

- Dashboard: http://localhost:3000
- Backend API docs: http://localhost:8000/docs
- Mock endpoint health: http://localhost:8001/health

The dashboard starts with `local-mock`, so pressing **Start benchmark** runs against the mock server.

## Run Backend CLI Benchmark Locally

Start the mock server first, then:

```bash
cd qwen3_inference_benchmark
python benchmark/scripts/run_benchmark.py --config benchmark/configs/benchmark_small.yaml
python benchmark/scripts/run_benchmark_matrix.py --config benchmark/configs/benchmark_concurrency.yaml
python benchmark/scripts/summarize_results.py
```

Results are saved to `results/`; reports are saved to `reports/`.

## Deploy Qwen3 With vLLM On Cloud GPU

On the cloud GPU server:

```bash
cd qwen3_inference_benchmark
bash cloud/check_gpu_env.sh
bash cloud/setup_cloud_gpu_server.sh
bash cloud/install_nvidia_docker.sh
MODEL_NAME=Qwen/Qwen3-8B-Instruct DTYPE=bfloat16 bash cloud/deploy_vllm_qwen3.sh
```

This is the intended place where model weights download. The cache is `HF_HOME=/data/huggingface`.

Useful vLLM knobs:

```bash
MODEL_NAME=Qwen/Qwen3-14B-Instruct \
TENSOR_PARALLEL_SIZE=2 \
MAX_MODEL_LEN=32768 \
GPU_MEMORY_UTILIZATION=0.90 \
DTYPE=float16 \
bash cloud/deploy_vllm_qwen3.sh
```

Quantized serving depends on vLLM and model artifact support:

```bash
QUANTIZATION=awq bash cloud/deploy_vllm_qwen3.sh
```

Unsupported quantization should be recorded as unsupported, not silently treated as BF16/FP16.

## Deploy Transformers Baseline On Cloud GPU

```bash
cd qwen3_inference_benchmark
HF_HOME=/data/huggingface MODEL_NAME=Qwen/Qwen3-8B-Instruct bash cloud/deploy_transformers_qwen3.sh
```

The baseline server has an explicit guard: `ALLOW_MODEL_DOWNLOAD=true` is set only in the cloud deployment script.

## TensorRT LLM Optional Path

See `serving/tensorrt_llm/README.md`.

TensorRT LLM support depends on hardware, CUDA, TensorRT LLM version, converter support, and Qwen3 compatibility. The included scripts fail clearly if the runtime is unavailable.

## Connect Local Dashboard To Cloud Endpoint

Recommended secure path:

```bash
ssh -L 8001:localhost:8001 user@cloud-server
```

Then register this endpoint in the dashboard:

```text
Base URL: http://localhost:8001/v1
API key: your key, or EMPTY for a private tunnel
Backend type: vllm
Run location: remote_cloud_endpoint
```

Do not expose unauthenticated model endpoints publicly. Use firewall rules, SSH tunnels, private networking, or reverse proxy authentication.

## Metrics Guide

- TTFT: time to first streamed token; important for interactive chat responsiveness.
- TPOT: time per output token after first token; reflects decode speed.
- p50/p95/p99 latency: median/tail request time.
- Throughput: requests per second and output tokens per second.
- GPU memory/utilization: available only when benchmark backend runs with GPU monitoring access.
- Cost per 1M tokens: estimate from elapsed benchmark time and GPU hourly price.

## Phase Status

- Phase 1: project skeleton, backend API, frontend dashboard, mock endpoint, local Docker Compose, README.
- Phase 2: benchmark runner, workload generation, metric calculation, result storage, report generation.
- Phase 3: vLLM cloud deployment scripts for Qwen3-8B-Instruct.
- Phase 4: Transformers baseline server and cloud deployment script.
- Phase 5: TensorRT LLM documentation and compatibility-check placeholder scripts.
- Phase 6: benchmark matrix configs and CLI.
- Phase 7: dashboard visualization and report export.
- Phase 8: backend tests and documentation polish.

## Current TODOs

- Add persistent deployment storage instead of in-memory registration.
- Add authenticated dashboard/backend API for shared cloud use.
- Add remote GPU monitor endpoint with API-key protection.
- Add production traffic replay workloads.
- Add Kubernetes, Prometheus, Grafana, and autoscaling examples.
- Add VLM benchmark extension.
