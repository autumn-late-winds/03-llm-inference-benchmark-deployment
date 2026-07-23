export const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export type Deployment = {
  deployment_id: string;
  name: string;
  backend_type: string;
  model_name: string;
  base_url: string;
  api_key: string;
  precision: string;
  quantization: string;
  run_location: string;
  healthy?: boolean | null;
  health_message: string;
};

export type BenchmarkConfig = {
  run_name: string;
  deployment_id?: string;
  workload: string;
  concurrency: number;
  batch_size: number;
  context_length: number;
  max_output_tokens: number;
  num_warmup_requests: number;
  num_measured_requests: number;
  stream: boolean;
  save_responses: boolean;
  cost_per_gpu_hour_usd: number;
};

export type RunSummary = {
  run_id: string;
  run_name: string;
  status: string;
  backend_type: string;
  model_name: string;
  precision: string;
  quantization: string;
  run_location: string;
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  p50_latency_ms?: number;
  p95_latency_ms?: number;
  p99_latency_ms?: number;
  mean_ttft_ms?: number;
  mean_tpot_ms?: number;
  output_tokens_per_second?: number;
  requests_per_second?: number;
  estimated_run_cost_usd?: number;
  estimated_cost_per_1m_output_tokens?: number;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || response.statusText);
  }
  return response.json();
}

export const api = {
  deployments: () => request<Deployment[]>("/deployments"),
  testDeployment: (id: string) => request<Deployment>(`/deployments/${id}/test`, { method: "POST" }),
  registerDeployment: (payload: Partial<Deployment>) =>
    request<Deployment>("/deployments/register", { method: "POST", body: JSON.stringify(payload) }),
  runs: () => request<RunSummary[]>("/benchmark/runs"),
  runBenchmark: (payload: BenchmarkConfig) =>
    request<RunSummary>("/benchmark/run", { method: "POST", body: JSON.stringify(payload) }),
  report: (runId: string) => fetch(`${API_BASE}/reports/${runId}/markdown`).then((r) => r.text()),
};
