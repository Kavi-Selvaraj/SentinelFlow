# SentinelFlow Experimental Evaluation

## Benchmark Setup
Executed locally on Windows 11 (Python 3.14.7) against synthetic vulnerable targets (sample_app/) and synthetic ML assets (ai_assets/).

## Measured Security Metrics
- Seeded Domain Detection Coverage: 100.0% (5/5 seeded vulnerability domains detected: Secrets, SAST, Dependencies, Container Config, IaC).
- Total Normalized Findings (sample_app): 47 findings (3 CRITICAL, 37 HIGH, 6 MEDIUM, 1 LOW).
- Explainable Overall Risk Score: 93.4 / 100.0 (exceeding the 70.0 policy threshold).
- CI/CD Security Gate Effectiveness: Automated BLOCK verdict (exit code 1) triggered by 4 explicit policy violations.
- AI Dataset Integrity Detection Accuracy: Verified via automated tamper simulation where appending a single row triggered HTTP 409 TAMPERED.
- Automated Test Suite Reliability: 9 / 9 unit and integration tests passing in pytest.
- Mean Time to Remediation (MTTR): Tracked automatically in seconds upon transitioning queued findings from PENDING_APPROVAL to APPLIED.
