import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { Activity, Cloud, Cpu, Database, Download, Gauge, Play, RefreshCw, ShieldCheck } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, API_BASE, BenchmarkConfig, Deployment, RunSummary } from "./api/client";
import "./styles.css";

const defaultConfig: BenchmarkConfig = {
  run_name: "local_mock_smoke",
  workload: "short_chat",
  concurrency: 2,
  batch_size: 1,
  context_length: 512,
  max_output_tokens: 64,
  num_warmup_requests: 2,
  num_measured_requests: 8,
  stream: true,
  save_responses: false,
  cost_per_gpu_hour_usd: 1.5,
};

function fmt(value?: number, digits = 1) {
  if (value === undefined || value === null) return "n/a";
  return value.toFixed(digits);
}

function DeploymentPanel({
  deployments,
  selectedId,
  setSelectedId,
  refresh,
}: {
  deployments: Deployment[];
  selectedId: string;
  setSelectedId: (id: string) => void;
  refresh: () => void;
}) {
  const [form, setForm] = useState({
    name: "Cloud Qwen3 vLLM endpoint",
    backend_type: "vllm",
    model_name: "Qwen/Qwen3-8B-Instruct",
    base_url: "http://your-cloud-gpu-server:8001/v1",
    api_key: "EMPTY",
    precision: "bf16",
    quantization: "none",
    run_location: "remote_cloud_endpoint",
  });
  const [busyId, setBusyId] = useState("");

  async function register() {
    await api.registerDeployment(form);
    refresh();
  }

  async function test(id: string) {
    setBusyId(id);
    try {
      await api.testDeployment(id);
      refresh();
    } finally {
      setBusyId("");
    }
  }

  return (
    <section className="panel">
      <div className="panelHeader">
        <Cloud size={18} />
        <h2>Deployments</h2>
      </div>
      <div className="deployList">
        {deployments.map((dep) => (
          <button
            key={dep.deployment_id}
            className={`deployItem ${selectedId === dep.deployment_id ? "selected" : ""}`}
            onClick={() => setSelectedId(dep.deployment_id)}
          >
            <span className="deployName">{dep.name}</span>
            <span>{dep.backend_type} · {dep.precision} · {dep.quantization}</span>
            <small>{dep.run_location}</small>
            <span className={dep.healthy ? "ok" : dep.healthy === false ? "bad" : "muted"}>
              {dep.health_message}
            </span>
          </button>
        ))}
      </div>
      <button className="secondaryButton" onClick={() => test(selectedId)} disabled={!selectedId || busyId === selectedId}>
        <ShieldCheck size={16} /> {busyId ? "Testing..." : "Test endpoint"}
      </button>
      <div className="formGrid">
        <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        <select value={form.backend_type} onChange={(e) => setForm({ ...form, backend_type: e.target.value })}>
          <option value="vllm">vLLM</option>
          <option value="transformers">Transformers</option>
          <option value="tensorrt_llm">TensorRT LLM</option>
          <option value="external_openai_compatible">External</option>
          <option value="mock">Mock</option>
        </select>
        <input value={form.base_url} onChange={(e) => setForm({ ...form, base_url: e.target.value })} />
        <input value={form.api_key} onChange={(e) => setForm({ ...form, api_key: e.target.value })} />
        <select value={form.precision} onChange={(e) => setForm({ ...form, precision: e.target.value })}>
          <option value="bf16">BF16</option>
          <option value="fp16">FP16</option>
          <option value="int8">INT8 label</option>
          <option value="int4">INT4 label</option>
        </select>
        <select value={form.quantization} onChange={(e) => setForm({ ...form, quantization: e.target.value })}>
          <option value="none">none</option>
          <option value="int8">INT8</option>
          <option value="int4">INT4</option>
          <option value="awq">AWQ</option>
          <option value="gptq">GPTQ</option>
        </select>
      </div>
      <button className="secondaryButton" onClick={register}><Database size={16} /> Register endpoint</button>
    </section>
  );
}

