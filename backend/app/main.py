import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import benchmark, deployments, health, reports

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

app = FastAPI(
    title="Qwen3 LLM Inference Benchmark and Deployment Dashboard",
    description="Control-plane API for local dashboards and cloud benchmark execution. Local mode never downloads model weights.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(deployments.router)
app.include_router(benchmark.router)
app.include_router(reports.router)
