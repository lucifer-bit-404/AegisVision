import 'package:serverpod/serverpod.dart';
import '../generated/protocol.dart';

/// In-memory cache fallback for fast cloud ingest when database is optional.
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
    return true;
  }

  /// Get recent alert logs metadata
  Future<List<AlertLog>> getRecentAlerts(Session session, {int limit = 20}) async {
    return _inMemoryAlerts.take(limit).toList();
  }
}

/// Global helper for sharing recent alerts with Web Routes
List<Map<String, String>> getGlobalAlertsList() {
  return _inMemoryAlerts.map((a) => {
    'device_id': a.deviceId,
    'threat_type': a.threatType,
    'timestamp': a.timestamp,
    'state': a.state,
  }).toList();
}

void addGlobalAlert(Map<String, String> alert) {
  final log = AlertLog(
    deviceId: alert['device_id'] ?? 'unknown',
    threatType: alert['threat_type'] ?? 'unknown',
    timestamp: alert['timestamp'] ?? DateTime.now().toIso8601String(),
    state: alert['state'] ?? 'LOCKED',
  );
  _inMemoryAlerts.insert(0, log);
  if (_inMemoryAlerts.length > 100) {
    _inMemoryAlerts.removeLast();
  }
}
