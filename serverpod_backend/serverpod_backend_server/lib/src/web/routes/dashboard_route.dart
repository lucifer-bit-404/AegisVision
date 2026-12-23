import 'dart:async';
import 'package:serverpod/serverpod.dart';
import '../../alerts/alert_endpoint.dart';

class DashboardRoute extends Route {
  @override
  FutureOr<Result> handleCall(Session session, Request request) async {
    final alerts = getGlobalAlertsList();
    final totalAlerts = alerts.length;
    final lastThreat = alerts.isNotEmpty ? (alerts.first['threat_type'] ?? 'bystander') : 'None (System Safe)';
    final lastTime = alerts.isNotEmpty ? (alerts.first['timestamp'] ?? '') : 'No events yet';

    final tableRows = alerts.map((a) => '''
      <tr>
        <td style="padding:12px; border-bottom:1px solid #1e293b; font-family:monospace;">${_escape(a['device_id'] ?? '')}</td>
        <td style="padding:12px; border-bottom:1px solid #1e293b;">
          <span style="background:${a['threat_type'] == 'phone' ? '#7f1d1d' : a['threat_type'] == 'user away' ? '#1e3a8a' : '#7c2d12'}; color:#fff; padding:4px 8px; border-radius:4px; font-size:12px; font-weight:bold;">
            ${_escape(a['threat_type'] ?? '')}
          </span>
        </td>
        <td style="padding:12px; border-bottom:1px solid #1e293b;">
          <span style="color:#ef4444; font-weight:bold;">${_escape(a['state'] ?? '')}</span>
        </td>
        <td style="padding:12px; border-bottom:1px solid #1e293b; color:#94a3b8; font-size:13px;">${_escape(a['timestamp'] ?? '')}</td>
      </tr>
    ''').join('');

    final emptyState = '''
      <tr>
        <td colspan="4" style="padding:24px; text-align:center; color:#64748b;">
          No threat events recorded yet. Run <code>python main.py</code> on your local client to sync live threat metadata.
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
    .container { max-width: 1100px; margin: 0 auto; }
    .header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 24px; border-bottom: 1px solid #1e293b; margin-bottom: 24px; flex-wrap: wrap; gap: 12px; }
    .brand { font-size: 24px; font-weight: 800; color: #f8fafc; letter-spacing: -0.5px; }
    .brand span { color: #38bdf8; }
    .status-badge { background: #064e3b; color: #34d399; border: 1px solid #059669; padding: 6px 14px; border-radius: 9999px; font-size: 13px; font-weight: 600; display: inline-flex; align-items: center; gap: 6px; }
    .status-dot { width: 8px; height: 8px; background: #10b981; border-radius: 50%; display: inline-block; animation: pulse 2s infinite; }
    @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }
    .privacy-banner { background: #0f172a; border-left: 4px solid #38bdf8; padding: 16px 20px; border-radius: 8px; margin-bottom: 28px; font-size: 14px; color: #cbd5e1; }
    .privacy-banner strong { color: #38bdf8; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; margin-bottom: 32px; }
    .card { background: #1e293b; border: 1px solid #334155; padding: 20px; border-radius: 12px; }
    .card-title { font-size: 12px; text-transform: uppercase; tracking: 0.05em; color: #94a3b8; font-weight: 600; margin-bottom: 6px; }
    .card-value { font-size: 28px; font-weight: 800; color: #f8fafc; }
    .card-sub { font-size: 12px; color: #64748b; margin-top: 4px; }
    .section-title { font-size: 18px; font-weight: 700; margin-bottom: 16px; color: #f8fafc; display: flex; align-items: center; justify-content: space-between; }
    .table-box { background: #0f172a; border: 1px solid #1e293b; border-radius: 12px; overflow: hidden; margin-bottom: 32px; }
    table { width: 100%; border-collapse: collapse; text-align: left; font-size: 14px; }
    th { background: #1e293b; color: #94a3b8; padding: 12px; font-size: 12px; text-transform: uppercase; font-weight: 600; border-bottom: 1px solid #334155; }
    .api-box { background: #0f172a; border: 1px solid #1e293b; padding: 20px; border-radius: 12px; }
    code { background: #1e293b; color: #38bdf8; padding: 2px 6px; border-radius: 4px; font-family: monospace; font-size: 13px; }
    a { color: #38bdf8; text-decoration: none; }
    a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="brand">🛡️ AegisVision <span>Cloud</span></div>
      <div class="status-badge"><span class="status-dot"></span> Serverpod Cloud Active</div>
    </div>

    <div class="privacy-banner">
      <strong>🔒 Edge-AI Privacy Architecture:</strong> Video frames and webcam feeds remain 100% offline on the user's local device. Only non-sensitive threat event metadata (device ID, threat type, timestamp, state) is securely synchronized to this Serverpod Cloud instance.
    </div>

    <div class="grid">
      <div class="card">
        <div class="card-title">Total Threat Events</div>
        <div class="card-value">$totalAlerts</div>
        <div class="card-sub">Logged in Serverpod memory store</div>
      </div>
      <div class="card">
        <div class="card-title">Latest Threat Event</div>
        <div class="card-value" style="font-size:20px;">${_escape(lastThreat)}</div>
        <div class="card-sub">${_escape(lastTime)}</div>
      </div>
      <div class="card">
        <div class="card-title">Cloud Deployment Platform</div>
        <div class="card-value" style="font-size:20px; color:#38bdf8;">Serverpod Cloud</div>
        <div class="card-sub">EchoVerse 2026 Hackathon Mandate</div>
      </div>
    </div>

    <div class="section-title">
      <span>Recent Threat Alert Log</span>
      <span style="font-size:13px; font-weight:normal; color:#64748b;">Auto-synced from Python Edge Engine</span>
    </div>

    <div class="table-box">
      <table>
        <thead>
          <tr>
            <th>Device ID</th>
            <th>Threat Type</th>
            <th>Shield State</th>
            <th>Timestamp</th>
          </tr>
        </thead>
        <tbody>
          ${alerts.isNotEmpty ? tableRows : emptyState}
        </tbody>
      </table>
    </div>

    <div class="api-box">
      <div class="card-title" style="margin-bottom:12px;">Live Serverpod API Endpoints</div>
      <ul style="list-style:none; line-height:2;">
        <li><code>POST /api/alerts</code> — Ingest threat alert metadata (JSON)</li>
        <li><code>GET /api/alerts</code> — List recent synced alerts (JSON) [<a href="/api/alerts" target="_blank">View JSON</a>]</li>
        <li><code>GET /health</code> — Serverpod Cloud service health check [<a href="/health" target="_blank">View Status</a>]</li>
      </ul>
    </div>
  </div>
</body>
</html>
    ''';

    return Response.ok(
      body: Body.fromString(html),
    );
  }

  String _escape(String text) {
    return text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
  }
}
