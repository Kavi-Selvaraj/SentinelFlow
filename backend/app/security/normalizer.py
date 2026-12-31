import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from app.config.settings import BASE_DIR
RAW_DIR = BASE_DIR / "reports" / "raw"
AI_REPORTS_DIR = BASE_DIR / "ai_assets" / "integrity_reports"
NORMALIZED_PATH = BASE_DIR / "reports" / "normalized" / "normalized_findings.json"
def _make_id(tool: str, rule_id: str, location: str, extra: str = "") -> str:
    """Generate a deterministic short finding ID for deduplication and tracking."""
    seed = f"{tool}|{rule_id}|{location}|{extra}".encode("utf-8")
    return f"SF-{hashlib.sha256(seed).hexdigest()[:10].upper()}"
def _map_semgrep_severity(raw_sev: str) -> str:
    mapping = {"ERROR": "HIGH", "WARNING": "MEDIUM", "INFO": "LOW"}
    return mapping.get(str(raw_sev).upper(), "MEDIUM")
def normalize_all_findings() -> dict:
    """Aggregate and normalize findings across SAST, Secrets, Dependencies, Infra, and AI Integrity."""
    normalized = []
    # 1. Semgrep (SAST)
    semgrep_file = RAW_DIR / "semgrep_report.json"
    if semgrep_file.exists():
        data = json.loads(semgrep_file.read_text(encoding="utf-8"))
        for item in data.get("findings", []):
            rule_id = item.get("check_id", "semgrep-rule")
            path = item.get("path", "unknown")
            line = item.get("start", {}).get("line", 0)
            extra = item.get("extra", {})
            sev = _map_semgrep_severity(extra.get("severity", "WARNING"))
            if "secret" in rule_id.lower() or "injection" in rule_id.lower():
                sev = "CRITICAL"
            normalized.append({
                "finding_id": _make_id("semgrep", rule_id, path, str(line)),
                "source_tool": "semgrep",
                "category": "SAST",
                "rule_id": rule_id,
                "title": extra.get("message", rule_id)[:140],
                "severity": sev,
                "file_path": path,
                "line": line,
                "fix_hint": extra.get("metadata", {}).get("fix", "Sanitize untrusted inputs or use safe APIs.")
            })
    # 2. Gitleaks (Secrets)
    gitleaks_file = RAW_DIR / "gitleaks_report.json"
    if gitleaks_file.exists():
        data = json.loads(gitleaks_file.read_text(encoding="utf-8"))
        for item in data.get("findings", []):
            rule_id = item.get("RuleID", "exposed-secret")
            path = item.get("File", "unknown")
            line = item.get("StartLine", 0)
            normalized.append({
                "finding_id": _make_id("gitleaks", rule_id, path, str(line)),
                "source_tool": "gitleaks",
                "category": "SECRETS",
                "rule_id": rule_id,
                "title": f"Exposed secret detected ({item.get('Description', rule_id)})",
                "severity": "CRITICAL",
                "file_path": path,
                "line": line,
                "fix_hint": "Revoke credential immediately and load via environment variables (.env)."
            })
    # 3. pip-audit (Dependencies)
    pip_file = RAW_DIR / "pip_audit_report.json"
    if pip_file.exists():
        data = json.loads(pip_file.read_text(encoding="utf-8"))
        for item in data.get("findings", []):
            vuln_id = item.get("vuln_id", "CVE-UNKNOWN")
            pkg = item.get("package", "unknown")
            ver = item.get("installed_version", "")
            fixes = item.get("fix_versions", [])
            sev = "HIGH" if fixes else "MEDIUM"
            normalized.append({
                "finding_id": _make_id("pip-audit", vuln_id, pkg, ver),
                "source_tool": "pip-audit",
                "category": "DEPENDENCIES",
                "rule_id": vuln_id,
                "title": f"Vulnerable dependency {pkg}=={ver} ({vuln_id})",
                "severity": sev,
                "file_path": "sample_app/requirements.txt",
                "line": 0,
                "fix_hint": f"Upgrade {pkg} to version {', '.join(fixes)}" if fixes else f"Review advisory {vuln_id} for {pkg}."
            })
    # 4. Trivy (Container Config)
    trivy_file = RAW_DIR / "trivy_report.json"
    if trivy_file.exists():
        data = json.loads(trivy_file.read_text(encoding="utf-8"))
        for item in data.get("findings", []):
            rule_id = item.get("rule_id", "TRIVY-MISCONFIG")
            path = item.get("file", "Dockerfile")
            normalized.append({
                "finding_id": _make_id("trivy", rule_id, path),
                "source_tool": "trivy",
                "category": "CONTAINER_CONFIG",
                "rule_id": rule_id,
                "title": item.get("title", rule_id),
                "severity": str(item.get("severity", "MEDIUM")).upper(),
                "file_path": path,
                "line": 0,
                "fix_hint": item.get("resolution", "Harden container configuration per CIS Docker Benchmark.")
            })
    # 5. Checkov (Infrastructure IaC)
    checkov_file = RAW_DIR / "checkov_report.json"
    if checkov_file.exists():
        data = json.loads(checkov_file.read_text(encoding="utf-8"))
        for item in data.get("findings", []):
            chk_id = item.get("check_id", "CKV_UNKNOWN")
            path = item.get("file_path", "unknown")
            lines = item.get("file_line_range", [0])
            line = lines[0] if lines else 0
            sev = "HIGH" if any(k in chk_id for k in ("DOCKER_3", "40", "16", "28")) else "MEDIUM"
            normalized.append({
                "finding_id": _make_id("checkov", chk_id, path, str(line)),
                "source_tool": "checkov",
                "category": "INFRASTRUCTURE_IAC",
                "rule_id": chk_id,
                "title": item.get("check_name", chk_id),
                "severity": sev,
                "file_path": path,
                "line": line,
                "fix_hint": f"Remediate IaC check {chk_id} ({item.get('guideline', 'Follow CIS benchmark')})."
            })
    # 6. AI Asset Integrity Reports (Tampered or Missing Assets)
    if AI_REPORTS_DIR.exists():
        for report_file in AI_REPORTS_DIR.glob("*_integrity.json"):
            data = json.loads(report_file.read_text(encoding="utf-8"))
            if not data.get("integrity_passed", True) and not data.get("asset_name", "").startswith("temp_"):
                asset_name = data.get("asset_name", "unknown_asset")
                normalized.append({
                    "finding_id": _make_id("ai-integrity", "SHA256_MISMATCH", asset_name),
                    "source_tool": "ai-integrity-guard",
                    "category": "AI_INTEGRITY",
                    "rule_id": "AI-SHA256-001",
                    "title": f"AI asset integrity violation: {asset_name} ({data.get('status')})",
                    "severity": "CRITICAL",
                    "file_path": data.get("relative_path", asset_name),
                    "line": 0,
                    "fix_hint": "Restore verified dataset/model artifact from trusted registry backup and block deployment."
                })
    output = {
        "normalized_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_normalized_findings": len(normalized),
        "findings": normalized
    }
    NORMALIZED_PATH.parent.mkdir(parents=True, exist_ok=True)
    NORMALIZED_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output
