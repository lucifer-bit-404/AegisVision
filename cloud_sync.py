"""Optional cloud sync module for AegisVision to push non-sensitive alert metadata
to Serverpod Cloud (https://aegisvision.serverpod.space/api/alerts).
Fails silently and safely when offline or disabled.
"""
import datetime as dt
import json
import logging
import socket
import urllib.request

import config

log = logging.getLogger("cloud_sync")

DEFAULT_DEVICE_ID = f"aegis-{socket.gethostname()}"


def push_alert(reason, state, device_id=DEFAULT_DEVICE_ID):
    """Push non-sensitive threat metadata to Serverpod Cloud. Returns True on HTTP 2xx."""
    if not getattr(config, "CLOUD_SYNC_ENABLED", True):
        return False
    url = getattr(config, "CLOUD_API_URL", "https://aegisvision.serverpod.space/api/alerts")
    timeout = getattr(config, "CLOUD_TIMEOUT_S", 3.0)
    try:
        payload = {
            "device_id": device_id,
            "threat_type": reason or "unknown",
            "state": state,
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "AegisVision-Edge/1.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if 200 <= resp.status < 300:
                log.info("Synced '%s' (%s) -> Serverpod Cloud", reason, state)
                return True
            log.warning("Cloud sync unexpected status %s", resp.status)
    except Exception as exc:
        log.debug("Cloud sync offline or unreachable: %s", exc)
    return False
