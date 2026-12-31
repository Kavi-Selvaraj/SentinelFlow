import React, { useState } from "react";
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
