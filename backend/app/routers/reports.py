from fastapi import APIRouter
from fastapi.responses import FileResponse, PlainTextResponse
from app.config import get_settings
from app.services.result_store import ResultStore

router = APIRouter(prefix="/reports", tags=["reports"])


def store() -> ResultStore:
    settings = get_settings()
    return ResultStore(settings.results_dir, settings.reports_dir)


@router.get("")
def list_reports() -> list[str]:
    return store().list_reports()


@router.get("/{run_id}")
def report(run_id: str) -> dict:
    return {"run_id": run_id, "markdown": store().report_path(run_id).read_text(encoding="utf-8")}


@router.get("/{run_id}/markdown", response_class=PlainTextResponse)
def report_markdown(run_id: str) -> str:
    return store().report_path(run_id).read_text(encoding="utf-8")


@router.get("/{run_id}/json")
def report_json(run_id: str) -> dict:
    return store().load_run(run_id)


@router.get("/{run_id}/download_markdown")
def download_markdown(run_id: str) -> FileResponse:
    return FileResponse(store().report_path(run_id), filename=f"{run_id}.md")
