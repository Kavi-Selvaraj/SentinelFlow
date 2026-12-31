# SentinelFlow System Architecture

SentinelFlow unifies DevSecOps and MLOps security into a modular local-first architecture designed for an 8 GB RAM workstation.

## Core Layers
1. **Scanner & Integrity Layer (scanners/, backend/app/ai/):** Executes Semgrep, Gitleaks, pip-audit, Trivy, Checkov, and SHA-256 verification.
2. **Risk Intelligence Layer (backend/app/security/):** Normalizes heterogeneous JSON outputs into deterministic SF-IDs and computes explainable 0-100 risk scores.
3. **Persistence & API Layer (backend/app/models/, backend/app/routes/):** Stores historical pipeline runs in SQLite and exposes REST endpoints.
4. **Presentation & CI/CD Layer (frontend/, .github/workflows/):** Delivers live SOC visibility and blocks unsafe deployments via exit-code enforcement.
