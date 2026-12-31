import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from app.config.settings import BASE_DIR
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
from scanners.containers.trivy_runner import run_trivy_config_scan
from scanners.infrastructure.checkov_runner import run_checkov_scan
def execute_infra_security_suite(target_dir: str = "sample_app") -> dict:
    """Run Trivy config and Checkov IaC scans on target_dir and save combined summary."""
    resolved_target = (BASE_DIR / target_dir).resolve()
    raw_reports_dir = BASE_DIR / "reports" / "raw"
    raw_reports_dir.mkdir(parents=True, exist_ok=True)
    trivy_res = run_trivy_config_scan(
        target_path=str(resolved_target),
        output_file=str(raw_reports_dir / "trivy_report.json")
    )
    checkov_res = run_checkov_scan(
        target_path=str(resolved_target),
        output_file=str(raw_reports_dir / "checkov_report.json")
    )
    summary = {
        "scan_suite": "container_and_infrastructure_security",
        "target": str(resolved_target),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "counts": {
            "containers_trivy": trivy_res["total_findings"],
            "infrastructure_checkov": checkov_res["total_findings"],
            "total": trivy_res["total_findings"] + checkov_res["total_findings"]
        },
        "reports": {
            "trivy": "reports/raw/trivy_report.json",
            "checkov": "reports/raw/checkov_report.json"
        }
    }
    summary_path = raw_reports_dir / "infra_security_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
