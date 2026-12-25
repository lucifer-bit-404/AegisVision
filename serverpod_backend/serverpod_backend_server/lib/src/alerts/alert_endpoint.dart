import 'package:serverpod/serverpod.dart';
import '../generated/protocol.dart';

/// In-memory cache fallback for ultra-fast access or when DB is unavailable.
final List<AlertLog> _inMemoryAlerts = [];

class AlertEndpoint extends Endpoint {
  /// Record alert metadata (non-sensitive)
  Future<bool> recordAlert(
    Session session, {
    required String deviceId,
    required String threatType,
    required String timestamp,
    required String state,
  }) async {
    await recordAlertWithSession(
      session,
      deviceId: deviceId,
      threatType: threatType,
      timestamp: timestamp,
      state: state,
    );
    return true;
  }

  /// Get recent alert logs metadata
  Future<List<AlertLog>> getRecentAlerts(Session session, {int limit = 20}) async {
    return getAlertsWithSession(session, limit: limit);
  }
}

Future<AlertLog> recordAlertWithSession(
  Session session, {
  required String deviceId,
  required String threatType,
  required String timestamp,
  required String state,
}) async {
  final alert = AlertLog(
    deviceId: deviceId,
    threatType: threatType,
    timestamp: timestamp,
    state: state,
  );
  _inMemoryAlerts.insert(0, alert);
  if (_inMemoryAlerts.length > 100) {
    _inMemoryAlerts.removeLast();
  }
  try {
    return await AlertLog.db.insertRow(session, alert);
  } catch (e) {
    session.log('DB insert fallback to memory: $e', level: LogLevel.warning);
    return alert;
  }
}

Future<List<AlertLog>> getAlertsWithSession(
  Session session, {
  int limit = 50,
}) async {
  try {
    final rows = await AlertLog.db.find(
      session,
      orderBy: (t) => t.id.desc(),
      limit: limit,
    );
    if (rows.isNotEmpty || _inMemoryAlerts.isEmpty) {
      return rows;
    }
  } catch (e) {
    session.log('DB query fallback to memory: $e', level: LogLevel.warning);
  }
  return _inMemoryAlerts.take(limit).toList();
}

Map<String, String> alertToMap(AlertLog a) => {
      'device_id': a.deviceId,
      'threat_type': a.threatType,
      'timestamp': a.timestamp,
      'state': a.state,
    };
