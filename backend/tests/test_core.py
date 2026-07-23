from app.services.cost_estimator import estimate_costs
from app.services.metrics_collector import summarize_metrics
from app.services.report_service import build_report
from app.services.result_store import ResultStore
from app.services.workload_generator import estimate_tokens, make_prompt


def test_workload_generation():
    prompt = make_prompt("rag_style", 2048, 0)
    assert "Question:" in prompt
    assert estimate_tokens(prompt) > 10


def test_metric_summary():
    metrics = [
        {
            "success": True,
            "end_to_end_latency_ms": 100,
            "time_to_first_token_ms": 20,
            "time_per_output_token_ms": 2,
            "input_tokens": 10,
            "output_tokens": 20,
        },
        {
            "success": False,
            "end_to_end_latency_ms": 0,
            "time_to_first_token_ms": None,
            "time_per_output_token_ms": None,
            "input_tokens": 10,
            "output_tokens": 0,
        },
    ]
    summary = summarize_metrics(metrics, elapsed_seconds=2)
    assert summary["successful_requests"] == 1
    assert summary["failed_requests"] == 1
    assert summary["output_tokens_per_second"] == 10


def test_cost_estimator():
    costs = estimate_costs(3600, 2.0, 1_000_000, 500_000, 1000)
    assert costs["estimated_run_cost_usd"] == 2.0
    assert costs["estimated_cost_per_1m_input_tokens"] == 2.0
    assert costs["estimated_cost_per_1000_requests"] == 2.0


def test_result_store(tmp_path):
    store = ResultStore(tmp_path / "results", tmp_path / "reports")
    run = {
        "summary": {"run_id": "run_test", "run_name": "x"},
        "metrics": [{"request_id": "r1", "success": True}],
        "report_markdown": "# Report",
    }
    store.save_run(run)
    assert store.load_run("run_test")["summary"]["run_id"] == "run_test"
    assert store.list_reports() == ["run_test"]


def test_report_generation():
    report = build_report(
        {
            "run_id": "run_test",
            "run_name": "smoke",
            "backend_type": "mock",
            "precision": "bf16",
            "quantization": "none",
            "model_name": "Qwen/Qwen3-8B-Instruct",
            "run_location": "local_mock_endpoint",
            "successful_requests": 1,
            "failed_requests": 0,
            "p95_latency_ms": 10.0,
            "output_tokens_per_second": 50.0,
            "config": {"concurrency": 1, "max_output_tokens": 32},
        }
    )
    assert "Benchmark Report" in report
