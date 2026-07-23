import argparse
import asyncio
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

from app.config import get_settings
from app.schemas.models import BenchmarkRequest
from app.services.benchmark_runner import BenchmarkRunner
from app.services.result_store import ResultStore


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="benchmark/configs/benchmark_small.yaml")
    args = parser.parse_args()
    config = yaml.safe_load((PROJECT_ROOT / args.config).read_text(encoding="utf-8"))
    request = BenchmarkRequest(
        run_name=config["run_name"],
        backend_type=config.get("backend_type", "mock"),
        model_name=config.get("model_name", "Qwen/Qwen3-8B-Instruct"),
        base_url=config.get("base_url"),
        api_key=config.get("api_key", "EMPTY"),
        precision=config.get("precision", "bf16"),
        quantization=config.get("quantization", "none"),
        prompt_file=str(PROJECT_ROOT / config["prompt_file"]) if config.get("prompt_file") else None,
        concurrency=config.get("max_concurrency_list", [1])[0],
        batch_size=config.get("batch_size_list", [1])[0],
        context_length=config.get("context_length_list", [512])[0],
        max_output_tokens=config.get("max_output_tokens_list", [64])[0],
        num_warmup_requests=config.get("num_warmup_requests", 2),
        num_measured_requests=config.get("num_measured_requests", 8),
        stream=config.get("stream", True),
        timeout_seconds=config.get("timeout_seconds", 60),
        save_responses=config.get("save_responses", False),
        cost_per_gpu_hour_usd=config.get("cost_per_gpu_hour_usd", 1.5),
    )
    run = await BenchmarkRunner(get_settings()).run(request)
    ResultStore(get_settings().results_dir, get_settings().reports_dir).save_run(run)
    print(run["summary"]["run_id"])


if __name__ == "__main__":
    asyncio.run(main())
