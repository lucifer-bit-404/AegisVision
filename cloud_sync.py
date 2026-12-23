"""Optional cloud sync module for AegisVision to push non-sensitive alert metadata
to Serverpod Cloud (https://aegisvision.serverpod.cloud/api/alerts).
Fails silently and safely when offline or disabled.
"""
import json
import logging
import urllib.request

log = logging.getLogger("cloud_sync")

CLOUD_API_URL = "https://aegisvision.serverpod.cloud/api/alerts"


def push_alert(reason, state, device_id="desktop-device-01"):
    try:
        payload = {
            "device_id": device_id,
            "threat_type": reason,
            "state": state,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            CLOUD_API_URL,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=2.0) as resp:
            if resp.status == 201:
                log.debug("Cloud sync success: %s", reason)
    except Exception as exc:
        log.debug("Cloud sync offline or unreachable: %s", exc)
