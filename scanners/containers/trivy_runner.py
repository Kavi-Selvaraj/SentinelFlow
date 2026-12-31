import json
import os
import shutil
import subprocess
from pathlib import Path
def _find_trivy() -> str:
    """Locate trivy executable in PATH or WinGet packages directory."""
    found = shutil.which("trivy")
    if found:
        return found
    local_appdata = os.environ.get("LOCALAPPDATA", "")
    if local_appdata:
        winget_dir = Path(local_appdata) / "Microsoft" / "WinGet" / "Packages"
        if winget_dir.exists():
            matches = list(winget_dir.rglob("trivy.exe"))
            if matches:
                return str(matches[0])
    raise FileNotFoundError("Trivy binary not found in PATH or WinGet Packages.")
def run_trivy_config_scan(target_path: str, output_file: str = "reports/raw/trivy_report.json") -> dict:
    """Execute Trivy misconfiguration scan and save raw JSON findings."""
    target = Path(target_path).resolve()
    out_path = Path(output_file).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        raise FileNotFoundError(f"Scan target does not exist: {target}")
    trivy_bin = _find_trivy()
    cmd = [
        trivy_bin,
        "config",
        "--format", "json",
        "--quiet",
        str(target)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    raw_data = json.loads(result.stdout) if result.stdout.strip() else {"Results": []}
    flattened_findings = []
    for res_block in raw_data.get("Results", []):
        target_file = res_block.get("Target", "")
        for misconfig in res_block.get("Misconfigurations", []):
            flattened_findings.append({
                "file": target_file,
                "rule_id": misconfig.get("ID"),
                "title": misconfig.get("Title"),
                "severity": misconfig.get("Severity", "MEDIUM"),
                "description": misconfig.get("Description", ""),
                "resolution": misconfig.get("Resolution", "")
            })
    report = {
        "scanner": "trivy",
        "category": "CONTAINER_CONFIG",
        "target": str(target),
        "total_findings": len(flattened_findings),
        "findings": flattened_findings
    }
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
