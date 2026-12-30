import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from app.config.settings import BASE_DIR
# Ensure project root is on sys.path so scanners/ package is importable
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
from scanners.sast.semgrep_runner import run_semgrep_scan
from scanners.secrets.gitleaks_runner import run_gitleaks_scan
from scanners.dependencies.pip_audit_runner import run_pip_audit_scan
def execute_code_security_suite(target_dir: str = "sample_app") -> dict:
    """Run SAST, Secrets, and Dependency scans on target_dir and save combined summary."""
    resolved_target = (BASE_DIR / target_dir).resolve()
    raw_reports_dir = BASE_DIR / "reports" / "raw"
    raw_reports_dir.mkdir(parents=True, exist_ok=True)
    semgrep_res = run_semgrep_scan(
        target_path=str(resolved_target),
        output_file=str(raw_reports_dir / "semgrep_report.json")
    )
    gitleaks_res = run_gitleaks_scan(
        target_path=str(resolved_target),
        output_file=str(raw_reports_dir / "gitleaks_report.json")
    )
    req_file = resolved_target / "requirements.txt"
    if req_file.exists():
        pip_audit_res = run_pip_audit_scan(
            requirements_path=str(req_file),
            output_file=str(raw_reports_dir / "pip_audit_report.json")
        )
    else:
        pip_audit_res = {
            "scanner": "pip-audit",
            "category": "DEPENDENCIES",
            "target": str(req_file),
            "total_findings": 0,
            "findings": []
        }
    summary = {
        "scan_suite": "source_code_security",
        "target": str(resolved_target),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "counts": {
            "sast_semgrep": semgrep_res["total_findings"],
            "secrets_gitleaks": gitleaks_res["total_findings"],
            "dependencies_pip_audit": pip_audit_res["total_findings"],
            "total": (
                semgrep_res["total_findings"]
                + gitleaks_res["total_findings"]
                + pip_audit_res["total_findings"]
            )
        },
        "reports": {
            "semgrep": "reports/raw/semgrep_report.json",
            "gitleaks": "reports/raw/gitleaks_report.json",
            "pip_audit": "reports/raw/pip_audit_report.json"
        }
    }
    summary_path = raw_reports_dir / "code_security_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
