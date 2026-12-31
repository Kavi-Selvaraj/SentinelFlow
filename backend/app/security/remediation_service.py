import json
from datetime import datetime, timezone
from app.config.settings import BASE_DIR
from app.security.policy_engine import evaluate_security_gate, load_security_policy
SCORED_REPORT_PATH = BASE_DIR / "reports" / "normalized" / "scored_findings.json"
REMEDIATION_QUEUE_PATH = BASE_DIR / "reports" / "normalized" / "remediation_queue.json"
def _generate_recommendation(finding: dict) -> dict:
    """Produce structured remediation guidance and concrete patch advice per finding category."""
    cat = finding.get("category", "SAST").upper()
    rule_id = finding.get("rule_id", "")
    fix_hint = finding.get("fix_hint", "")
    if cat == "SECRETS":
        action_type = "SECRET_ROTATION_AND_ENV_MIGRATION"
        patch_example = (
            "# Replace hardcoded secret with environment lookup:\n"
            "import os\n"
            "API_KEY = os.environ.get('API_KEY', '')"
        )
    elif cat == "SAST":
        action_type = "SECURE_CODE_REFACTOR"
        if "subprocess" in rule_id.lower():
            patch_example = (
                "# Avoid shell=True; pass argument list and validate input:\n"
                "subprocess.run(['ping', '-n', '1', validated_host], shell=False, check=True)"
            )
        elif "md5" in rule_id.lower():
            patch_example = (
                "# Replace MD5 with strong salted password hashing:\n"
                "import hashlib, os\n"
                "hashlib.scrypt(password.encode(), salt=os.urandom(16), n=16384, r=8, p=1)"
            )
        else:
            patch_example = "# Use parameterized SQL queries:\ncursor.execute('SELECT * FROM users WHERE username = ?', (username,))"
    elif cat == "DEPENDENCIES":
        action_type = "DEPENDENCY_VERSION_UPGRADE"
        patch_example = f"# Update package constraint in requirements.txt:\n# {fix_hint}"
    elif cat in {"CONTAINER_CONFIG", "INFRASTRUCTURE_IAC"}:
        action_type = "INFRASTRUCTURE_HARDENING"
        patch_example = (
            "# Harden Dockerfile / Compose:\n"
            "FROM python:3.12-slim\n"
            "RUN useradd -m appuser\n"
            "USER appuser"
        )
    elif cat == "AI_INTEGRITY":
        action_type = "AI_ARTIFACT_ROLLBACK"
        patch_example = "# Restore verified artifact matching asset_registry.json SHA-256 baseline."
    else:
        action_type = "MANUAL_SECURITY_REVIEW"
        patch_example = f"# {fix_hint}"
    return {
        "action_type": action_type,
        "summary": fix_hint,
        "suggested_patch": patch_example,
        "automated_safe": cat in {"DEPENDENCIES", "INFRASTRUCTURE_IAC"}
    }
def _load_queue() -> dict:
    if REMEDIATION_QUEUE_PATH.exists():
        raw = REMEDIATION_QUEUE_PATH.read_text(encoding="utf-8").strip()
        if raw:
            return json.loads(raw)
    return {"items": {}}
def _save_queue(queue_data: dict) -> None:
    REMEDIATION_QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    REMEDIATION_QUEUE_PATH.write_text(json.dumps(queue_data, indent=2), encoding="utf-8")
def sync_remediation_queue() -> dict:
    """Populate remediation recommendations for all current scored findings."""
    if not SCORED_REPORT_PATH.exists():
        evaluate_security_gate()
    scored_data = json.loads(SCORED_REPORT_PATH.read_text(encoding="utf-8"))
    policy = load_security_policy()
    require_approval = policy.get("remediation", {}).get("require_human_approval_for_auto_fix", True)
    queue = _load_queue()
    now_iso = datetime.now(timezone.utc).isoformat()
    for finding in scored_data.get("findings", []):
        fid = finding["finding_id"]
        if fid not in queue["items"]:
            queue["items"][fid] = {
                "finding_id": fid,
                "title": finding["title"],
                "category": finding["category"],
                "severity": finding["severity"],
                "risk_score": finding["risk_score"],
                "priority_tier": finding["priority_tier"],
                "file_path": finding["file_path"],
                "requires_human_approval": require_approval,
                "status": "PENDING_APPROVAL",
                "created_at_utc": now_iso,
                "updated_at_utc": now_iso,
                "approved_by": None,
                "remediation_plan": _generate_recommendation(finding)
            }
    _save_queue(queue)
    items_list = sorted(queue["items"].values(), key=lambda x: x["risk_score"], reverse=True)
    return {
        "total_items": len(items_list),
        "pending_approval": sum(1 for i in items_list if i["status"] == "PENDING_APPROVAL"),
        "approved_or_applied": sum(1 for i in items_list if i["status"] in {"APPROVED", "APPLIED"}),
        "items": items_list
    }
def decide_remediation(finding_id: str, decision: str, reviewer: str = "security-lead") -> dict:
    """Approve, apply, or reject a queued remediation item with audit trail."""
    decision_upper = decision.strip().upper()
    if decision_upper not in {"APPROVED", "APPLIED", "REJECTED"}:
        raise ValueError("Decision must be APPROVED, APPLIED, or REJECTED")
    queue = _load_queue()
    if finding_id not in queue["items"]:
        raise KeyError(f"Finding ID '{finding_id}' not found in remediation queue.")
    item = queue["items"][finding_id]
    now_dt = datetime.now(timezone.utc)
    item["status"] = decision_upper
    item["approved_by"] = reviewer
    item["updated_at_utc"] = now_dt.isoformat()
    # Calculate time-to-remediation in seconds when marked APPLIED
    if decision_upper == "APPLIED":
        created_dt = datetime.fromisoformat(item["created_at_utc"])
        item["remediation_duration_sec"] = round((now_dt - created_dt).total_seconds(), 3)
    _save_queue(queue)
    return item
