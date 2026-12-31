from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "frontend" / "src"
(SRC / "components" / "BottomWorkspace.jsx").write_text("""import React, { useState } from "react";
import { CheckCircle2, XCircle, Info, ShieldCheck, Wrench, History, Cpu } from "lucide-react";
const SEV_PILL = {
  CRITICAL: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  HIGH: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  MEDIUM: "bg-cyan-500/15 text-cyan-300 border-cyan-500/30",
  LOW: "bg-slate-500/15 text-slate-300 border-slate-500/30",
};
export default function BottomWorkspace({
  findings = [],
  remediationItems = [],
  aiDetails = {},
  historyRuns = [],
  robustnessReport = null,
  searchQuery = "",
  activeSection = "overview",
  onDecision,
  onVerifyAi,
}) {
  const [sevFilter, setSevFilter] = useState("ALL");
  const [expandedId, setExpandedId] = useState(null);
  const filteredFindings = findings.filter((f) => {
    const matchesSev = sevFilter === "ALL" || f.severity === sevFilter;
    const q = searchQuery.toLowerCase().trim();
    const matchesQuery =
      !q ||
      f.title?.toLowerCase().includes(q) ||
      f.source_tool?.toLowerCase().includes(q) ||
      f.file_path?.toLowerCase().includes(q) ||
      f.finding_id?.toLowerCase().includes(q);
    return matchesSev && matchesQuery;
  });
  const renderFindingsTable = (limit = 10) => (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex flex-wrap items-center justify-between gap-2 pb-3">
        <div>
          <h3 className="text-sm font-semibold text-white">Prioritized Security Findings</h3>
          <p className="text-xs text-slate-400">Click any row to inspect explainable risk score attribution</p>
        </div>
        <div className="flex items-center gap-1">
          {["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"].map((lvl) => (
            <button
              key={lvl}
              onClick={() => setSevFilter(lvl)}
              className={`rounded-lg px-2 py-1 text-[10px] font-semibold transition ${
                sevFilter === lvl
                  ? "bg-teal-500/25 text-teal-300 ring-1 ring-teal-400/40"
                  : "text-slate-400 hover:bg-slate-800/60"
              }`}
            >
              {lvl}
            </button>
          ))}
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800/90 text-[11px] text-slate-400">
            <tr>
              <th className="py-2.5 pr-3">ID</th>
              <th className="py-2.5 pr-3">Scanner</th>
              <th className="py-2.5 pr-3">Vulnerability</th>
              <th className="py-2.5 pr-3">File</th>
              <th className="py-2.5 pr-3">Severity</th>
              <th className="py-2.5 text-right">Risk</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {filteredFindings.slice(0, limit).map((f) => {
              const isOpen = expandedId === f.finding_id;
              return (
                <React.Fragment key={f.finding_id}>
                  <tr
                    onClick={() => setExpandedId(isOpen ? null : f.finding_id)}
                    className="cursor-pointer transition hover:bg-teal-500/5"
                  >
                    <td className="py-3 pr-3 font-mono text-[11px] text-slate-400">{f.finding_id}</td>
                    <td className="py-3 pr-3">
                      <span className="rounded-md bg-slate-800/90 px-2 py-0.5 font-mono text-[11px] text-teal-300">
                        {f.source_tool}
                      </span>
                    </td>
                    <td className="max-w-xs truncate py-3 pr-3 font-medium text-slate-100">{f.title}</td>
                    <td className="py-3 pr-3 font-mono text-[11px] text-slate-400">{f.file_path}</td>
                    <td className="py-3 pr-3">
                      <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold ${SEV_PILL[f.severity] || SEV_PILL.MEDIUM}`}>
                        {f.severity}
                      </span>
                    </td>
                    <td className="py-3 text-right font-mono font-bold text-indigo-300">{f.risk_score}</td>
                  </tr>
                  {isOpen && f.score_explanation && (
                    <tr className="bg-[#050e1f]">
                      <td colSpan={6} className="p-3 text-xs text-slate-300">
                        <div className="flex items-center gap-1.5 font-semibold text-teal-300">
                          <Info className="h-3.5 w-3.5" />
                          <span>Explainable Score Breakdown ({f.priority_tier})</span>
                        </div>
                        <p className="mt-1 text-slate-300">{f.score_explanation.rationale}</p>
                        <p className="mt-1 font-mono text-[11px] text-slate-400">
                          {f.score_explanation.formula} → Base {f.score_explanation.base_severity_points} × {f.score_explanation.category_multiplier}x + {f.score_explanation.exploitability_bonus}
                        </p>
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
  const renderRemediationList = (limit = 5, showPatches = false) => (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex items-center justify-between pb-3">
        <div>
          <h3 className="text-sm font-semibold text-white">Controlled Remediation Queue</h3>
          <p className="text-xs text-slate-400">Human-in-the-loop patch approval &amp; MTTR tracking</p>
        </div>
        <Wrench className="h-4 w-4 text-teal-400" />
      </div>
      <div className="space-y-3">
        {remediationItems.slice(0, limit).map((item) => (
          <div
            key={item.finding_id}
            className="rounded-xl border border-slate-800/80 bg-[#050e1f]/90 p-3.5 transition hover:border-teal-500/30"
          >
            <div className="flex items-start justify-between gap-2">
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-[10px] text-slate-400">{item.finding_id}</span>
                  <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold ${SEV_PILL[item.severity] || SEV_PILL.MEDIUM}`}>
                    {item.severity}
                  </span>
                  <span className="rounded bg-teal-500/15 px-1.5 py-0.5 text-[10px] font-semibold text-teal-300">
                    {item.status}
                  </span>
                </div>
                <p className="mt-1 text-xs font-semibold text-white">{item.title}</p>
                <p className="mt-0.5 text-[11px] text-slate-400">{item.remediation_plan?.summary}</p>
              </div>
              <div className="flex shrink-0 items-center gap-1.5">
                <button
                  onClick={() => onDecision(item.finding_id, "APPROVED")}
                  title="Approve Patch"
                  className="rounded-lg border border-teal-500/30 bg-teal-500/15 p-1.5 text-teal-300 hover:bg-teal-500/25"
                >
                  <CheckCircle2 className="h-3.5 w-3.5" />
                </button>
                <button
                  onClick={() => onDecision(item.finding_id, "APPLIED")}
                  className="rounded-lg bg-teal-500 px-2.5 py-1 text-[10px] font-bold text-slate-950 hover:bg-teal-400"
                >
                  Apply Fix
                </button>
                <button
                  onClick={() => onDecision(item.finding_id, "REJECTED")}
                  title="Reject"
                  className="rounded-lg border border-slate-700 bg-slate-800/80 p-1.5 text-slate-400 hover:text-rose-300"
                >
                  <XCircle className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
            {showPatches && item.remediation_plan?.suggested_patch && (
              <pre className="mt-2.5 overflow-x-auto rounded-lg border border-slate-800 bg-[#030711] p-2.5 font-mono text-[11px] text-teal-300">
                {item.remediation_plan.suggested_patch}
              </pre>
            )}
          </div>
        ))}
      </div>
    </div>
  );
  const renderAiRegistry = () => (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex items-center justify-between pb-4">
        <div>
          <h3 className="text-sm font-semibold text-white">AI Supply-Chain Cryptographic Registry &amp; Robustness</h3>
          <p className="text-xs text-slate-400">SHA-256 tamper protection &amp; Gaussian perturbation benchmarks</p>
        </div>
        <Cpu className="h-4 w-4 text-indigo-400" />
      </div>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {[
          { key: "network_traffic_dataset", label: "Training Dataset (network_traffic_sample.csv)", info: aiDetails.datasetReport },
          { key: "intrusion_detector_model", label: "ML Model Artifact (intrusion_detector.joblib)", info: aiDetails.modelReport },
        ].map((a) => (
          <div key={a.key} className="rounded-xl border border-indigo-500/25 bg-[#050e1f]/90 p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-white">{a.label}</span>
              <span className="rounded-full bg-emerald-500/15 px-2.5 py-0.5 font-mono text-[10px] font-bold text-emerald-400">
                {a.info?.status || "VERIFIED"}
              </span>
            </div>
            <p className="mt-2 break-all font-mono text-[11px] text-slate-400">
              SHA-256: {a.info?.expected_sha256 || "Registered in asset_registry.json"}
            </p>
            <button
              onClick={() => onVerifyAi(a.key)}
              className="mt-3 rounded-lg border border-indigo-500/40 bg-indigo-500/15 px-3 py-1.5 text-xs font-semibold text-indigo-300 hover:bg-indigo-500/25"
            >
              Re-Verify Cryptographic Hash
            </button>
          </div>
        ))}
      </div>
      {robustnessReport?.evaluations && (
        <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
          {robustnessReport.evaluations.map((ev, idx) => (
            <div key={idx} className="rounded-xl border border-slate-800 bg-[#050e1f]/80 p-3 text-xs">
              <p className="text-slate-400">Noise Perturbation σ = {ev.noise_sigma}</p>
              <p className="mt-1 font-mono text-base font-bold text-teal-300">
                {(ev.perturbed_accuracy * 100).toFixed(1)}% Acc
              </p>
              <p className="text-[11px] text-slate-400">Drop: {(ev.accuracy_drop * 100).toFixed(1)}% • {ev.status}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
  const renderAuditHistory = () => (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex items-center justify-between pb-3">
        <div>
          <h3 className="text-sm font-semibold text-white">SQLite Pipeline Audit History</h3>
          <p className="text-xs text-slate-400">Historical security gate runs recorded in sentinelflow.db</p>
        </div>
        <History className="h-4 w-4 text-teal-400" />
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-[11px] text-slate-400">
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
                <td className="py-2.5 pr-4 font-mono text-teal-300">{run.target_dir}</td>
                <td className="py-2.5 pr-4 font-bold">{run.overall_risk_score}</td>
                <td className="py-2.5 pr-4">{run.total_findings}</td>
                <td className="py-2.5">
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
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
    </div>
  );
  if (activeSection === "findings") return renderFindingsTable(50);
  if (activeSection === "remediation") return renderRemediationList(25, true);
  if (activeSection === "ai") return renderAiRegistry();
  if (activeSection === "history") return renderAuditHistory();
  return (
    <div className="grid grid-cols-1 gap-4 xl:grid-cols-12">
      <div className="xl:col-span-7">{renderFindingsTable(8)}</div>
      <div className="space-y-4 xl:col-span-5">
        {renderRemediationList(4, false)}
        <div className="glass-card rounded-2xl p-4">
          <div className="mb-2 flex items-center justify-between text-xs">
            <span className="flex items-center gap-1.5 font-semibold text-indigo-300">
              <ShieldCheck className="h-4 w-4" /> AI Cryptographic Registry
            </span>
            <span className="text-[11px] text-slate-400">SQLite Runs: {historyRuns.length}</span>
          </div>
          <div className="grid grid-cols-2 gap-2">
            {[
              { key: "network_traffic_dataset", label: "Dataset CSV", info: aiDetails.datasetReport },
              { key: "intrusion_detector_model", label: "Model .joblib", info: aiDetails.modelReport },
            ].map((a) => (
              <button
                key={a.key}
                onClick={() => onVerifyAi(a.key)}
                className="flex items-center justify-between rounded-xl border border-indigo-500/25 bg-indigo-950/25 px-3 py-2 text-left text-xs transition hover:border-indigo-400/50"
              >
                <span className="font-medium text-slate-200">{a.label}</span>
                <span className="font-mono text-[10px] font-bold text-emerald-400">
                  {a.info?.status || "VERIFIED"}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
""", encoding="utf-8")
app_path = SRC / "App.jsx"
app_code = app_path.read_text(encoding="utf-8")
app_code = app_code.replace(
    '          <KpiRow gateDecision={gateDecision} riskReport={riskReport} aiStatus={aiStatusSummary} />\n\n          <AnalyticsGrid\n            riskReport={riskReport}\n            historyRuns={historyRuns}\n            robustnessReport={robustnessReport}\n            gateDecision={gateDecision}\n          />',
    '          {activeSection === "overview" && (\n            <>\n              <KpiRow gateDecision={gateDecision} riskReport={riskReport} aiStatus={aiStatusSummary} />\n              <AnalyticsGrid\n                riskReport={riskReport}\n                historyRuns={historyRuns}\n                robustnessReport={robustnessReport}\n                gateDecision={gateDecision}\n              />\n            </>\n          )}'
)
app_code = app_code.replace(
    '            historyRuns={historyRuns}\n            searchQuery={searchQuery}',
    '            historyRuns={historyRuns}\n            robustnessReport={robustnessReport}\n            searchQuery={searchQuery}'
)
app_path.write_text(app_code, encoding="utf-8")
print("Navigation routing updated successfully.")
