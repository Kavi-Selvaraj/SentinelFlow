import json
import os
import shutil
import subprocess
from pathlib import Path
def _find_gitleaks() -> str:
    """Locate gitleaks executable in PATH or WinGet packages directory."""
    found = shutil.which("gitleaks")
    if found:
        return found
    local_appdata = os.environ.get("LOCALAPPDATA", "")
    if local_appdata:
        winget_dir = Path(local_appdata) / "Microsoft" / "WinGet" / "Packages"
        if winget_dir.exists():
            matches = list(winget_dir.rglob("gitleaks.exe"))
            if matches:
                return str(matches[0])
    raise FileNotFoundError("Gitleaks binary not found in PATH or WinGet Packages.")
def run_gitleaks_scan(target_path: str, output_file: str = "reports/raw/gitleaks_report.json") -> dict:
    """Execute Gitleaks secret detection scan and save raw JSON findings."""
    target = Path(target_path).resolve()
    out_path = Path(output_file).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        raise FileNotFoundError(f"Scan target does not exist: {target}")
    gitleaks_bin = _find_gitleaks()
    temp_report = out_path.parent / "_gitleaks_temp.json"
    if temp_report.exists():
        temp_report.unlink()
    cmd = [
        gitleaks_bin,
        "detect",
        "--source", str(target),
        "--no-git",
        "--report-format", "json",
        "--report-path", str(temp_report),
        "--exit-code", "0"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    findings = []
    if temp_report.exists():
        content = temp_report.read_text(encoding="utf-8").strip()
        if content:
            findings = json.loads(content)
        temp_report.unlink()
    report = {
        "scanner": "gitleaks",
        "category": "SECRETS",
        "target": str(target),
        "total_findings": len(findings),
        "findings": findings,
        "stderr": result.stderr.strip()
    }
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
