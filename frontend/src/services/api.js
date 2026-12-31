const API_BASE = "/api";
async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok && res.status !== 409) {
    throw new Error(data.error || `API request failed (${res.status})`);
  }
  return data;
}
export const sentinelApi = {
  getHealth: () => request("/health"),
  runFullPipeline: (targetDir = "sample_app") =>
    request("/pipeline/run", { method: "POST", body: JSON.stringify({ target_dir: targetDir }) }),
  getPipelineHistory: () => request("/pipeline/history"),
  getEvaluationMetrics: () => request("/metrics/evaluation"),
  getScoredFindings: () => request("/risk/findings"),
  getRemediationQueue: () => request("/remediation"),
  decideRemediation: (findingId, decision, reviewer = "security-lead") =>
    request(`/remediation/${findingId}/decision`, {
      method: "POST",
      body: JSON.stringify({ decision, reviewer }),
    }),
  verifyAiAsset: (assetName) =>
    request("/ai/verify", { method: "POST", body: JSON.stringify({ asset_name: assetName }) }),
  runAiRobustness: () =>
    request("/ai/robustness", { method: "POST", body: JSON.stringify({}) }),
};
