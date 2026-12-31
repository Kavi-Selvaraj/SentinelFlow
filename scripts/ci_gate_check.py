"""
SentinelFlow CI/CD Security Gate Runner
Executes AI integrity verification, risk scoring, and policy gate checks.
Exits with code 1 if policy gate verdict is BLOCK (halting unsafe CI/CD deployments).
"""
import json
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = BASE_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
from app.ai.integrity_service import verify_ai_asset
from app.security.policy_engine import evaluate_security_gate
def main() -> int:
    print("=== SentinelFlow CI/CD Security Gate ===")
    for asset in ("network_traffic_dataset", "intrusion_detector_model"):
        check = verify_ai_asset(asset)
        print(f"[AI Integrity] {asset}: {check['status']}")
    decision = evaluate_security_gate()
    print(json.dumps(decision, indent=2))
    if decision["gate_decision"] == "BLOCK":
        print("\n[GATE RESULT] BLOCKED - Deployment halted due to policy violations.")
        return 1
    print("\n[GATE RESULT] PASSED - Deployment approved.")
    return 0
if __name__ == "__main__":
    sys.exit(main())
