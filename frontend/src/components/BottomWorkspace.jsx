import React, { useState } from "react";
import { CheckCircle2, XCircle, Info, ShieldCheck, Wrench } from "lucide-react";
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
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-12">
        {/* LEFT TABLE: Prioritized Findings (Mirrors Reference Invoices Table) */}
        <div className="glass-card rounded-2xl p-5 xl:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-3">
            <div>
              <h3 className="text-sm font-semibold text-white">Prioritized Security Findings</h3>
              <p className="text-xs text-slate-400">Click any finding row to inspect explainable risk math</p>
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
                  <th className="py-2.5 pr-3">Severity</th>
                  <th className="py-2.5 text-right">Risk</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filteredFindings.slice(0, 10).map((f) => {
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
                        <td className="py-3 pr-3">
                          <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold ${SEV_PILL[f.severity] || SEV_PILL.MEDIUM}`}>
                            {f.severity}
                          </span>
                        </td>
                        <td className="py-3 text-right font-mono font-bold text-indigo-300">{f.risk_score}</td>
                      </tr>
                      {isOpen && f.score_explanation && (
                        <tr className="bg-[#050e1f]">
                          <td colSpan={5} className="p-3 text-xs text-slate-300">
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
        {/* RIGHT FEED: Human-Approved Remediation & AI Integrity (Mirrors Financial Activity Feed) */}
        <div className="glass-card rounded-2xl p-5 xl:col-span-5">
          <div className="flex items-center justify-between pb-3">
            <div>
              <h3 className="text-sm font-semibold text-white">Remediation &amp; AI Integrity Queue</h3>
              <p className="text-xs text-slate-400">Human-in-the-loop patch approval &amp; SHA-256 verification</p>
            </div>
            <Wrench className="h-4 w-4 text-teal-400" />
          </div>
          <div className="space-y-2.5">
            {remediationItems.slice(0, 5).map((item) => (
              <div
                key={item.finding_id}
                className="rounded-xl border border-slate-800/80 bg-[#050e1f]/90 p-3 transition hover:border-teal-500/30"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-[10px] text-slate-400">{item.finding_id}</span>
                      <span className="rounded bg-teal-500/15 px-1.5 py-0.5 text-[10px] font-semibold text-teal-300">
                        {item.status}
                      </span>
                    </div>
                    <p className="mt-1 truncate text-xs font-semibold text-white">{item.title}</p>
                    <p className="mt-0.5 truncate text-[11px] text-slate-400">{item.remediation_plan?.summary}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-1">
                    <button
                      onClick={() => onDecision(item.finding_id, "APPROVED")}
                      title="Approve Patch"
                      className="rounded-lg border border-teal-500/30 bg-teal-500/15 p-1.5 text-teal-300 hover:bg-teal-500/25"
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                    </button>
                    <button
                      onClick={() => onDecision(item.finding_id, "APPLIED")}
                      className="rounded-lg bg-teal-500 px-2 py-1 text-[10px] font-bold text-slate-950 hover:bg-teal-400"
                    >
                      Apply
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
              </div>
            ))}
          </div>
          {/* Compact AI Asset SHA-256 Registry Strip */}
          <div className="mt-4 border-t border-slate-800/80 pt-3">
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
    </div>
  );
}
