import json
import subprocess
import sys
from pathlib import Path
def run_pip_audit_scan(requirements_path: str, output_file: str = "reports/raw/pip_audit_report.json") -> dict:
    """Execute pip-audit dependency vulnerability scan and save structured JSON findings."""
    req_file = Path(requirements_path).resolve()
    out_path = Path(output_file).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not req_file.exists():
        raise FileNotFoundError(f"Requirements file not found: {req_file}")
    pip_audit_bin = Path(sys.executable).parent / ("pip-audit.exe" if sys.platform == "win32" else "pip-audit")
    cmd = [str(pip_audit_bin), "-r", str(req_file), "--format", "json"]
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    raw_data = json.loads(result.stdout) if result.stdout.strip() else {"dependencies": []}
    flattened_vulns = []
    for dep in raw_data.get("dependencies", []):
        pkg_name = dep.get("name")
        pkg_version = dep.get("version")
        for vuln in dep.get("vulns", []):
            flattened_vulns.append({
                "package": pkg_name,
                "installed_version": pkg_version,
                "vuln_id": vuln.get("id"),
                "aliases": vuln.get("aliases", []),
                "fix_versions": vuln.get("fix_versions", []),
                "description": vuln.get("description", "")
            })
    report = {
        "scanner": "pip-audit",
        "category": "DEPENDENCIES",
        "target": str(req_file),
        "total_findings": len(flattened_vulns),
        "findings": flattened_vulns
    }
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
