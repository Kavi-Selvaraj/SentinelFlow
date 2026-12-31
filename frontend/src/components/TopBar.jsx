import React from "react";
import { Search, Bell, Play, RefreshCw, Calendar } from "lucide-react";
export default function TopBar({
  health,
  targetDir,
  setTargetDir,
  searchQuery,
  setSearchQuery,
  onRunPipeline,
  isRunning,
  violationCount,
}) {
  const isHealthy = health?.status === "healthy";
  const todayStr = new Date().toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
  return (
    <div className="space-y-4">
      {/* Top Search & Profile/Action Strip */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-teal-500/10 pb-4">
        <div className="relative w-full max-w-md">
          <Search className="pointer-events-none absolute top-2.5 left-3.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search vulnerabilities, CVE IDs, files, or rules..."
            className="w-full rounded-xl border border-teal-500/15 bg-[#071124]/90 py-2 pr-12 pl-10 text-xs text-slate-200 placeholder-slate-500 focus:border-teal-400/50 focus:outline-none"
          />
          <span className="absolute top-2 right-3 rounded border border-slate-700 bg-slate-800/80 px-1.5 py-0.5 font-mono text-[10px] text-slate-400">
            ⌘K
          </span>
        </div>
        <div className="flex items-center gap-3">
          <div className="relative flex h-9 w-9 items-center justify-center rounded-xl border border-teal-500/15 bg-[#071124]/90 text-slate-300">
            <Bell className="h-4 w-4" />
            {violationCount > 0 && (
              <span className="absolute -top-1 -right-1 flex h-4 w-4 items-center justify-center rounded-full bg-rose-500 text-[10px] font-bold text-white">
                {violationCount}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2.5 rounded-xl border border-teal-500/15 bg-[#071124]/90 px-3 py-1.5">
            <div className="flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-tr from-teal-500 to-indigo-500 text-xs font-bold text-white">
              SF
            </div>
            <div className="text-left">
              <p className="text-xs font-semibold text-white">SecOps Admin</p>
              <p className={`text-[10px] font-medium ${isHealthy ? "text-teal-400" : "text-rose-400"}`}>
                {isHealthy ? "● API Connected" : "● Offline"}
              </p>
            </div>
          </div>
        </div>
      </div>
      {/* Greeting & Controls Header (Matches Reference Title Row) */}
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-medium text-teal-400">Continuous DevSecOps &amp; MLOps Telemetry</p>
          <h2 className="mt-0.5 text-2xl font-bold tracking-tight text-white">Security Dashboard</h2>
          <p className="mt-0.5 text-xs text-slate-400">
            Scan. Prioritize. Remediate. Complete pipeline security posture.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="flex items-center gap-2 rounded-xl border border-teal-500/15 bg-[#071124]/90 px-3 py-2 text-xs text-slate-300">
            <Calendar className="h-3.5 w-3.5 text-teal-400" />
            <span>{todayStr}</span>
          </div>
          <input
            type="text"
            value={targetDir}
            onChange={(e) => setTargetDir(e.target.value)}
            className="w-36 rounded-xl border border-teal-500/20 bg-[#071124]/90 px-3 py-2 font-mono text-xs text-teal-300 focus:border-teal-400 focus:outline-none"
          />
          <button
            onClick={onRunPipeline}
            disabled={isRunning}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-teal-500 via-cyan-500 to-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-lg shadow-teal-500/25 transition hover:brightness-110 disabled:opacity-60"
          >
            {isRunning ? (
              <>
                <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                Running Scan...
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
    </div>
  );
}
