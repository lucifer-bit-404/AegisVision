import 'dart:async';
import 'package:serverpod/serverpod.dart';

class HealthApiRoute extends Route {
  @override
  FutureOr<Result> handleCall(Session session, Request request) async {
    return Response.ok(
      body: Body.fromString('{"status":"healthy"}'),
    );
  }
}
