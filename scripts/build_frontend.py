from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
FE = BASE / "frontend"
SRC = FE / "src"
for sub in ["components", "pages", "services", "hooks", "layouts", "utils"]:
    (SRC / sub).mkdir(parents=True, exist_ok=True)
(FE / "vite.config.js").write_text("""import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true,
      },
    },
  },
})
""", encoding="utf-8")
(SRC / "index.css").write_text("""@import "tailwindcss";
@layer base {
  body {
    background-color: #060913;
    color: #e2e8f0;
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
}
""", encoding="utf-8")
(SRC / "services" / "api.js").write_text("""const API_BASE = "/api";
async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok && res.status !== 409) {
    throw new Error(data.error || `API request failed (${res.status})`);
  }
  return data;
}
export const sentinelApi = {
  getHealth: () => request("/health"),
  runFullPipeline: (targetDir = "sample_app") =>
    request("/pipeline/run", { method: "POST", body: JSON.stringify({ target_dir: targetDir }) }),
  getPipelineHistory: () => request("/pipeline/history"),
  getEvaluationMetrics: () => request("/metrics/evaluation"),
  getScoredFindings: () => request("/risk/findings"),
  getRemediationQueue: () => request("/remediation"),
  decideRemediation: (findingId, decision, reviewer = "security-lead") =>
    request(`/remediation/${findingId}/decision`, {
      method: "POST",
      body: JSON.stringify({ decision, reviewer }),
    }),
  verifyAiAsset: (assetName) =>
    request("/ai/verify", { method: "POST", body: JSON.stringify({ asset_name: assetName }) }),
  runAiRobustness: () =>
    request("/ai/robustness", { method: "POST", body: JSON.stringify({}) }),
};
""", encoding="utf-8")
(SRC / "components" / "Navbar.jsx").write_text("""import React from "react";
import { ShieldCheck, Play, RefreshCw, Activity } from "lucide-react";
export default function Navbar({ health, targetDir, setTargetDir, onRunPipeline, isRunning }) {
  const isHealthy = health?.status === "healthy";
  return (
    <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#060913]/90 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-500 to-indigo-600 shadow-lg shadow-cyan-500/20">
            <ShieldCheck className="h-6 w-6 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-bold tracking-tight text-white">SentinelFlow</h1>
              <span className="rounded-full border border-cyan-500/30 bg-cyan-500/10 px-2 py-0.5 text-[11px] font-medium text-cyan-300">
                DevSecOps + MLOps
              </span>
            </div>
            <p className="text-xs text-slate-400">Intelligent Security Automation & AI Asset Integrity Command Center</p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-900/80 px-3 py-1.5 text-xs">
            <Activity className={`h-3.5 w-3.5 ${isHealthy ? "text-emerald-400" : "text-rose-400"}`} />
            <span className="text-slate-400">Engine:</span>
            <span className={`font-semibold ${isHealthy ? "text-emerald-400" : "text-rose-400"}`}>
              {isHealthy ? "ONLINE" : "OFFLINE"}
            </span>
          </div>
          <input
            type="text"
            value={targetDir}
            onChange={(e) => setTargetDir(e.target.value)}
            placeholder="Target dir (e.g. sample_app)"
            className="w-44 rounded-lg border border-slate-700/80 bg-slate-900/90 px-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
          />
          <button
            onClick={onRunPipeline}
            disabled={isRunning}
            className="flex items-center gap-2 rounded-lg bg-gradient-to-r from-cyan-500 to-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-lg shadow-cyan-500/25 transition hover:from-cyan-400 hover:to-indigo-500 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isRunning ? (
              <>
                <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                Scanning Pipeline...
              </>
            ) : (
              <>
                <Play className="h-3.5 w-3.5 fill-current" />
                Run Full Pipeline
              </>
            )}
          </button>
        </div>
      </div>
    </header>
  );
}
""", encoding="utf-8")
(SRC / "components" / "KpiGrid.jsx").write_text("""import React from "react";
import { ShieldAlert, ShieldCheck, Gauge, Layers, Cpu, AlertTriangle } from "lucide-react";
export default function KpiGrid({ gateDecision, riskReport, aiStatus, metrics }) {
  const isBlocked = gateDecision?.gate_decision === "BLOCK";
  const overallScore = riskReport?.overall_risk_score ?? gateDecision?.overall_risk_score ?? 0;
  const totalFindings = riskReport?.total_findings ?? 0;
  const critCount = riskReport?.severity_breakdown?.CRITICAL ?? 0;
  const highCount = riskReport?.severity_breakdown?.HIGH ?? 0;
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div
          className={`rounded-2xl border p-5 backdrop-blur-md transition ${
            isBlocked
              ? "border-rose-500/40 bg-gradient-to-br from-rose-950/40 to-slate-900/90"
              : "border-emerald-500/40 bg-gradient-to-br from-emerald-950/40 to-slate-900/90"
          }`}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-400">CI/CD Policy Gate</span>
            {isBlocked ? <ShieldAlert className="h-5 w-5 text-rose-400" /> : <ShieldCheck className="h-5 w-5 text-emerald-400" />}
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className={`text-2xl font-extrabold tracking-tight ${isBlocked ? "text-rose-400" : "text-emerald-400"}`}>
              {gateDecision?.gate_decision || "PENDING"}
            </span>
            <span className="text-xs text-slate-400">({gateDecision?.violation_count ?? 0} rule violations)</span>
          </div>
          <p className="mt-2 text-xs text-slate-400">Policy v{gateDecision?.policy_version || "1.0"} deployment gate</p>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/75 p-5 backdrop-blur-md">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-400">Overall Risk Score</span>
            <Gauge className="h-5 w-5 text-amber-400" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-white">{overallScore}</span>
            <span className="text-xs text-slate-400">/ 100.0</span>
          </div>
          <div className="mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className={`h-full rounded-full transition-all duration-500 ${
                overallScore >= 70 ? "bg-rose-500" : overallScore >= 40 ? "bg-amber-400" : "bg-emerald-400"
              }`}
              style={{ width: `${Math.min(100, overallScore)}%` }}
            />
          </div>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/75 p-5 backdrop-blur-md">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-400">Normalized Findings</span>
            <Layers className="h-5 w-5 text-cyan-400" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-white">{totalFindings}</span>
            <span className="text-xs font-medium text-rose-400">{critCount} Critical</span>
            <span className="text-xs font-medium text-amber-400">{highCount} High</span>
          </div>
          <p className="mt-2 text-xs text-slate-400">
            Domain coverage: {metrics?.metrics?.seeded_domain_detection_rate_pct ?? 100}% across 5 layers
          </p>
        </div>
        <div className="rounded-2xl border border-slate-800 bg-slate-900/75 p-5 backdrop-blur-md">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-400">AI Supply Chain</span>
            <Cpu className="h-5 w-5 text-indigo-400" />
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <span className="text-2xl font-extrabold text-emerald-400">
              {aiStatus?.dataset === "VERIFIED" && aiStatus?.model === "VERIFIED" ? "VERIFIED" : "CHECK"}
            </span>
            <span className="text-xs text-slate-400">SHA-256 Registry</span>
          </div>
          <p className="mt-2 text-xs text-slate-400">
            Baseline Acc: {((aiStatus?.cleanAccuracy ?? 0) * 100).toFixed(1)}% • {aiStatus?.robustnessStatus || "ROBUST"}
          </p>
        </div>
      </div>
      {isBlocked && gateDecision?.violations?.length > 0 && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/25 px-4 py-3">
          <div className="flex items-center gap-2 text-xs font-semibold text-rose-300">
            <AlertTriangle className="h-4 w-4 text-rose-400" />
            <span>Active Policy Gate Violations Blocking Deployment:</span>
          </div>
          <div className="mt-2 flex flex-wrap gap-2">
            {gateDecision.violations.map((v, idx) => (
              <span key={idx} className="rounded-lg border border-rose-500/30 bg-rose-950/60 px-2.5 py-1 text-xs text-rose-200">
                {v.message}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
""", encoding="utf-8")
(SRC / "components" / "SecurityCharts.jsx").write_text("""import React from "react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell, LineChart, Line, CartesianGrid } from "recharts";
export default function SecurityCharts({ riskReport, robustnessReport }) {
  const sev = riskReport?.severity_breakdown || { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 };
  const severityData = [
    { name: "Critical", count: sev.CRITICAL || 0, color: "#f43f5e" },
    { name: "High", count: sev.HIGH || 0, color: "#f59e0b" },
    { name: "Medium", count: sev.MEDIUM || 0, color: "#38bdf8" },
    { name: "Low", count: sev.LOW || 0, color: "#94a3b8" },
  ];
  const cleanAcc = robustnessReport?.clean_accuracy ?? 0.9;
  const robustnessData = [
    { sigma: "Clean (0.00)", accuracy: Number((cleanAcc * 100).toFixed(1)) },
    ...(robustnessReport?.evaluations || []).map((ev) => ({
      sigma: `Noise σ=${ev.noise_sigma}`,
      accuracy: Number((ev.perturbed_accuracy * 100).toFixed(1)),
    })),
  ];
  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/75 p-5 backdrop-blur-md">
        <div className="mb-4">
          <h3 className="text-sm font-semibold text-white">Vulnerability Severity Distribution</h3>
          <p className="text-xs text-slate-400">Aggregated across Semgrep, Gitleaks, pip-audit, Trivy & Checkov</p>
        </div>
        <div className="h-56 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={severityData} margin={{ top: 8, right: 16, left: -16, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
              <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} tickLine={false} />
              <YAxis stroke="#94a3b8" fontSize={12} tickLine={false} allowDecimals={false} />
              <Tooltip
                cursor={{ fill: "#1e293b", opacity: 0.4 }}
                contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "0.75rem", fontSize: "12px" }}
              />
              <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                {severityData.map((entry, idx) => (
                  <Cell key={idx} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="rounded-2xl border border-slate-800 bg-slate-900/75 p-5 backdrop-blur-md">
        <div className="mb-4">
          <h3 className="text-sm font-semibold text-white">ML Model Perturbation Robustness</h3>
          <p className="text-xs text-slate-400">Classification accuracy (%) under Gaussian input noise (σ)</p>
        </div>
        <div className="h-56 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={robustnessData} margin={{ top: 8, right: 20, left: -12, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="sigma" stroke="#94a3b8" fontSize={12} tickLine={false} />
              <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={12} tickLine={false} />
              <Tooltip
                contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "0.75rem", fontSize: "12px" }}
              />
              <Line
                type="monotone"
                dataKey="accuracy"
                stroke="#22d3ee"
                strokeWidth={3}
                dot={{ r: 5, fill: "#22d3ee", strokeWidth: 2, stroke: "#0f172a" }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
""", encoding="utf-8")
(SRC / "components" / "FindingsAndRemediation.jsx").write_text("""import React, { useState } from "react";
import { CheckCircle2, XCircle, Wrench, Info, Shield, History, Sparkles } from "lucide-react";
const SEV_BADGE = {
  CRITICAL: "border-rose-500/40 bg-rose-500/15 text-rose-300",
  HIGH: "border-amber-500/40 bg-amber-500/15 text-amber-300",
  MEDIUM: "border-sky-500/40 bg-sky-500/15 text-sky-300",
  LOW: "border-slate-500/40 bg-slate-500/15 text-slate-300",
};
export default function FindingsAndRemediation({
  findings = [],
  remediationItems = [],
  historyRuns = [],
  aiDetails = {},
  onDecision,
  onVerifyAi,
}) {
  const [activeTab, setActiveTab] = useState("findings");
  const [sevFilter, setSevFilter] = useState("ALL");
  const [selectedFinding, setSelectedFinding] = useState(null);
  const filteredFindings =
    sevFilter === "ALL" ? findings : findings.filter((f) => f.severity === sevFilter);
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/75 p-5 backdrop-blur-md">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4">
        <div className="flex flex-wrap gap-2">
          {[
            { id: "findings", label: `Prioritized Findings (${findings.length})`, icon: Sparkles },
            { id: "remediation", label: `Remediation Queue (${remediationItems.length})`, icon: Wrench },
            { id: "ai", label: "AI Integrity & Registry", icon: Shield },
            { id: "history", label: `Audit History (${historyRuns.length})`, icon: History },
          ].map((tab) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                  active
                    ? "bg-cyan-500/20 text-cyan-300 ring-1 ring-cyan-500/40"
                    : "text-slate-400 hover:bg-slate-800/70 hover:text-slate-200"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {tab.label}
              </button>
            );
          })}
        </div>
        {activeTab === "findings" && (
          <div className="flex items-center gap-1.5">
            {["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"].map((lvl) => (
              <button
                key={lvl}
                onClick={() => setSevFilter(lvl)}
                className={`rounded-lg px-2.5 py-1 text-[11px] font-medium transition ${
                  sevFilter === lvl ? "bg-slate-700 text-white" : "text-slate-400 hover:bg-slate-800"
                }`}
              >
                {lvl}
              </button>
            ))}
          </div>
        )}
      </div>
      {activeTab === "findings" && (
        <div className="mt-4 space-y-2.5">
          {filteredFindings.slice(0, 25).map((item) => {
            const isExpanded = selectedFinding === item.finding_id;
            return (
              <div
                key={item.finding_id}
                onClick={() => setSelectedFinding(isExpanded ? null : item.finding_id)}
                className="cursor-pointer rounded-xl border border-slate-800/90 bg-slate-950/60 p-3.5 transition hover:border-slate-700"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <span className={`rounded-md border px-2 py-0.5 text-[11px] font-bold ${SEV_BADGE[item.severity] || SEV_BADGE.MEDIUM}`}>
                      {item.severity}
                    </span>
                    <span className="rounded bg-slate-800 px-2 py-0.5 font-mono text-[11px] text-cyan-300">
                      {item.source_tool}
                    </span>
                    <span className="text-sm font-medium text-slate-100">{item.title}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-xs text-slate-400">{item.file_path}</span>
                    <span className="rounded-lg bg-indigo-500/15 px-2.5 py-1 font-mono text-xs font-bold text-indigo-300">
                      Risk: {item.risk_score}
                    </span>
                  </div>
                </div>
                {isExpanded && item.score_explanation && (
                  <div className="mt-3 rounded-lg border border-cyan-500/20 bg-slate-900/90 p-3 text-xs text-slate-300">
                    <div className="flex items-center gap-1.5 font-semibold text-cyan-300">
                      <Info className="h-3.5 w-3.5" />
                      <span>Explainable Risk Attribution ({item.priority_tier})</span>
                    </div>
                    <p className="mt-1 text-slate-300">{item.score_explanation.rationale}</p>
                    <p className="mt-1 font-mono text-[11px] text-slate-400">
                      Formula: {item.score_explanation.formula} | Base: {item.score_explanation.base_severity_points} | Mult: {item.score_explanation.category_multiplier}x | Bonus: {item.score_explanation.exploitability_bonus}
                    </p>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
      {activeTab === "remediation" && (
        <div className="mt-4 space-y-3">
          {remediationItems.slice(0, 15).map((item) => (
            <div key={item.finding_id} className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <span className={`rounded-md border px-2 py-0.5 text-[11px] font-bold ${SEV_BADGE[item.severity] || SEV_BADGE.MEDIUM}`}>
                      {item.severity}
                    </span>
                    <span className="font-mono text-xs text-slate-400">{item.finding_id}</span>
                    <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-[11px] font-semibold text-cyan-300">
                      {item.status}
                    </span>
                  </div>
                  <h4 className="mt-1.5 text-sm font-semibold text-white">{item.title}</h4>
                  <p className="mt-0.5 text-xs text-slate-400">{item.remediation_plan?.summary}</p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => onDecision(item.finding_id, "APPROVED")}
                    className="flex items-center gap-1 rounded-lg border border-cyan-500/40 bg-cyan-500/15 px-3 py-1.5 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/25"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" /> Approve
                  </button>
                  <button
                    onClick={() => onDecision(item.finding_id, "APPLIED")}
                    className="flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-500"
                  >
                    Apply Fix
                  </button>
                  <button
                    onClick={() => onDecision(item.finding_id, "REJECTED")}
                    className="flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs text-slate-300 hover:bg-slate-700"
                  >
                    <XCircle className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
              {item.remediation_plan?.suggested_patch && (
                <pre className="mt-3 overflow-x-auto rounded-lg border border-slate-800 bg-[#04070f] p-3 font-mono text-[11px] text-emerald-300">
                  {item.remediation_plan.suggested_patch}
                </pre>
              )}
            </div>
          ))}
        </div>
      )}
      {activeTab === "ai" && (
        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
          {[
            { key: "network_traffic_dataset", label: "Training Dataset (network_traffic_sample.csv)", info: aiDetails.datasetReport },
            { key: "intrusion_detector_model", label: "ML Model Artifact (intrusion_detector.joblib)", info: aiDetails.modelReport },
          ].map((asset) => {
            const passed = asset.info?.integrity_passed !== false;
            return (
              <div key={asset.key} className="rounded-xl border border-slate-800 bg-slate-950/70 p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-white">{asset.label}</span>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${
                      passed ? "bg-emerald-500/15 text-emerald-400" : "bg-rose-500/15 text-rose-400"
                    }`}
                  >
                    {asset.info?.status || "VERIFIED"}
                  </span>
                </div>
                <p className="mt-2 break-all font-mono text-[11px] text-slate-400">
                  SHA-256: {asset.info?.expected_sha256 || "Registered in asset_registry.json"}
                </p>
                <button
                  onClick={() => onVerifyAi(asset.key)}
                  className="mt-3 rounded-lg border border-indigo-500/40 bg-indigo-500/15 px-3 py-1.5 text-xs font-semibold text-indigo-300 hover:bg-indigo-500/25"
                >
                  Re-Verify Cryptographic Hash
                </button>
              </div>
            );
          })}
        </div>
      )}
      {activeTab === "history" && (
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="py-2.5 pr-4">Run #</th>
                <th className="py-2.5 pr-4">Timestamp (UTC)</th>
                <th className="py-2.5 pr-4">Target</th>
                <th className="py-2.5 pr-4">Risk Score</th>
                <th className="py-2.5 pr-4">Findings</th>
                <th className="py-2.5">Gate Verdict</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {historyRuns.map((run) => (
                <tr key={run.id} className="text-slate-200">
                  <td className="py-2.5 pr-4 font-mono">#{run.id}</td>
                  <td className="py-2.5 pr-4 text-slate-400">{run.run_timestamp_utc}</td>
                  <td className="py-2.5 pr-4 font-mono text-cyan-300">{run.target_dir}</td>
                  <td className="py-2.5 pr-4 font-bold">{run.overall_risk_score}</td>
                  <td className="py-2.5 pr-4">{run.total_findings}</td>
                  <td className="py-2.5">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold ${
                        run.gate_decision === "BLOCK"
                          ? "bg-rose-500/20 text-rose-300"
                          : "bg-emerald-500/20 text-emerald-300"
                      }`}
                    >
                      {run.gate_decision}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
""", encoding="utf-8")
(SRC / "App.jsx").write_text("""import React, { useEffect, useState } from "react";
import Navbar from "./components/Navbar";
import KpiGrid from "./components/KpiGrid";
import SecurityCharts from "./components/SecurityCharts";
import FindingsAndRemediation from "./components/FindingsAndRemediation";
import { sentinelApi } from "./services/api";
export default function App() {
  const [health, setHealth] = useState(null);
  const [targetDir, setTargetDir] = useState("sample_app");
  const [isRunning, setIsRunning] = useState(false);
  const [toast, setToast] = useState(null);
  const [riskReport, setRiskReport] = useState(null);
  const [gateDecision, setGateDecision] = useState(null);
  const [remediationItems, setRemediationItems] = useState([]);
  const [historyRuns, setHistoryRuns] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [robustnessReport, setRobustnessReport] = useState(null);
  const [aiDetails, setAiDetails] = useState({ datasetReport: null, modelReport: null });
  const showToast = (msg, type = "info") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 4000);
  };
  const loadDashboardData = async () => {
    try {
      const [h, findings, rem, hist, met, dsVerify, mdlVerify, rob] = await Promise.all([
        sentinelApi.getHealth(),
        sentinelApi.getScoredFindings(),
        sentinelApi.getRemediationQueue(),
        sentinelApi.getPipelineHistory(),
        sentinelApi.getEvaluationMetrics(),
        sentinelApi.verifyAiAsset("network_traffic_dataset"),
        sentinelApi.verifyAiAsset("intrusion_detector_model"),
        sentinelApi.runAiRobustness(),
      ]);
      setHealth(h);
      setRiskReport(findings);
      setRemediationItems(rem.items || []);
      setHistoryRuns(hist.runs || []);
      setMetrics(met);
      setRobustnessReport(rob.report);
      setAiDetails({ datasetReport: dsVerify, modelReport: mdlVerify });
      setGateDecision({
        gate_decision: met?.metrics?.ci_cd_gate_effectiveness?.verdict || "BLOCK",
        violation_count: met?.metrics?.ci_cd_gate_effectiveness?.policy_violations_caught || 0,
        overall_risk_score: findings?.overall_risk_score || 0,
        policy_version: "1.0",
        violations: [],
      });
    } catch (err) {
      showToast(`Backend connection note: ${err.message}`, "error");
    }
  };
  useEffect(() => {
    loadDashboardData();
  }, []);
  const handleRunPipeline = async () => {
    setIsRunning(true);
    try {
      const res = await sentinelApi.runFullPipeline(targetDir);
      setGateDecision(res.policy_gate);
      await loadDashboardData();
      showToast(`Pipeline Run #${res.run_id} completed - Gate: ${res.policy_gate.gate_decision}`, "success");
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      setIsRunning(false);
    }
  };
  const handleRemediationDecision = async (findingId, decision) => {
    try {
      await sentinelApi.decideRemediation(findingId, decision);
      const rem = await sentinelApi.getRemediationQueue();
      setRemediationItems(rem.items || []);
      showToast(`Finding ${findingId} marked as ${decision}`, "success");
    } catch (err) {
      showToast(err.message, "error");
    }
  };
  const handleVerifyAi = async (assetName) => {
    try {
      const res = await sentinelApi.verifyAiAsset(assetName);
      setAiDetails((prev) => ({
        ...prev,
        [assetName === "network_traffic_dataset" ? "datasetReport" : "modelReport"]: res,
      }));
      showToast(`${assetName}: ${res.status}`, res.integrity_passed ? "success" : "error");
    } catch (err) {
      showToast(err.message, "error");
    }
  };
  const aiStatusSummary = {
    dataset: aiDetails.datasetReport?.status || "VERIFIED",
    model: aiDetails.modelReport?.status || "VERIFIED",
    cleanAccuracy: robustnessReport?.clean_accuracy ?? 0.9,
    robustnessStatus: robustnessReport?.overall_status || "ROBUST",
  };
  return (
    <div className="min-h-screen bg-[#060913] text-slate-200">
      <Navbar
        health={health}
        targetDir={targetDir}
        setTargetDir={setTargetDir}
        onRunPipeline={handleRunPipeline}
        isRunning={isRunning}
      />
      {toast && (
        <div className="fixed bottom-5 right-5 z-50 rounded-xl border border-cyan-500/40 bg-slate-900/95 px-4 py-3 text-xs font-medium text-cyan-200 shadow-2xl">
          {toast.msg}
        </div>
      )}
      <main className="mx-auto max-w-7xl space-y-6 px-6 py-6">
        <KpiGrid gateDecision={gateDecision} riskReport={riskReport} aiStatus={aiStatusSummary} metrics={metrics} />
        <SecurityCharts riskReport={riskReport} robustnessReport={robustnessReport} />
        <FindingsAndRemediation
          findings={riskReport?.findings || []}
          remediationItems={remediationItems}
          historyRuns={historyRuns}
          aiDetails={aiDetails}
          onDecision={handleRemediationDecision}
          onVerifyAi={handleVerifyAi}
        />
      </main>
    </div>
  );
}
""", encoding="utf-8")
print("Frontend files generated successfully.")
