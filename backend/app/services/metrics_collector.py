import statistics
from typing import Any


def percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((pct / 100) * (len(ordered) - 1))))
    return ordered[index]


def summarize_metrics(metrics: list[dict[str, Any]], elapsed_seconds: float) -> dict[str, Any]:
    successes = [m for m in metrics if m["success"]]
    latencies = [m["end_to_end_latency_ms"] for m in successes]
    ttfts = [m["time_to_first_token_ms"] for m in successes if m["time_to_first_token_ms"] is not None]
    tpots = [m["time_per_output_token_ms"] for m in successes if m["time_per_output_token_ms"] is not None]
    input_tokens = sum(m["input_tokens"] for m in successes)
    output_tokens = sum(m["output_tokens"] for m in successes)
    total_tokens = input_tokens + output_tokens
    return {
        "total_requests": len(metrics),
        "successful_requests": len(successes),
        "failed_requests": len(metrics) - len(successes),
        "mean_latency_ms": statistics.mean(latencies) if latencies else None,
        "median_latency_ms": statistics.median(latencies) if latencies else None,
        "p50_latency_ms": percentile(latencies, 50),
        "p90_latency_ms": percentile(latencies, 90),
        "p95_latency_ms": percentile(latencies, 95),
        "p99_latency_ms": percentile(latencies, 99),
        "mean_ttft_ms": statistics.mean(ttfts) if ttfts else None,
        "mean_tpot_ms": statistics.mean(tpots) if tpots else None,
        "total_input_tokens": input_tokens,
        "total_output_tokens": output_tokens,
        "total_tokens_per_second": total_tokens / max(elapsed_seconds, 0.001),
        "output_tokens_per_second": output_tokens / max(elapsed_seconds, 0.001),
        "requests_per_second": len(successes) / max(elapsed_seconds, 0.001),
    }
