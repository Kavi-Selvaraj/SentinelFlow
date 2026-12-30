import json
import subprocess
import sys
from pathlib import Path
def run_semgrep_scan(target_path: str, output_file: str = "reports/raw/semgrep_report.json") -> dict:
    """Execute Semgrep SAST scan and save raw JSON findings."""
    target = Path(target_path).resolve()
    out_path = Path(output_file).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        raise FileNotFoundError(f"Scan target does not exist: {target}")
    # Resolve semgrep executable inside the active Python environment
    semgrep_bin = Path(sys.executable).parent / ("semgrep.exe" if sys.platform == "win32" else "semgrep")
    cmd = [str(semgrep_bin), "--config", "auto", "--json", "--quiet", str(target)]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        raw_data = json.loads(result.stdout) if result.stdout.strip() else {"results": [], "errors": []}
    except json.JSONDecodeError:
        raw_data = {"results": [], "errors": [{"message": result.stderr.strip()}]}
    findings = raw_data.get("results", [])
    report = {
        "scanner": "semgrep",
        "category": "SAST",
        "target": str(target),
        "total_findings": len(findings),
        "findings": findings,
        "errors": raw_data.get("errors", [])
    }
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
