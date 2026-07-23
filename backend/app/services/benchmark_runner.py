import asyncio
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from app.config import Settings
from app.schemas.models import BenchmarkRequest
from app.services.cost_estimator import estimate_costs
from app.services.gpu_monitor import collect_gpu_metrics
from app.services.metrics_collector import summarize_metrics
from app.services.openai_client import OpenAICompatibleClient
from app.services.report_service import build_report
from app.services.workload_generator import context_bucket, estimate_tokens, load_prompt_file


UNSUPPORTED_QUANTIZATION = {
    "transformers": {"int4", "int8"},
    "mock": set(),
    "external_openai_compatible": set(),
    "vllm": set(),
    "tensorrt_llm": set(),
}


class BenchmarkRunner:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def run(self, request: BenchmarkRequest) -> dict[str, Any]:
        unsupported = UNSUPPORTED_QUANTIZATION.get(request.backend_type, set())
        if request.quantization in unsupported:
            raise ValueError(f"{request.backend_type} does not support quantization={request.quantization} in this MVP.")

        run_id = f"run_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        base_url = request.base_url or self.settings.openai_compatible_base_url
        api_key = request.api_key or self.settings.openai_compatible_api_key
        client = OpenAICompatibleClient(base_url=base_url, api_key=api_key, timeout_seconds=request.timeout_seconds)
        prompts = load_prompt_file(
            request.prompt_file,
            request.workload,
            request.context_length,
            request.num_warmup_requests + request.num_measured_requests,
        )
        for prompt in prompts[: request.num_warmup_requests]:
            try:
                await client.chat_completion(request.model_name, prompt, request.max_output_tokens, request.stream)
            except Exception:
                pass

        semaphore = asyncio.Semaphore(request.concurrency)
        measured_prompts = prompts[request.num_warmup_requests :]
        started_at = datetime.now(timezone.utc)
        wall_start = time.perf_counter()

        async def one(index: int, prompt: str) -> dict[str, Any]:
            async with semaphore:
                request_start = datetime.now(timezone.utc)
                try:
                    result = await client.chat_completion(request.model_name, prompt, request.max_output_tokens, request.stream)
                    output_tps = result.output_tokens / max(result.latency_ms / 1000, 0.001)
                    tpot = (result.latency_ms - (result.ttft_ms or 0)) / max(result.output_tokens, 1)
                    return {
                        "request_id": f"{run_id}_{index}",
                        "backend_type": request.backend_type,
                        "model_name": request.model_name,
                        "precision": request.precision,
                        "quantization": request.quantization,
                        "input_tokens": result.input_tokens,
                        "output_tokens": result.output_tokens,
                        "context_length_bucket": context_bucket(estimate_tokens(prompt)),
                        "concurrency": request.concurrency,
                        "batch_size": request.batch_size,
                        "start_time": request_start.isoformat(),
                        "end_time": datetime.now(timezone.utc).isoformat(),
                        "end_to_end_latency_ms": result.latency_ms,
                        "time_to_first_token_ms": result.ttft_ms,
                        "time_per_output_token_ms": tpot,
                        "output_tokens_per_second": output_tps,
                        "success": True,
                        "error_message": None,
                        "response_preview": result.text[:300] if request.save_responses else None,
                    }
                except Exception as exc:
                    return {
                        "request_id": f"{run_id}_{index}",
                        "backend_type": request.backend_type,
                        "model_name": request.model_name,
                        "precision": request.precision,
                        "quantization": request.quantization,
                        "input_tokens": estimate_tokens(prompt),
                        "output_tokens": 0,
                        "context_length_bucket": context_bucket(estimate_tokens(prompt)),
                        "concurrency": request.concurrency,
                        "batch_size": request.batch_size,
                        "start_time": request_start.isoformat(),
                        "end_time": datetime.now(timezone.utc).isoformat(),
                        "end_to_end_latency_ms": 0,
                        "time_to_first_token_ms": None,
                        "time_per_output_token_ms": None,
                        "output_tokens_per_second": 0,
                        "success": False,
                        "error_message": str(exc),
                        "response_preview": None,
                    }

        metrics = await asyncio.gather(*(one(i, prompt) for i, prompt in enumerate(measured_prompts)))
        elapsed = time.perf_counter() - wall_start
        completed_at = datetime.now(timezone.utc)
        metrics_summary = summarize_metrics(metrics, elapsed)
        cost_summary = estimate_costs(
            elapsed,
            request.cost_per_gpu_hour_usd,
            metrics_summary["total_input_tokens"],
            metrics_summary["total_output_tokens"],
            metrics_summary["total_requests"],
        )
        gpu_summary = collect_gpu_metrics(self.settings.enable_gpu_monitor)
        summary = {
            "run_id": run_id,
            "run_name": request.run_name,
            "status": "completed",
            "started_at": started_at.isoformat(),
            "completed_at": completed_at.isoformat(),
            "backend_type": request.backend_type,
            "model_name": request.model_name,
            "precision": request.precision,
            "quantization": request.quantization,
            "run_location": request.run_location,
            "gpu_metrics_source": gpu_summary.get("gpu_metrics_source", "unavailable"),
            "peak_gpu_memory_mb": gpu_summary.get("peak_gpu_memory_mb"),
            "average_gpu_utilization": gpu_summary.get("average_gpu_utilization"),
            "config": request.model_dump(),
            **metrics_summary,
            **cost_summary,
        }
        report = build_report(summary)
        return {"summary": summary, "metrics": metrics, "report_markdown": report}
