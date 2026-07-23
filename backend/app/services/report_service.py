from typing import Any


def build_report(summary: dict[str, Any]) -> str:
    best_label = f"{summary['backend_type']} / {summary['precision']} / {summary['quantization']}"
    p95 = summary.get("p95_latency_ms")
    throughput = summary.get("output_tokens_per_second")
    return f"""# Benchmark Report: {summary['run_name']}

Run ID: `{summary['run_id']}`

## Summary

- Backend: `{best_label}`
- Model: `{summary['model_name']}`
- Run location: `{summary['run_location']}`
- Requests: {summary['successful_requests']} succeeded / {summary['failed_requests']} failed
- p95 latency: {p95:.2f} ms
- Output throughput: {throughput:.2f} tokens/s
- GPU metrics source: `{summary.get('gpu_metrics_source', 'unavailable')}`

## Highlights

- Fastest backend in this run: `{summary['backend_type']}`. Matrix reports compare multiple runs.
- Lowest latency configuration in this run: concurrency `{summary['config'].get('concurrency')}`, output tokens `{summary['config'].get('max_output_tokens')}`.
- Best throughput configuration in this run: measured output throughput `{throughput:.2f}` tokens/s.

## Cost Estimate

- Estimated run cost: ${summary.get('estimated_run_cost_usd', 0):.6f}
- Estimated cost per 1M input tokens: ${summary.get('estimated_cost_per_1m_input_tokens', 0):.4f}
- Estimated cost per 1M output tokens: ${summary.get('estimated_cost_per_1m_output_tokens', 0):.4f}
- Estimated cost per 1,000 requests: ${summary.get('estimated_cost_per_1000_requests', 0):.4f}

## Limitations

- Client-side timing includes network time unless the runner executes on the cloud server.
- Local GPU metrics do not describe the cloud GPU when benchmarking a remote endpoint.
- INT8/INT4 labels are recorded exactly; unsupported backends must return a clear error instead of silently falling back.
"""
