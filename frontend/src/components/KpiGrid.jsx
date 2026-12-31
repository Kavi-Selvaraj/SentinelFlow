import React from "react";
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
