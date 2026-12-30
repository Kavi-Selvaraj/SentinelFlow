import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from app.config.settings import BASE_DIR
REGISTRY_PATH = BASE_DIR / "ai_assets" / "registry" / "asset_registry.json"
REPORTS_DIR = BASE_DIR / "ai_assets" / "integrity_reports"
def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 digest using 64KB chunks to keep memory usage minimal."""
    if not file_path.exists() or not file_path.is_file():
        raise FileNotFoundError(f"AI asset file not found: {file_path}")
    sha256 = hashlib.sha256()
    with file_path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
    return sha256.hexdigest()
def _load_registry() -> dict:
    if REGISTRY_PATH.exists():
        content = REGISTRY_PATH.read_text(encoding="utf-8").strip()
        if content:
            return json.loads(content)
    return {"assets": {}}
def _save_registry(registry: dict) -> None:
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(json.dumps(registry, indent=2), encoding="utf-8")
def register_ai_asset(asset_name: str, asset_type: str, relative_path: str) -> dict:
    """Register or update a trusted AI dataset or model artifact in the SHA-256 registry."""
    if asset_type not in {"dataset", "model"}:
        raise ValueError("asset_type must be 'dataset' or 'model'")
    target_file = (BASE_DIR / relative_path).resolve()
    digest = compute_sha256(target_file)
    size_bytes = target_file.stat().st_size
    registry = _load_registry()
    record = {
        "asset_name": asset_name,
        "asset_type": asset_type,
        "relative_path": relative_path.replace("\\", "/"),
        "sha256": digest,
        "size_bytes": size_bytes,
        "registered_at_utc": datetime.now(timezone.utc).isoformat()
    }
    registry["assets"][asset_name] = record
    _save_registry(registry)
    return record
def verify_ai_asset(asset_name: str) -> dict:
    """Compare current file SHA-256 hash against the trusted baseline in asset_registry.json."""
    registry = _load_registry()
    if asset_name not in registry["assets"]:
        raise KeyError(f"Asset '{asset_name}' is not registered in the integrity registry.")
    record = registry["assets"][asset_name]
    target_file = (BASE_DIR / record["relative_path"]).resolve()
    if not target_file.exists():
        result = {
            "asset_name": asset_name,
            "asset_type": record["asset_type"],
            "status": "MISSING",
            "integrity_passed": False,
            "expected_sha256": record["sha256"],
            "actual_sha256": None,
            "checked_at_utc": datetime.now(timezone.utc).isoformat()
        }
    else:
        actual_hash = compute_sha256(target_file)
        matched = actual_hash == record["sha256"]
        result = {
            "asset_name": asset_name,
            "asset_type": record["asset_type"],
            "relative_path": record["relative_path"],
            "status": "VERIFIED" if matched else "TAMPERED",
            "integrity_passed": matched,
            "expected_sha256": record["sha256"],
            "actual_sha256": actual_hash,
            "checked_at_utc": datetime.now(timezone.utc).isoformat()
        }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_file = REPORTS_DIR / f"{asset_name}_integrity.json"
    report_file.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
