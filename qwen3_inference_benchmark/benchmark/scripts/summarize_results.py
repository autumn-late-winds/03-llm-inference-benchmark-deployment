import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for path in sorted((ROOT / "results").glob("*.json")):
    data = json.loads(path.read_text(encoding="utf-8"))["summary"]
    print(
        data["run_id"],
        data["backend_type"],
        f"p95={data.get('p95_latency_ms')}",
        f"tps={data.get('output_tokens_per_second')}",
        f"cost=${data.get('estimated_run_cost_usd')}",
    )
