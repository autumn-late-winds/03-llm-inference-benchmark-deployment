from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.config import get_settings
from app.routers.deployments import DEPLOYMENTS, seed_default
from app.schemas.models import BenchmarkMatrixRequest, BenchmarkRequest
from app.services.benchmark_runner import BenchmarkRunner
from app.services.result_store import ResultStore

router = APIRouter(prefix="/benchmark", tags=["benchmark"])


def store() -> ResultStore:
    settings = get_settings()
    return ResultStore(settings.results_dir, settings.reports_dir)


@router.post("/run")
async def run_benchmark(payload: BenchmarkRequest) -> dict:
    seed_default()
    if payload.deployment_id:
        deployment = DEPLOYMENTS.get(payload.deployment_id)
        if not deployment:
            raise HTTPException(status_code=404, detail="deployment not found")
        payload.backend_type = deployment.backend_type
        payload.model_name = deployment.model_name
        payload.base_url = str(deployment.base_url)
        payload.api_key = deployment.api_key
        payload.precision = deployment.precision
        payload.quantization = deployment.quantization
        payload.run_location = deployment.run_location
    try:
        run = await BenchmarkRunner(get_settings()).run(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    store().save_run(run)
    return run["summary"]


@router.post("/run_matrix")
async def run_matrix(payload: BenchmarkMatrixRequest) -> list[dict]:
    summaries = []
    for concurrency in payload.max_concurrency_list:
        for batch_size in payload.batch_size_list:
            for context_length in payload.context_length_list:
                for output_tokens in payload.max_output_tokens_list:
                    for precision in payload.precision_list:
                        for quantization in payload.quantization_list:
                            req = payload.base.model_copy(deep=True)
                            req.run_name = f"{payload.base.run_name}_c{concurrency}_ctx{context_length}_out{output_tokens}_{precision}_{quantization}"
                            req.concurrency = concurrency
                            req.batch_size = batch_size
                            req.context_length = context_length
                            req.max_output_tokens = output_tokens
                            req.precision = precision
                            req.quantization = quantization
                            summary = await run_benchmark(req)
                            summaries.append(summary)
    return summaries


@router.get("/runs")
def list_runs() -> list[dict]:
    return store().list_runs()


@router.get("/runs/{run_id}")
def get_run(run_id: str) -> dict:
    return store().load_run(run_id)["summary"]


@router.get("/runs/{run_id}/results")
def get_results(run_id: str) -> dict:
    return store().load_run(run_id)


@router.get("/runs/{run_id}/download_csv")
def download_csv(run_id: str) -> FileResponse:
    return FileResponse(store().run_csv_path(run_id), filename=f"{run_id}.csv")


@router.get("/runs/{run_id}/download_json")
def download_json(run_id: str) -> FileResponse:
    return FileResponse(store().run_json_path(run_id), filename=f"{run_id}.json")