function BenchmarkRunner({
  selectedId,
  onRunComplete,
}: {
  selectedId: string;
  onRunComplete: () => void;
}) {
  const [config, setConfig] = useState<BenchmarkConfig>(defaultConfig);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  async function run() {
    setRunning(true);
    setError("");
    try {
      await api.runBenchmark({ ...config, deployment_id: selectedId });
      onRunComplete();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setRunning(false);
    }
  }

  return (
    <section className="panel">
      <div className="panelHeader">
        <Gauge size={18} />
        <h2>Benchmark Config</h2>
      </div>
      <div className="configGrid">
        <label>Run name<input value={config.run_name} onChange={(e) => setConfig({ ...config, run_name: e.target.value })} /></label>
        <label>Workload<select value={config.workload} onChange={(e) => setConfig({ ...config, workload: e.target.value })}>
          <option value="short_chat">short chat</option>
          <option value="medium_context">medium context</option>
          <option value="long_context">long context</option>
          <option value="rag_style">RAG style</option>
          <option value="summarization">summarization</option>
          <option value="coding_light">coding light</option>
        </select></label>
        <label>Concurrency<input type="number" min="1" value={config.concurrency} onChange={(e) => setConfig({ ...config, concurrency: Number(e.target.value) })} /></label>
        <label>Batch size<input type="number" min="1" value={config.batch_size} onChange={(e) => setConfig({ ...config, batch_size: Number(e.target.value) })} /></label>
        <label>Context length<input type="number" min="16" value={config.context_length} onChange={(e) => setConfig({ ...config, context_length: Number(e.target.value) })} /></label>
        <label>Output tokens<input type="number" min="1" value={config.max_output_tokens} onChange={(e) => setConfig({ ...config, max_output_tokens: Number(e.target.value) })} /></label>
        <label>Warmup<input type="number" min="0" value={config.num_warmup_requests} onChange={(e) => setConfig({ ...config, num_warmup_requests: Number(e.target.value) })} /></label>
        <label>Measured<input type="number" min="1" value={config.num_measured_requests} onChange={(e) => setConfig({ ...config, num_measured_requests: Number(e.target.value) })} /></label>
        <label>GPU $/hour<input type="number" step="0.1" min="0" value={config.cost_per_gpu_hour_usd} onChange={(e) => setConfig({ ...config, cost_per_gpu_hour_usd: Number(e.target.value) })} /></label>
        <label className="check"><input type="checkbox" checked={config.stream} onChange={(e) => setConfig({ ...config, stream: e.target.checked })} /> streaming</label>
      </div>
      <button className="primaryButton" onClick={run} disabled={!selectedId || running}>
        <Play size={17} /> {running ? "Running benchmark..." : "Start benchmark"}
      </button>
      {error && <pre className="errorBox">{error}</pre>}
    </section>
  );
}

