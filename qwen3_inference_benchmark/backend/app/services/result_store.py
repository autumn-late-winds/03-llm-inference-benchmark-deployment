import csv
import json
from pathlib import Path
from typing import Any


class ResultStore:
    def __init__(self, results_dir: Path, reports_dir: Path):
        self.results_dir = results_dir
        self.reports_dir = reports_dir
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def run_json_path(self, run_id: str) -> Path:
        return self.results_dir / f"{run_id}.json"

    def run_csv_path(self, run_id: str) -> Path:
        return self.results_dir / f"{run_id}.csv"

    def report_path(self, run_id: str) -> Path:
        return self.reports_dir / f"{run_id}.md"

    def save_run(self, run: dict[str, Any]) -> None:
        run_id = run["summary"]["run_id"]
        self.run_json_path(run_id).write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
        self.report_path(run_id).write_text(run.get("report_markdown", ""), encoding="utf-8")
        metrics = run.get("metrics", [])
        if metrics:
            with self.run_csv_path(run_id).open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(metrics[0].keys()))
                writer.writeheader()
                writer.writerows(metrics)

    def list_runs(self) -> list[dict[str, Any]]:
        runs: list[dict[str, Any]] = []
        for path in sorted(self.results_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            data = json.loads(path.read_text(encoding="utf-8"))
            runs.append(data["summary"])
        return runs

    def load_run(self, run_id: str) -> dict[str, Any]:
        return json.loads(self.run_json_path(run_id).read_text(encoding="utf-8"))

    def list_reports(self) -> list[str]:
        return [p.stem for p in sorted(self.reports_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)]
