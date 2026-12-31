import React from "react";
import { Gauge, Layers, ShieldAlert, ShieldCheck, Cpu, ArrowUpRight, ArrowDownRight } from "lucide-react";
export default function KpiRow({ gateDecision, riskReport, aiStatus }) {
  const isBlocked = gateDecision?.gate_decision === "BLOCK";
  const score = riskReport?.overall_risk_score ?? gateDecision?.overall_risk_score ?? 0;
  const total = riskReport?.total_findings ?? 0;
  const crit = riskReport?.severity_breakdown?.CRITICAL ?? 0;
  const high = riskReport?.severity_breakdown?.HIGH ?? 0;
  const cards = [
    {
      label: "Overall Risk Score",
      value: `${score}`,
      subValue: "/ 100",
      delta: score > 70 ? "High Risk" : "Controlled",
      positive: score <= 70,
      note: "Explainable weighted index",
      icon: Gauge,
      iconBg: "bg-teal-500/20 text-teal-300",
    },
    {
      label: "Normalized Findings",
      value: `${total}`,
      subValue: "alerts",
      delta: `${crit} Crit • ${high} High`,
      positive: crit === 0,
      note: "Across 5 security scanners",
      icon: Layers,
      iconBg: "bg-cyan-500/20 text-cyan-300",
    },
    {
      label: "CI/CD Policy Gate",
      value: gateDecision?.gate_decision || "BLOCK",
      subValue: "",
      delta: `${gateDecision?.violation_count ?? 0} Violations`,
      positive: !isBlocked,
      note: "Automated release enforcement",
      icon: isBlocked ? ShieldAlert : ShieldCheck,
      iconBg: isBlocked ? "bg-rose-500/20 text-rose-300" : "bg-emerald-500/20 text-emerald-300",
    },
    {
      label: "AI Supply Chain",
      value: aiStatus?.dataset === "VERIFIED" && aiStatus?.model === "VERIFIED" ? "VERIFIED" : "ALERT",
      subValue: "",
      delta: `${((aiStatus?.cleanAccuracy ?? 0.9) * 100).toFixed(1)}% Acc`,
      positive: true,
      note: "SHA-256 dataset & model lock",
      icon: Cpu,
      iconBg: "bg-indigo-500/20 text-indigo-300",
    },
  ];
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {cards.map((c, idx) => {
        const Icon = c.icon;
        return (
          <div key={idx} className="glass-card rounded-2xl p-5 transition duration-300">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${c.iconBg}`}>
                  <Icon className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-xs font-medium text-slate-400">{c.label}</p>
                  <div className="mt-1 flex items-baseline gap-1.5">
                    <span className="text-2xl font-bold tracking-tight text-white">{c.value}</span>
                    {c.subValue && <span className="text-xs text-slate-400">{c.subValue}</span>}
                  </div>
                </div>
              </div>
            </div>
            <div className="mt-3.5 flex items-center justify-between border-t border-slate-800/70 pt-2.5 text-xs">
              <span className={`flex items-center gap-1 font-semibold ${c.positive ? "text-teal-400" : "text-rose-400"}`}>
                {c.positive ? <ArrowUpRight className="h-3.5 w-3.5" /> : <ArrowDownRight className="h-3.5 w-3.5" />}
                {c.delta}
              </span>
              <span className="text-[11px] text-slate-400">{c.note}</span>
            </div>
          </div>
        );
      })}
    </div>
  );
}
