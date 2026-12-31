import json
import sqlite3
from datetime import datetime, timezone
from app.config.settings import Config
def get_db_connection() -> sqlite3.Connection:
    """Open a SQLite connection with row dictionary access."""
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn
def init_db() -> None:
    """Create SentinelFlow SQLite tables if they do not exist."""
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_timestamp_utc TEXT NOT NULL,
                target_dir TEXT NOT NULL,
                gate_decision TEXT NOT NULL,
                overall_risk_score REAL NOT NULL,
                total_findings INTEGER NOT NULL,
                critical_count INTEGER NOT NULL,
                high_count INTEGER NOT NULL,
                medium_count INTEGER NOT NULL,
                low_count INTEGER NOT NULL,
                violation_count INTEGER NOT NULL,
                summary_json TEXT NOT NULL
            )
            """
        )
        conn.commit()
def record_pipeline_run(target_dir: str, gate_decision_data: dict) -> int:
    """Persist a completed security pipeline run into SQLite and return its row ID."""
    init_db()
    sev = gate_decision_data.get("severity_breakdown", {})
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO pipeline_runs (
                run_timestamp_utc, target_dir, gate_decision, overall_risk_score,
                total_findings, critical_count, high_count, medium_count, low_count,
                violation_count, summary_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                gate_decision_data.get("evaluated_at_utc", datetime.now(timezone.utc).isoformat()),
                target_dir,
                gate_decision_data.get("gate_decision", "BLOCK"),
                float(gate_decision_data.get("overall_risk_score", 0.0)),
                int(gate_decision_data.get("total_findings", 0)),
                int(sev.get("CRITICAL", 0)),
                int(sev.get("HIGH", 0)),
                int(sev.get("MEDIUM", 0)),
                int(sev.get("LOW", 0)),
                int(gate_decision_data.get("violation_count", 0)),
                json.dumps(gate_decision_data)
            )
        )
        conn.commit()
        return int(cursor.lastrowid)
def fetch_recent_runs(limit: int = 10) -> list[dict]:
    """Retrieve recent pipeline runs ordered newest first."""
    init_db()
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, run_timestamp_utc, target_dir, gate_decision, overall_risk_score,
                   total_findings, critical_count, high_count, medium_count, low_count, violation_count
            FROM pipeline_runs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
    return [dict(r) for r in rows]
