import React, { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar";
import TopBar from "./components/TopBar";
import KpiRow from "./components/KpiRow";
import AnalyticsGrid from "./components/AnalyticsGrid";
import BottomWorkspace from "./components/BottomWorkspace";
import { sentinelApi } from "./services/api";
export default function App() {
  const [health, setHealth] = useState(null);
  const [targetDir, setTargetDir] = useState("sample_app");
  const [searchQuery, setSearchQuery] = useState("");
  const [activeSection, setActiveSection] = useState("overview");
  const [isRunning, setIsRunning] = useState(false);
  const [toast, setToast] = useState(null);
  const [riskReport, setRiskReport] = useState(null);
  const [gateDecision, setGateDecision] = useState(null);
  const [remediationItems, setRemediationItems] = useState([]);
  const [historyRuns, setHistoryRuns] = useState([]);
  const [robustnessReport, setRobustnessReport] = useState(null);
  const [aiDetails, setAiDetails] = useState({ datasetReport: null, modelReport: null });
  const showToast = (msg) => {
    setToast(msg);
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
      setRobustnessReport(rob.report);
      setAiDetails({ datasetReport: dsVerify, modelReport: mdlVerify });
      setGateDecision({
        gate_decision: met?.metrics?.ci_cd_gate_effectiveness?.verdict || "BLOCK",
        violation_count: met?.metrics?.ci_cd_gate_effectiveness?.policy_violations_caught || 0,
        overall_risk_score: findings?.overall_risk_score || 0,
        policy_version: "1.0",
      });
    } catch (err) {
      showToast(`API note: ${err.message}`);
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
      showToast(`Pipeline Run #${res.run_id} completed — Gate: ${res.policy_gate.gate_decision}`);
    } catch (err) {
      showToast(err.message);
    } finally {
      setIsRunning(false);
    }
  };
  const handleRemediationDecision = async (findingId, decision) => {
    try {
      await sentinelApi.decideRemediation(findingId, decision);
      const rem = await sentinelApi.getRemediationQueue();
      setRemediationItems(rem.items || []);
      showToast(`Finding ${findingId} marked as ${decision}`);
    } catch (err) {
      showToast(err.message);
    }
  };
  const handleVerifyAi = async (assetName) => {
    try {
      const res = await sentinelApi.verifyAiAsset(assetName);
      setAiDetails((prev) => ({
        ...prev,
        [assetName === "network_traffic_dataset" ? "datasetReport" : "modelReport"]: res,
      }));
      showToast(`${assetName}: ${res.status}`);
    } catch (err) {
      showToast(err.message);
    }
  };
  const aiStatusSummary = {
    dataset: aiDetails.datasetReport?.status || "VERIFIED",
    model: aiDetails.modelReport?.status || "VERIFIED",
    cleanAccuracy: robustnessReport?.clean_accuracy ?? 0.9,
  };
  return (
    <div className="flex min-h-screen text-slate-200">
      <Sidebar
        activeSection={activeSection}
        setActiveSection={setActiveSection}
        gateDecision={gateDecision}
        onRunPipeline={handleRunPipeline}
      />
      {toast && (
        <div className="glass-card fixed right-5 bottom-5 z-50 rounded-xl border-teal-400/40 px-4 py-3 text-xs font-medium text-teal-200">
          {toast}
        </div>
      )}
      <div className="flex-1 overflow-x-hidden">
        <main className="mx-auto max-w-7xl space-y-5 p-6">
          <TopBar
            health={health}
            targetDir={targetDir}
            setTargetDir={setTargetDir}
            searchQuery={searchQuery}
            setSearchQuery={setSearchQuery}
            onRunPipeline={handleRunPipeline}
            isRunning={isRunning}
            violationCount={gateDecision?.violation_count ?? 0}
          />
          <KpiRow gateDecision={gateDecision} riskReport={riskReport} aiStatus={aiStatusSummary} />
          <AnalyticsGrid
            riskReport={riskReport}
            historyRuns={historyRuns}
            robustnessReport={robustnessReport}
            gateDecision={gateDecision}
          />
          <BottomWorkspace
            findings={riskReport?.findings || []}
            remediationItems={remediationItems}
            aiDetails={aiDetails}
            historyRuns={historyRuns}
            robustnessReport={robustnessReport}
            searchQuery={searchQuery}
            activeSection={activeSection}
            onDecision={handleRemediationDecision}
            onVerifyAi={handleVerifyAi}
          />
        </main>
      </div>
    </div>
  );
}
