import json
import yaml
from datetime import datetime, timezone
from app.config.settings import BASE_DIR
from app.security.risk_engine import evaluate_all_risks
POLICY_PATH = BASE_DIR / "policies" / "security_policy.yaml"
ROBUSTNESS_PATH = BASE_DIR / "ai_assets" / "integrity_reports" / "robustness_report.json"
GATE_DECISION_PATH = BASE_DIR / "reports" / "normalized" / "policy_gate_decision.json"
def load_security_policy() -> dict:
    """Safely parse YAML security gate policy."""
    if not POLICY_PATH.exists():
        raise FileNotFoundError(f"Security policy file missing: {POLICY_PATH}")
    return yaml.safe_load(POLICY_PATH.read_text(encoding="utf-8")) or {}
def evaluate_security_gate() -> dict:
    """Evaluate normalized risks and AI checks against security_policy.yaml."""
    policy = load_security_policy()
    thresholds = policy.get("thresholds", {})
    controls = policy.get("mandatory_controls", {})
    risk_report = evaluate_all_risks()
    findings = risk_report.get("findings", [])
    sev_counts = risk_report.get("severity_breakdown", {})
    overall_score = risk_report.get("overall_risk_score", 0.0)
    violations = []
    # Rule 1: Critical findings threshold
    max_crit = thresholds.get("max_critical_findings", 0)
    if sev_counts.get("CRITICAL", 0) > max_crit:
        violations.append({
            "rule": "thresholds.max_critical_findings",
            "expected": f"<= {max_crit}",
            "actual": sev_counts.get("CRITICAL", 0),
            "message": f"Found {sev_counts.get('CRITICAL', 0)} CRITICAL findings (max allowed: {max_crit})."
        })
    # Rule 2: High findings threshold
    max_high = thresholds.get("max_high_findings", 2)
    if sev_counts.get("HIGH", 0) > max_high:
        violations.append({
            "rule": "thresholds.max_high_findings",
            "expected": f"<= {max_high}",
            "actual": sev_counts.get("HIGH", 0),
            "message": f"Found {sev_counts.get('HIGH', 0)} HIGH findings (max allowed: {max_high})."
        })
    # Rule 3: Overall risk score threshold
    max_score = thresholds.get("max_risk_score", 70.0)
    if overall_score > max_score:
        violations.append({
            "rule": "thresholds.max_risk_score",
            "expected": f"<= {max_score}",
            "actual": overall_score,
            "message": f"Overall risk score {overall_score} exceeds threshold {max_score}."
        })
    # Rule 4: Mandatory control - Exposed secrets
    if controls.get("block_on_exposed_secrets", True):
        secret_count = sum(1 for f in findings if f.get("category") == "SECRETS")
        if secret_count > 0:
            violations.append({
                "rule": "mandatory_controls.block_on_exposed_secrets",
                "expected": 0,
                "actual": secret_count,
                "message": f"Exposed secrets detected ({secret_count} secret finding(s))."
            })
    # Rule 5: Mandatory control - AI Asset Tampering
    if controls.get("block_on_ai_asset_tampering", True):
        ai_tamper = sum(1 for f in findings if f.get("category") == "AI_INTEGRITY")
        if ai_tamper > 0:
            violations.append({
                "rule": "mandatory_controls.block_on_ai_asset_tampering",
                "expected": 0,
                "actual": ai_tamper,
                "message": "AI dataset or model integrity violation detected."
            })
    # Rule 6: Minimum model robustness check (if report exists)
    min_robust_acc = controls.get("minimum_model_robustness_accuracy", 0.70)
    if ROBUSTNESS_PATH.exists():
        rob_data = json.loads(ROBUSTNESS_PATH.read_text(encoding="utf-8"))
        for eval_item in rob_data.get("evaluations", []):
            if eval_item.get("perturbed_accuracy", 1.0) < min_robust_acc:
                violations.append({
                    "rule": "mandatory_controls.minimum_model_robustness_accuracy",
                    "expected": f">= {min_robust_acc}",
                    "actual": eval_item.get("perturbed_accuracy"),
                    "message": f"Model accuracy dropped to {eval_item.get('perturbed_accuracy')} under noise sigma={eval_item.get('noise_sigma')}."
                })
    gate_status = "BLOCK" if violations else "PASS"
    decision = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_version": policy.get("policy_version", "1.0"),
        "gate_decision": gate_status,
        "overall_risk_score": overall_score,
        "total_findings": risk_report.get("total_findings", 0),
        "severity_breakdown": sev_counts,
        "violation_count": len(violations),
        "violations": violations
    }
    GATE_DECISION_PATH.parent.mkdir(parents=True, exist_ok=True)
    GATE_DECISION_PATH.write_text(json.dumps(decision, indent=2), encoding="utf-8")
    return decision
