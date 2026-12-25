import 'dart:async';
import 'dart:convert';
import 'package:serverpod/serverpod.dart';

class HealthApiRoute extends Route {
  @override
  FutureOr<Result> handleCall(Session session, Request request) async {
    return Response.ok(
      body: Body.fromString(
        jsonEncode({
          'status': 'healthy',
          'service': 'AegisVision Serverpod Cloud Companion',
          'timestamp': DateTime.now().toUtc().toIso8601String(),
        }),
      ),
    );
  }
}
