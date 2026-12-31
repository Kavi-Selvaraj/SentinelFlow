# Intentionally insecure Dockerfile for SentinelFlow Phase 4 testing
FROM python:latest
WORKDIR /app
COPY . /app
# FLAW 1: Installing packages without pinned hashes / cache cleanup
RUN pip install flask
# FLAW 2: Exposing SSH port 22 unnecessarily
EXPOSE 22 5000
# FLAW 3: No non-root USER specified (container runs as root by default)
# FLAW 4: Missing HEALTHCHECK instruction
CMD ["python", "vulnerable_app.py"]
