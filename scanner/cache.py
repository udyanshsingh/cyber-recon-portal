# scanner/cache.py
import sqlite3
import json
import os
from typing import List, Dict

DB_FILE = os.path.join(os.path.dirname(__file__), "scan_cache.db")

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT NOT NULL,
            port INTEGER NOT NULL,
            status TEXT,
            service TEXT,
            banner TEXT,
            vulns TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_scan_results(target: str, results: List[Dict]):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    for r in results:
        vulns_json = json.dumps(r.get("vulns", []))
        c.execute("""
            INSERT INTO scans (target, port, status, service, banner, vulns)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (target, r.get("port"), r.get("status"), r.get("service"), r.get("banner"), vulns_json))
    conn.commit()
    conn.close()

def load_scan_results(target: str) -> List[Dict]:
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT port, status, service, banner, vulns FROM scans WHERE target = ?", (target,))
    rows = c.fetchall()
    conn.close()
    results = []
    for row in rows:
        results.append({
            "port": row[0],
            "status": row[1],
            "service": row[2],
            "banner": row[3],
            "vulns": json.loads(row[4]) if row[4] else []
        })
    return results

# initialize DB on import
init_db()
