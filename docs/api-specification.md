# SentinelFlow REST API Specification

Base URL: http://127.0.0.1:5000/api

| Method | Endpoint | Purpose | Status Codes |
| :--- | :--- | :--- | :--- |
| GET | /api/health | Service health and active module status | 200 |
| POST | /api/scans/code | Run Semgrep, Gitleaks, and pip-audit on target_dir | 200, 400, 404 |
| POST | /api/scans/infra | Run Trivy config and Checkov IaC scans on target_dir | 200, 400, 404 |
| POST | /api/ai/register | Register trusted SHA-256 hash for a dataset or model | 200, 400 |
| POST | /api/ai/verify | Verify live asset SHA-256 digest against registry | 200, 409, 404 |
| POST | /api/ai/robustness | Evaluate classifier accuracy under Gaussian noise | 200, 404 |
| POST | /api/risk/evaluate | Normalize findings, score risks, and evaluate YAML policy gate | 200, 500 |
| GET | /api/risk/findings | Retrieve ranked findings with explainable score formulas | 200 |
| GET | /api/remediation | List prioritized remediation plans & approval states | 200 |
| POST | /api/remediation/<id>/decision | Set status (APPROVED, APPLIED, REJECTED) & track MTTR | 200, 400, 404 |
| POST | /api/pipeline/run | Execute full end-to-end security pipeline & save to SQLite | 200, 400 |
| GET | /api/pipeline/history | Fetch recent historical pipeline runs from SQLite | 200 |
| GET | /api/metrics/evaluation | Compute empirical evaluation metrics from local reports | 200 |
