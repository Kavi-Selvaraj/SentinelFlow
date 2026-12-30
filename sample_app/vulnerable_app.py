"""
SYNTHETIC VULNERABLE TARGET APPLICATION (FOR LOCAL TESTING ONLY)
Contains deliberate security flaws to test SentinelFlow SAST and secret scanners.
"""
import hashlib
import os
import sqlite3
import subprocess
from flask import Flask, request
app = Flask(__name__)
# FLAW 1: Hardcoded API Secret / AWS-style Key (Detectable by Gitleaks & Semgrep)
AWS_SECRET_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLEKEY12345"
STRIPE_LIVE_SECRET = "sk_live_51N9x8K2eZvKYlo2C9x8K2eZvKYlo2C"
def hash_password_insecure(password: str) -> str:
    # FLAW 2: Weak cryptographic hash MD5 (Detectable by Semgrep)
    return hashlib.md5(password.encode("utf-8")).hexdigest()
@app.route("/user")
def get_user():
    username = request.args.get("username", "")
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    # FLAW 3: SQL Injection via string formatting (Detectable by Semgrep)
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)
    return {"query": query}
@app.route("/ping")
def ping_host():
    target = request.args.get("host", "127.0.0.1")
    # FLAW 4: OS Command Injection via shell=True (Detectable by Semgrep)
    output = subprocess.check_output(f"ping -n 1 {target}", shell=True)
    return {"output": output.decode("utf-8", errors="ignore")}
