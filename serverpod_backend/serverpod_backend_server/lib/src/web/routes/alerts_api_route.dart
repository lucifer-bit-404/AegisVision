import 'dart:async';
import 'dart:convert';
import 'package:serverpod/serverpod.dart';
import '../../alerts/alert_endpoint.dart';

class AlertsApiRoute extends Route {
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
        final timestamp = (data['timestamp'] ?? DateTime.now().toIso8601String()).toString();
        final state = (data['state'] ?? 'LOCKED').toString();

        addGlobalAlert({
          'device_id': deviceId,
          'threat_type': threatType,
          'timestamp': timestamp,
          'state': state,
        });

        return Response.ok(
          body: Body.fromString(jsonEncode({
            'status': 'success',
            'recorded': true,
            'message': 'Alert metadata ingested into Serverpod Cloud',
            'alert': {
              'device_id': deviceId,
              'threat_type': threatType,
              'timestamp': timestamp,
              'state': state,
            }
          })),
        );
      } catch (e) {
        return Response.badRequest(
          body: Body.fromString(jsonEncode({
            'status': 'error',
            'message': 'Invalid JSON alert payload: ${e.toString()}'
          })),
        );
      }
    }

    if (request.method == Method.get) {
      final alerts = getGlobalAlertsList();
      return Response.ok(
        body: Body.fromString(jsonEncode({
          'status': 'success',
          'count': alerts.length,
          'alerts': alerts,
        })),
      );
    }

    return Response.notFound();
  }
}
