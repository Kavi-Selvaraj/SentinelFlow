import React, { useEffect, useState } from "react";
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
