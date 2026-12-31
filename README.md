# SentinelFlow
**Intelligent DevSecOps & MLOps Security Automation Platform**

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-REST%20API-000000?logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-Vite%20%2B%20Tailwind%20v4-06B6D4?logo=react&logoColor=white)
![Security](https://img.shields.io/badge/Scanners-Semgrep%20%7C%20Gitleaks%20%7C%20Trivy%20%7C%20Checkov-10B981)
![Tests](https://img.shields.io/badge/Pytest-9%2F9%20Passing-22C55E)

SentinelFlow unifies application security testing and machine learning supply-chain protection into an automated Policy-as-Code CI/CD gate and Dark Glassmorphism Security Operations Dashboard.

---

## Dashboard Preview

### Security Operations Command Center
![SentinelFlow Dashboard Overview](docs/screenshots/dashboard_overview.png)

### Analytics, Risk Prioritization & Remediation Queue
![SentinelFlow Analytics and Findings](docs/screenshots/dashboard_analytics_and_findings.png)

---

## Key Capabilities

| Security Layer | Tools & Mechanisms | What It Protects Against |
| :--- | :--- | :--- |
| **Source Code (SAST)** | `Semgrep` | SQL injection, OS command injection (`shell=True`), weak hashing (`MD5`) |
| **Secret Detection** | `Gitleaks` | Hardcoded API keys, cloud tokens, and credentials in source files |
| **Dependency Auditing** | `pip-audit` | Outdated Python packages with known CVEs (`Flask`, `PyYAML`, `urllib3`) |
| **Container & IaC Security** | `Trivy` + `Checkov` | Root container users, `:latest` tags, `privileged: true`, `docker.sock` mounts |
| **AI Supply-Chain Integrity** | `SHA-256 Registry` | Training dataset poisoning (`.csv`) and tampered model artifacts (`.joblib`) |
| **ML Evasion Robustness** | `Scikit-learn` + `NumPy` | Classifier accuracy degradation under Gaussian feature perturbations (`σ`) |
| **Risk & Policy Engine** | Custom Formula + `YAML` | Explainable `0–100` risk scoring and automated `PASS`/`BLOCK` CI/CD gates |
| **Controlled Remediation** | Approval State Machine | Human-in-the-loop patch approval (`APPROVED` / `APPLIED`) with MTTR tracking |

---

## System Architecture

```mermaid
flowchart LR
    A[Source Code, Containers & AI Assets] --> B[Scanners & SHA-256 Registry]
    B --> C[Finding Normalizer & Explainable Risk Engine]
    C --> D[YAML Policy-as-Code Gate]
    D --> E[(SQLite Audit Store)]
    D --> F[GitHub Actions CI/CD Gate]
    C & E --> G[Flask REST API]
    G --> H[React Glassmorphism Dashboard]
