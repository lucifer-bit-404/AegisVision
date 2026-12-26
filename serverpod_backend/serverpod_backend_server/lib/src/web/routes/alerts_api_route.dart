import 'dart:async';
import 'dart:convert';
import 'package:serverpod/serverpod.dart';
import '../../alerts/alert_endpoint.dart';

class AlertsApiRoute extends Route {
  AlertsApiRoute()
      : super(methods: {Method.get, Method.post, Method.options});

  @override
  FutureOr<Result> handleCall(Session session, Request request) async {
    if (request.method == Method.options) {
      return Response.ok();
    }

    if (request.method == Method.post) {
      try {
        final bodyStr = await request.readAsString();
        final Map<String, dynamic> data = jsonDecode(bodyStr);

        final deviceId = (data['device_id'] ?? data['deviceId'] ?? 'device-desktop-01').toString();
        final threatType = (data['threat_type'] ?? data['threatType'] ?? 'bystander').toString();
        final timestamp = (data['timestamp'] ?? DateTime.now().toUtc().toIso8601String()).toString();
        final state = (data['state'] ?? 'LOCKED').toString();

        final saved = await recordAlertWithSession(
          session,
          deviceId: deviceId,
          threatType: threatType,
          timestamp: timestamp,
          state: state,
        );

        return Response.ok(
          body: Body.fromString(
            jsonEncode({
              'status': 'success',
              'recorded': true,
              'message': 'Alert metadata persisted in Serverpod Cloud',
              'alert': alertToMap(saved),
            }),
          ),
        );
      } catch (e) {
        return Response.badRequest(
          body: Body.fromString(
            jsonEncode({
              'status': 'error',
              'message': 'Invalid JSON alert payload: $e',
            }),
          ),
        );
      }
    }

    if (request.method == Method.get) {
      final rows = await getAlertsWithSession(session, limit: 50);
      final alerts = rows.map(alertToMap).toList();
      final byType = <String, int>{};
      final devices = <String>{};
      for (final a in alerts) {
        final t = a['threat_type'] ?? 'unknown';
        byType[t] = (byType[t] ?? 0) + 1;
        devices.add(a['device_id'] ?? 'unknown');
      }
      return Response.ok(
        body: Body.fromString(
          jsonEncode({
            'status': 'success',
            'count': alerts.length,
            'devices': devices.length,
            'breakdown': byType,
            'server_time': DateTime.now().toUtc().toIso8601String(),
            'alerts': alerts,
          }),
        ),
      );
    }

    return Response.notFound();
  }
}
