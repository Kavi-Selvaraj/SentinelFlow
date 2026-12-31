import React from "react";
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
