"""Local Streamlit audit & telemetry dashboard for AegisVision (100% offline SQLite viewer + optional cloud status)."""
import json
import sys
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

import config
from logger import AuditLog

st.set_page_config(page_title="AegisVision Local Audit Dashboard", page_icon="🛡️", layout="wide")
st.title("🛡️ AegisVision — Edge-AI Privacy Audit Dashboard")
st.caption("Encrypted local SQLite audit log + live Serverpod Cloud telemetry")

col1, col2, col3 = st.columns(3)

audit = AuditLog()
try:
    events = list(audit.events(limit=100))
    total = audit.count()
finally:
    audit.close()

col1.metric("Local Encrypted Alerts", total)
col2.metric("Latest Local Threat", events[0][1].get("reason", "-") if events else "None")

cloud_status = "Offline"
cloud_alerts = []
try:
    with urllib.request.urlopen(config.CLOUD_API_URL, timeout=2.5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        cloud_alerts = data.get("alerts", [])
        cloud_status = f"Online ({len(cloud_alerts)} synced)"
except Exception:
    cloud_status = "Offline / Unreachable"

col3.metric("Serverpod Cloud Sync", cloud_status)

st.subheader("Local Encrypted Audit Log (`aegis_logs.db`)")
if events:
    rows = [
        {
            "Timestamp": ts,
            "Threat Type": data.get("reason", "unknown"),
            "Snapshot": "Encrypted JPEG" if "jpeg_b64" in data else "Metadata only",
        }
        for ts, data in events
    ]
    st.dataframe(rows, width="stretch")
else:
    st.info("No local encrypted threat events recorded yet. Run `python main.py` to start monitoring.")

if cloud_alerts:
    st.subheader("Serverpod Cloud Synced Telemetry")
    st.dataframe(cloud_alerts, width="stretch")
