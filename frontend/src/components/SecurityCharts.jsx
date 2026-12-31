import React from "react";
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
