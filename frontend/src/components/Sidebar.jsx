import React from "react";
import {
  LayoutDashboard,
  ShieldAlert,
  Wrench,
  Cpu,
  History,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
const NAV_ITEMS = [
  { id: "overview", label: "Dashboard", icon: LayoutDashboard },
  { id: "findings", label: "Vulnerabilities", icon: ShieldAlert },
  { id: "remediation", label: "Remediation", icon: Wrench },
  { id: "ai", label: "AI Integrity", icon: Cpu },
  { id: "history", label: "Audit Runs", icon: History },
];
export default function Sidebar({ activeSection, setActiveSection, gateDecision, onRunPipeline }) {
  const isBlocked = gateDecision?.gate_decision === "BLOCK";
  return (
    <aside className="hidden w-60 shrink-0 flex-col justify-between border-r border-teal-500/15 bg-[#040c1b]/85 p-4 backdrop-blur-xl lg:flex">
      <div>
        {/* Brand Header */}
        <div className="flex items-center gap-3 px-2 py-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-teal-400 to-indigo-600 shadow-lg shadow-teal-500/25">
            <ShieldCheck className="h-5 w-5 text-white" />
          </div>
          <div>
            <span className="text-base font-bold tracking-tight text-white">SentinelFlow</span>
            <p className="text-[10px] font-medium tracking-wider text-teal-400 uppercase">SecOps Intelligence</p>
          </div>
        </div>
        {/* Navigation Links */}
        <nav className="mt-6 space-y-1.5">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activeSection === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveSection(item.id)}
                className={`flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-xs font-medium transition ${
                  active
                    ? "bg-gradient-to-r from-teal-500/20 to-indigo-500/10 text-teal-300 ring-1 ring-teal-400/30 shadow-inner"
                    : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
                }`}
              >
                <Icon className={`h-4 w-4 ${active ? "text-teal-300" : "text-slate-400"}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>
      {/* Bottom Glass Status Card (Inspired by Reference Sidebar Card) */}
      <div className="glass-card rounded-2xl p-4">
        <div className="flex items-center gap-2 text-xs font-semibold text-white">
          <Sparkles className="h-4 w-4 text-teal-400" />
          <span>Policy Gate v{gateDecision?.policy_version || "1.0"}</span>
        </div>
        <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">
          {isBlocked
            ? `${gateDecision?.violation_count || 0} active violations blocking production release.`
            : "All DevSecOps & MLOps checks within safe thresholds."}
        </p>
        <button
          onClick={onRunPipeline}
          className="mt-3 w-full rounded-xl bg-gradient-to-r from-teal-500 to-cyan-500 py-2 text-xs font-semibold text-slate-950 shadow-lg shadow-teal-500/20 transition hover:from-teal-400 hover:to-cyan-400"
        >
          Re-Scan Target →
        </button>
      </div>
    </aside>
  );
}