function ResultsDashboard({ runs, selectedRun, setSelectedRun }: { runs: RunSummary[]; selectedRun?: RunSummary; setSelectedRun: (run: RunSummary) => void }) {
  const latest = selectedRun ?? runs[0];
  const chartData = runs.slice(0, 12).reverse().map((run) => ({
    name: run.run_name.slice(0, 18),
    p95: run.p95_latency_ms ?? 0,
    tps: run.output_tokens_per_second ?? 0,
    cost: run.estimated_cost_per_1m_output_tokens ?? 0,
  }));

  return (
    <section className="results">
      <div className="metricStrip">
        <div><Activity size={16} /><span>p95 latency</span><strong>{fmt(latest?.p95_latency_ms)} ms</strong></div>
        <div><Cpu size={16} /><span>output TPS</span><strong>{fmt(latest?.output_tokens_per_second)} tok/s</strong></div>
        <div><Gauge size={16} /><span>RPS</span><strong>{fmt(latest?.requests_per_second, 2)}</strong></div>
        <div><Database size={16} /><span>run cost</span><strong>${fmt(latest?.estimated_run_cost_usd, 5)}</strong></div>
      </div>
      <div className="chartRow">
        <div className="chartPanel">
          <h3>Latency Comparison</h3>
          <ResponsiveContainer width="100%" height={210}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#d8dde4" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="p95" stroke="#2563eb" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="chartPanel">
          <h3>Throughput</h3>
          <ResponsiveContainer width="100%" height={210}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#d8dde4" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="tps" fill="#059669" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="tableWrap">
        <table>
          <thead>
            <tr><th>Run</th><th>Backend</th><th>Precision</th><th>Req</th><th>p50</th><th>p95</th><th>TTFT</th><th>TPS</th><th>Cost/1M out</th></tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr key={run.run_id} onClick={() => setSelectedRun(run)} className={latest?.run_id === run.run_id ? "activeRow" : ""}>
                <td>{run.run_name}</td><td>{run.backend_type}</td><td>{run.precision}/{run.quantization}</td><td>{run.successful_requests}/{run.total_requests}</td>
                <td>{fmt(run.p50_latency_ms)}</td><td>{fmt(run.p95_latency_ms)}</td><td>{fmt(run.mean_ttft_ms)}</td><td>{fmt(run.output_tokens_per_second)}</td><td>${fmt(run.estimated_cost_per_1m_output_tokens, 2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function ReportViewer({ run }: { run?: RunSummary }) {
  const [markdown, setMarkdown] = useState("");
  useEffect(() => {
    if (!run) return;
    api.report(run.run_id).then(setMarkdown).catch(() => setMarkdown(""));
  }, [run?.run_id]);
  if (!run) return <section className="panel report"><h2>Report</h2><p className="muted">Run a benchmark to generate a report.</p></section>;
  return (
    <section className="panel report">
      <div className="panelHeader"><Download size={18} /><h2>Report Viewer</h2></div>
      <div className="reportActions">
        <a href={`${API_BASE}/reports/${run.run_id}/download_markdown`}>Markdown</a>
        <a href={`${API_BASE}/benchmark/runs/${run.run_id}/download_json`}>JSON</a>
        <a href={`${API_BASE}/benchmark/runs/${run.run_id}/download_csv`}>CSV</a>
      </div>
      <pre>{markdown}</pre>
    </section>
  );
}

function App() {
  const [deployments, setDeployments] = useState<Deployment[]>([]);
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [selectedDeployment, setSelectedDeployment] = useState("");
  const [selectedRun, setSelectedRun] = useState<RunSummary | undefined>();

  async function refresh() {
    const [deps, runList] = await Promise.all([api.deployments(), api.runs()]);
    setDeployments(deps);
    setRuns(runList);
    if (!selectedDeployment && deps[0]) setSelectedDeployment(deps[0].deployment_id);
  }

  useEffect(() => { refresh(); }, []);
  const selectedRunResolved = useMemo(() => selectedRun ?? runs[0], [selectedRun, runs]);

  return (
    <main>
      <header className="topbar">
        <div>
          <h1>Qwen3 LLM Inference Benchmark</h1>
          <p>Local dashboard mode defaults to mock OpenAI API. Real Qwen3 weights belong on the cloud GPU server.</p>
        </div>
        <button className="iconButton" onClick={refresh} aria-label="Refresh data"><RefreshCw size={18} /></button>
      </header>
      <div className="layout">
        <div className="leftColumn">
          <DeploymentPanel deployments={deployments} selectedId={selectedDeployment} setSelectedId={setSelectedDeployment} refresh={refresh} />
          <BenchmarkRunner selectedId={selectedDeployment} onRunComplete={refresh} />
        </div>
        <div className="rightColumn">
          <ResultsDashboard runs={runs} selectedRun={selectedRunResolved} setSelectedRun={setSelectedRun} />
          <ReportViewer run={selectedRunResolved} />
        </div>
      </div>
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
