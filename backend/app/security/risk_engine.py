import json
from datetime import datetime, timezone
from app.config.settings import BASE_DIR
from app.security.normalizer import normalize_all_findings
SCORED_REPORT_PATH = BASE_DIR / "reports" / "normalized" / "scored_findings.json"
SEVERITY_BASE = {
    "CRITICAL": 45.0,
    "HIGH": 32.0,
    "MEDIUM": 18.0,
    "LOW": 8.0
}
CATEGORY_MULTIPLIER = {
    "AI_INTEGRITY": 2.1,       # Tampered ML dataset/model compromises entire AI pipeline
    "SECRETS": 2.0,            # Exposed credentials grant immediate unauthorized access
    "SAST": 1.75,              # Direct code execution / injection paths
    "CONTAINER_CONFIG": 1.45,  # Privilege escalation / container breakout surface
    "INFRASTRUCTURE_IAC": 1.35,
    "DEPENDENCIES": 1.25
}
def score_single_finding(finding: dict) -> dict:
    """Calculate an explainable 0-100 risk score with explicit factor attribution."""
    severity = finding.get("severity", "MEDIUM").upper()
    category = finding.get("category", "SAST").upper()
    base_score = SEVERITY_BASE.get(severity, 18.0)
    cat_mult = CATEGORY_MULTIPLIER.get(category, 1.2)
    # Exploitability boost if vulnerability is directly in executable code, secrets, or container runtime
    exploitability_bonus = 12.0 if category in {"SECRETS", "SAST", "AI_INTEGRITY"} else 5.0
    raw_score = (base_score * cat_mult) + exploitability_bonus
    final_score = round(min(100.0, max(0.0, raw_score)), 2)
    if final_score >= 85.0:
        priority = "P1 - IMMEDIATE"
    elif final_score >= 60.0:
        priority = "P2 - HIGH"
    elif final_score >= 35.0:
        priority = "P3 - MEDIUM"
    else:
        priority = "P4 - LOW"
    enriched = dict(finding)
    enriched["risk_score"] = final_score
    enriched["priority_tier"] = priority
    enriched["score_explanation"] = {
        "formula": "min(100, (base_severity * category_multiplier) + exploitability_bonus)",
        "base_severity_points": base_score,
        "category_multiplier": cat_mult,
        "exploitability_bonus": exploitability_bonus,
        "rationale": f"{severity} {category} finding weighted at {cat_mult}x with +{exploitability_bonus} exploitability impact."
    }
    return enriched
def evaluate_all_risks() -> dict:
    """Normalize all findings, compute explainable risk scores, and rank highest risk first."""
    norm_bundle = normalize_all_findings()
    scored_items = [score_single_finding(f) for f in norm_bundle.get("findings", [])]
    # Sort descending by risk_score so critical threats appear at the top
    scored_items.sort(key=lambda x: x["risk_score"], reverse=True)
    severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for item in scored_items:
        sev = item.get("severity", "MEDIUM")
        severity_counts[sev] = severity_counts.get(sev, 0) + 1
    # Overall pipeline risk score = weighted blend of peak risk (60%) and top-5 average risk (40%)
    if scored_items:
        peak_score = scored_items[0]["risk_score"]
        top5 = [x["risk_score"] for x in scored_items[:5]]
        top5_avg = sum(top5) / len(top5)
        overall_risk_score = round((0.6 * peak_score) + (0.4 * top5_avg), 2)
    else:
        overall_risk_score = 0.0
    report = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "overall_risk_score": overall_risk_score,
        "total_findings": len(scored_items),
        "severity_breakdown": severity_counts,
        "findings": scored_items
    }
    SCORED_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SCORED_REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
