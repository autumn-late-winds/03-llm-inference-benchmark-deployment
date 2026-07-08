import subprocess


def collect_gpu_metrics(enabled: bool) -> dict[str, object]:
    if not enabled:
        return {"gpu_metrics_source": "unavailable"}
    try:
        output = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,memory.used,utilization.gpu,power.draw",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=3,
        ).strip()
        if not output:
            return {"gpu_metrics_source": "unavailable"}
        rows = []
        for line in output.splitlines():
            name, total, used, util, power = [part.strip() for part in line.split(",")]
            rows.append(
                {
                    "gpu_name": name,
                    "total_memory_mb": float(total),
                    "used_memory_mb": float(used),
                    "utilization_percent": float(util),
                    "power_draw_w": float(power) if power else None,
                }
            )
        return {
            "gpu_metrics_source": "local",
            "peak_gpu_memory_mb": max(r["used_memory_mb"] for r in rows),
            "average_gpu_utilization": sum(r["utilization_percent"] for r in rows) / len(rows),
            "gpus": rows,
        }
    except Exception:
        return {"gpu_metrics_source": "unavailable"}
