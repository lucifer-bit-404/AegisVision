import 'dart:async';
import 'package:serverpod/serverpod.dart';
import '../../alerts/alert_endpoint.dart';

class DashboardRoute extends Route {
  @override
  FutureOr<Result> handleCall(Session session, Request request) async {
    final rows = await getAlertsWithSession(session, limit: 50);
    final alerts = rows.map(alertToMap).toList();
    final totalAlerts = alerts.length;
    final devices = alerts.map((a) => a['device_id'] ?? '').where((d) => d.isNotEmpty).toSet().length;
    final lastThreat = alerts.isNotEmpty ? (alerts.first['threat_type'] ?? 'bystander') : 'None (System Safe)';
    final lastTime = alerts.isNotEmpty ? (alerts.first['timestamp'] ?? '') : 'Waiting for edge telemetry';

    final tableRows = alerts.map((a) => '''
      <tr>
        <td style="padding:12px; border-bottom:1px solid #1e293b; font-family:monospace;">${_escape(a['device_id'] ?? '')}</td>
        <td style="padding:12px; border-bottom:1px solid #1e293b;">
          <span class="badge ${_badgeClass(a['threat_type'] ?? '')}">
            ${_escape(a['threat_type'] ?? '')}
          </span>
        </td>
        <td style="padding:12px; border-bottom:1px solid #1e293b;">
          <span style="color:${(a['state'] ?? '') == 'SAFE' ? '#34d399' : '#f87171'}; font-weight:700;">${_escape(a['state'] ?? '')}</span>
        </td>
        <td style="padding:12px; border-bottom:1px solid #1e293b; color:#94a3b8; font-size:13px;">${_escape(a['timestamp'] ?? '')}</td>
      </tr>
    ''').join('');

    final emptyState = '''
      <tr>
        <td colspan="4" style="padding:28px; text-align:center; color:#64748b;">
          No threat events recorded yet. Run <code>python main.py</code> locally or click <strong>Simulate Test Alert</strong> above.
        </td>
      </tr>
    ''';

    final html = '''
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AegisVision - Serverpod Cloud Companion</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background: #0b0f17; color: #e2e8f0; line-height: 1.5; padding: 24px; }
    .container { max-width: 1120px; margin: 0 auto; }
    .header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 20px; border-bottom: 1px solid #1e293b; margin-bottom: 24px; flex-wrap: wrap; gap: 12px; }
    .brand { font-size: 26px; font-weight: 800; color: #f8fafc; letter-spacing: -0.5px; }
    .brand span { color: #38bdf8; }
    .header-right { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
    .status-badge { background: #064e3b; color: #34d399; border: 1px solid #059669; padding: 6px 14px; border-radius: 9999px; font-size: 13px; font-weight: 600; display: inline-flex; align-items: center; gap: 8px; }
    .status-dot { width: 8px; height: 8px; background: #10b981; border-radius: 50%; display: inline-block; animation: pulse 2s infinite; }
    @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
    .btn { background: #0284c7; color: #fff; border: none; padding: 8px 14px; border-radius: 8px; font-size: 13px; font-weight: 600; cursor: pointer; transition: background 0.15s; }
    .btn:hover { background: #0369a1; }
    .privacy-banner { background: #0f172a; border-left: 4px solid #38bdf8; padding: 16px 20px; border-radius: 8px; margin-bottom: 24px; font-size: 14px; color: #cbd5e1; }
    .privacy-banner strong { color: #38bdf8; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px; margin-bottom: 28px; }
    .card { background: #1e293b; border: 1px solid #334155; padding: 20px; border-radius: 12px; }
    .card-title { font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; font-weight: 600; margin-bottom: 6px; }
    .card-value { font-size: 28px; font-weight: 800; color: #f8fafc; }
    .card-sub { font-size: 12px; color: #94a3b8; margin-top: 4px; }
    .section-title { font-size: 18px; font-weight: 700; margin-bottom: 14px; color: #f8fafc; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; }
    .table-box { background: #0f172a; border: 1px solid #1e293b; border-radius: 12px; overflow-x: auto; margin-bottom: 28px; }
    table { width: 100%; border-collapse: collapse; text-align: left; font-size: 14px; }
    th { background: #1e293b; color: #94a3b8; padding: 12px; font-size: 12px; text-transform: uppercase; font-weight: 600; border-bottom: 1px solid #334155; }
    .badge { color: #fff; padding: 4px 9px; border-radius: 6px; font-size: 12px; font-weight: 700; display: inline-block; }
    .badge-phone { background: #991b1b; }
    .badge-away { background: #1e40af; }
    .badge-bystander { background: #9a3412; }
    .badge-safe { background: #065f46; }
    .api-box { background: #0f172a; border: 1px solid #1e293b; padding: 20px; border-radius: 12px; }
    code { background: #1e293b; color: #38bdf8; padding: 2px 6px; border-radius: 4px; font-family: monospace; font-size: 13px; }
    a { color: #38bdf8; text-decoration: none; }
    a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="brand">AegisVision <span>Cloud</span></div>
      <div class="header-right">
        <div class="status-badge"><span class="status-dot"></span> Live Auto-Sync (2.5s)</div>
        <button class="btn" onclick="sendTestAlert()">Simulate Test Alert</button>
      </div>
    </div>

    <div class="privacy-banner">
      <strong>Edge-AI Zero-Video Privacy Guarantee:</strong> Webcam frames, face meshes, and screen snapshots never leave the user's laptop. Only encrypted local SQLite logs stay on-device while non-sensitive threat metadata (device ID, threat type, state, timestamp) syncs here to Serverpod Cloud PostgreSQL.
    </div>

    <div class="grid">
      <div class="card">
        <div class="card-title">Total Threat Events</div>
        <div class="card-value" id="total-alerts">$totalAlerts</div>
        <div class="card-sub">Persisted in Serverpod PostgreSQL</div>
      </div>
      <div class="card">
        <div class="card-title">Latest Threat Event</div>
        <div class="card-value" style="font-size:20px;" id="last-threat">${_escape(lastThreat)}</div>
        <div class="card-sub" id="last-time">${_escape(lastTime)}</div>
      </div>
      <div class="card">
        <div class="card-title">Protected Edge Devices</div>
        <div class="card-value" id="device-count">$devices</div>
        <div class="card-sub">Active desktop shields reporting</div>
      </div>
      <div class="card">
        <div class="card-title">Backend Stack</div>
        <div class="card-value" style="font-size:20px; color:#38bdf8;">Serverpod Cloud</div>
        <div class="card-sub">EchoVerse 2026 • Dart + MediaPipe + YOLOv8</div>
      </div>
    </div>

    <div class="section-title">
      <span>Recent Threat Alert Log</span>
      <span style="font-size:13px; font-weight:normal; color:#94a3b8;" id="sync-note">Auto-refreshing from /api/alerts</span>
    </div>

    <div class="table-box">
      <table>
        <thead>
          <tr>
            <th>Device ID</th>
            <th>Threat Type</th>
            <th>Shield State</th>
            <th>Timestamp (UTC)</th>
          </tr>
        </thead>
        <tbody id="alerts-body">
          ${alerts.isNotEmpty ? tableRows : emptyState}
        </tbody>
      </table>
    </div>

    <div class="api-box">
      <div class="card-title" style="margin-bottom:10px;">Live Serverpod Cloud Endpoints</div>
      <ul style="list-style:none; line-height:2;">
        <li><code>POST /api/alerts</code> — Ingest non-sensitive edge threat metadata (JSON)</li>
        <li><code>GET /api/alerts</code> — Fetch recent threat events &amp; breakdown [<a href="/api/alerts" target="_blank">View JSON</a>]</li>
        <li><code>GET /health</code> — Service health probe [<a href="/health" target="_blank">View Status</a>]</li>
      </ul>
    </div>
  </div>

  <script>
    function esc(s) {
      return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }
    function badgeClass(t) {
      if (t === 'phone') return 'badge-phone';
      if (t === 'user away') return 'badge-away';
      if (t === 'diagnostic_ping') return 'badge-safe';
      return 'badge-bystander';
    }
    async function refreshAlerts() {
      try {
        const r = await fetch('/api/alerts', { cache: 'no-store' });
        if (!r.ok) return;
        const data = await r.json();
        const alerts = data.alerts || [];
        document.getElementById('total-alerts').textContent = data.count ?? alerts.length;
        document.getElementById('device-count').textContent = data.devices ?? 0;
        if (alerts.length > 0) {
          document.getElementById('last-threat').textContent = alerts[0].threat_type || 'unknown';
          document.getElementById('last-time').textContent = alerts[0].timestamp || '';
        }
        const body = document.getElementById('alerts-body');
        if (alerts.length === 0) {
          body.innerHTML = '<tr><td colspan="4" style="padding:28px; text-align:center; color:#64748b;">No threat events recorded yet. Run <code>python main.py</code> locally or click <strong>Simulate Test Alert</strong> above.</td></tr>';
        } else {
          body.innerHTML = alerts.map(a => {
            const stColor = a.state === 'SAFE' ? '#34d399' : '#f87171';
            return '<tr>' +
              '<td style="padding:12px; border-bottom:1px solid #1e293b; font-family:monospace;">' + esc(a.device_id) + '</td>' +
              '<td style="padding:12px; border-bottom:1px solid #1e293b;"><span class="badge ' + badgeClass(a.threat_type) + '">' + esc(a.threat_type) + '</span></td>' +
              '<td style="padding:12px; border-bottom:1px solid #1e293b;"><span style="color:' + stColor + '; font-weight:700;">' + esc(a.state) + '</span></td>' +
              '<td style="padding:12px; border-bottom:1px solid #1e293b; color:#94a3b8; font-size:13px;">' + esc(a.timestamp) + '</td>' +
            '</tr>';
          }).join('');
        }
        document.getElementById('sync-note').textContent = 'Last polled: ' + new Date().toLocaleTimeString();
      } catch (e) {}
    }
    async function sendTestAlert() {
      await fetch('/api/alerts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ device_id: 'judge-demo-browser', threat_type: 'bystander', state: 'LOCKED' })
      });
      await refreshAlerts();
    }
    setInterval(refreshAlerts, 2500);
  </script>
</body>
</html>
    ''';

    return Response.ok(
      body: Body.fromString(html),
    );
  }

  String _badgeClass(String threat) {
    if (threat == 'phone') return 'badge-phone';
    if (threat == 'user away') return 'badge-away';
    if (threat == 'diagnostic_ping') return 'badge-safe';
    return 'badge-bystander';
  }

  String _escape(String text) {
    return text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
  }
}
