# SentinelFlow Threat Model

| Threat Vector | Target Asset | Attack Mechanism | SentinelFlow Control |
| :--- | :--- | :--- | :--- |
| Source Code Injection | Python backend routes | Unsanitized input passed to subprocess(shell=True) or raw SQL | Semgrep SAST dataflow rules |
| Credential Leakage | Repository files & configs | Hardcoded API tokens committed in source | Gitleaks scanning & .gitignore guard |
| Vulnerable Dependencies | requirements.txt | Outdated packages with known CVEs | pip-audit advisory scanning |
| Training Data Poisoning | network_traffic_sample.csv | Malicious row injection or label flipping | Chunked SHA-256 verification against asset_registry.json |
| Model Artifact Tampering | intrusion_detector.joblib | Unauthorized weight replacement or malicious pickle payload | Cryptographic SHA-256 digest check (HTTP 409) |
| Evasion / Input Noise | Deployed ML classifier | Perturbed input features degrading accuracy | Gaussian perturbation robustness evaluation (sigma 0.05-0.30) |
| Container Privilege Escalation | Dockerfile & docker-compose.yml | Running as root, privileged: true, mounting docker.sock | Trivy config audit & Checkov CIS checks |
| API Path Traversal | Flask /api/scans/* endpoints | Malicious ../ payloads scanning host directories | Strict relative-path validation rejecting .. |
