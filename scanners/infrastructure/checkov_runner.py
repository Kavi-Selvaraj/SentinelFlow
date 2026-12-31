import json
import subprocess
import sys
from pathlib import Path
def run_checkov_scan(target_path: str, output_file: str = "reports/raw/checkov_report.json") -> dict:
    """Execute Checkov IaC & Dockerfile scan and save structured JSON findings."""
    target = Path(target_path).resolve()
    out_path = Path(output_file).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        raise FileNotFoundError(f"Scan target does not exist: {target}")
    checkov_bin = Path(sys.executable).parent / ("checkov.cmd" if sys.platform == "win32" else "checkov")
    if not checkov_bin.exists():
        checkov_bin = Path(sys.executable).parent / "checkov.exe"
    cmd = [
        str(checkov_bin),
        "-d", str(target),
        "--framework", "dockerfile", "yaml",
        "-o", "json",
        "--quiet",
        "--soft-fail"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    failed_checks = []
    if result.stdout.strip():
        try:
            parsed = json.loads(result.stdout)
            # Checkov returns a list when multiple frameworks run, or a dict for a single framework
            blocks = parsed if isinstance(parsed, list) else [parsed]
            for block in blocks:
                check_type = block.get("check_type", "iac")
                results_obj = block.get("results", {})
                for chk in results_obj.get("failed_checks", []):
                    failed_checks.append({
                        "framework": check_type,
                        "check_id": chk.get("check_id"),
                        "check_name": chk.get("check_name"),
                        "file_path": chk.get("file_path"),
                        "file_line_range": chk.get("file_line_range", []),
                        "guideline": chk.get("guideline", "")
                    })
        except json.JSONDecodeError:
            pass
    report = {
        "scanner": "checkov",
        "category": "INFRASTRUCTURE_IAC",
        "target": str(target),
        "total_findings": len(failed_checks),
        "findings": failed_checks
    }
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
