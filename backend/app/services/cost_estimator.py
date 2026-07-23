def estimate_costs(
    elapsed_seconds: float,
    hourly_cost_usd: float,
    input_tokens: int,
    output_tokens: int,
    requests: int,
) -> dict[str, float]:
    run_cost = elapsed_seconds / 3600 * hourly_cost_usd
    return {
        "estimated_run_cost_usd": run_cost,
        "estimated_cost_per_1m_input_tokens": run_cost / max(input_tokens, 1) * 1_000_000,
        "estimated_cost_per_1m_output_tokens": run_cost / max(output_tokens, 1) * 1_000_000,
        "estimated_cost_per_1000_requests": run_cost / max(requests, 1) * 1000,
    }
