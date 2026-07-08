import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from app.config import get_settings
from app.schemas.models import Deployment, DeploymentCreate
from app.services.openai_client import OpenAICompatibleClient

router = APIRouter(prefix="/deployments", tags=["deployments"])
DEPLOYMENTS: dict[str, Deployment] = {}


def seed_default() -> None:
    if DEPLOYMENTS:
        return
    settings = get_settings()
    deployment = Deployment(
        deployment_id="local-mock",
        name="Local mock OpenAI endpoint",
        backend_type="mock",
        model_name=settings.default_model,
        base_url=settings.openai_compatible_base_url,
        api_key=settings.openai_compatible_api_key,
        precision="bf16",
        quantization="none",
        run_location="local_mock_endpoint",
        created_at=datetime.now(timezone.utc),
        healthy=None,
        health_message="default local smoke-test endpoint",
    )
    DEPLOYMENTS[deployment.deployment_id] = deployment


@router.get("")
def list_deployments() -> list[Deployment]:
    seed_default()
    return list(DEPLOYMENTS.values())


@router.post("/register")
async def register_deployment(payload: DeploymentCreate) -> Deployment:
    seed_default()
    deployment = Deployment(
        **payload.model_dump(),
        deployment_id=f"dep_{uuid.uuid4().hex[:10]}",
        created_at=datetime.now(timezone.utc),
    )
    DEPLOYMENTS[deployment.deployment_id] = deployment
    return deployment


@router.get("/{deployment_id}")
def get_deployment(deployment_id: str) -> Deployment:
    seed_default()
    if deployment_id not in DEPLOYMENTS:
        raise HTTPException(status_code=404, detail="deployment not found")
    return DEPLOYMENTS[deployment_id]


@router.post("/{deployment_id}/test")
async def test_deployment(deployment_id: str) -> Deployment:
    deployment = get_deployment(deployment_id)
    client = OpenAICompatibleClient(str(deployment.base_url), deployment.api_key, timeout_seconds=10)
    try:
        await client.chat_completion(deployment.model_name, "Return the word ok.", 4, False)
        deployment.healthy = True
        deployment.health_message = "chat completion succeeded"
    except Exception as exc:
        deployment.healthy = False
        deployment.health_message = str(exc)
    DEPLOYMENTS[deployment_id] = deployment
    return deployment
