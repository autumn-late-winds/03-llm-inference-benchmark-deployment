from fastapi import APIRouter
from app.config import get_settings

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def health() -> dict[str, object]:
    settings = get_settings()
    return {
        "status": "ok",
        "local_dashboard_mode": settings.local_dashboard_mode,
        "default_model": settings.default_model,
        "model_download_allowed_here": False,
    }
