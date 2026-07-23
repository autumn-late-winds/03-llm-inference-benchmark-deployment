from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field, HttpUrl, field_validator

BackendType = Literal["transformers", "vllm", "tensorrt_llm", "external_openai_compatible", "mock"]
Precision = Literal["fp16", "bf16", "fp32", "int8", "int4", "label_only"]
Quantization = Literal["none", "int8", "int4", "gptq", "awq", "label_only"]
RunLocation = Literal["local_mock_endpoint", "remote_cloud_endpoint", "cloud_local_endpoint"]


class DeploymentCreate(BaseModel):
    name: str = Field(min_length=1)
    backend_type: BackendType = "external_openai_compatible"
    model_name: str = "Qwen/Qwen3-8B-Instruct"
    base_url: HttpUrl
    api_key: str = "EMPTY"
    precision: Precision = "bf16"
    quantization: Quantization = "none"
    run_location: RunLocation = "remote_cloud_endpoint"
    notes: str = ""


class Deployment(DeploymentCreate):
    deployment_id: str
    created_at: datetime
    healthy: bool | None = None
    health_message: str = "not tested"


class BenchmarkRequest(BaseModel):
    run_name: str = "quick_mock_smoke"
    deployment_id: str | None = None
    backend_type: BackendType = "mock"
    model_name: str = "Qwen/Qwen3-8B-Instruct"
    base_url: str | None = None
    api_key: str = "EMPTY"
    precision: Precision = "bf16"
    quantization: Quantization = "none"
    prompt_file: str | None = None
    workload: str = "short_chat"
    concurrency: int = Field(default=2, ge=1, le=256)
    batch_size: int = Field(default=1, ge=1, le=128)
    context_length: int = Field(default=512, ge=16, le=32768)
    max_output_tokens: int = Field(default=64, ge=1, le=4096)
    num_warmup_requests: int = Field(default=2, ge=0, le=1000)
    num_measured_requests: int = Field(default=8, ge=1, le=100000)
    stream: bool = True
    timeout_seconds: int = Field(default=60, ge=1, le=3600)
    save_responses: bool = False
    cost_per_gpu_hour_usd: float = Field(default=1.5, ge=0)
    run_location: RunLocation = "local_mock_endpoint"
    notes: str = ""

    @field_validator("quantization")
    @classmethod
    def validate_quantization(cls, value: str) -> str:
        return value.lower()


class BenchmarkMatrixRequest(BaseModel):
    base: BenchmarkRequest
    max_concurrency_list: list[int] = [1, 2, 4]
    batch_size_list: list[int] = [1]
    context_length_list: list[int] = [512, 2048]
    max_output_tokens_list: list[int] = [64, 128]
    precision_list: list[Precision] = ["bf16"]
    quantization_list: list[Quantization] = ["none"]


class RequestMetric(BaseModel):
    request_id: str
    backend_type: BackendType
    model_name: str
    precision: str
    quantization: str
    input_tokens: int
    output_tokens: int
    context_length_bucket: str
    concurrency: int
    batch_size: int
    start_time: datetime
    end_time: datetime
    end_to_end_latency_ms: float
    time_to_first_token_ms: float | None = None
    time_per_output_token_ms: float | None = None
    output_tokens_per_second: float
    success: bool
    error_message: str | None = None
    response_preview: str | None = None


class RunSummary(BaseModel):
    run_id: str
    run_name: str
    status: Literal["running", "completed", "failed"]
    started_at: datetime
    completed_at: datetime | None = None
    backend_type: BackendType
    model_name: str
    precision: str
    quantization: str
    run_location: RunLocation
    gpu_metrics_source: Literal["local", "remote", "unavailable"] = "unavailable"
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    mean_latency_ms: float | None = None
    median_latency_ms: float | None = None
    p50_latency_ms: float | None = None
    p90_latency_ms: float | None = None
    p95_latency_ms: float | None = None
    p99_latency_ms: float | None = None
    mean_ttft_ms: float | None = None
    mean_tpot_ms: float | None = None
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_tokens_per_second: float | None = None
    output_tokens_per_second: float | None = None
    requests_per_second: float | None = None
    peak_gpu_memory_mb: float | None = None
    average_gpu_utilization: float | None = None
    estimated_run_cost_usd: float | None = None
    estimated_cost_per_1m_input_tokens: float | None = None
    estimated_cost_per_1m_output_tokens: float | None = None
    estimated_cost_per_1000_requests: float | None = None
    config: dict[str, Any] = {}


class BenchmarkRun(BaseModel):
    summary: RunSummary
    metrics: list[RequestMetric]
    report_markdown: str
