/* AUTOMATICALLY GENERATED CODE DO NOT MODIFY */
/*   To generate run: "serverpod generate"    */

// ignore_for_file: implementation_imports
// ignore_for_file: library_private_types_in_public_api
// ignore_for_file: non_constant_identifier_names
// ignore_for_file: public_member_api_docs
// ignore_for_file: type_literal_in_constant_pattern
// ignore_for_file: use_super_parameters
// ignore_for_file: invalid_use_of_internal_member

// ignore_for_file: no_leading_underscores_for_library_prefixes
import 'package:serverpod_client/serverpod_client.dart' as _isc;

abstract class AlertLog
    implements _isc.SerializableModel, _isc.ProtocolSerialization {
  AlertLog._({
    this.id,
    required this.timestamp,
    required this.threatType,
    required this.deviceId,
    required this.state,
  });

  factory AlertLog({
    int? id,
    required String timestamp,
    required String threatType,
    required String deviceId,
    required String state,
  }) = _AlertLogImpl;

  factory AlertLog.fromJson(Map<String, dynamic> jsonSerialization) {
    return AlertLog(
      id: jsonSerialization['id'] as int?,
      timestamp: jsonSerialization['timestamp'] as String,
      threatType: jsonSerialization['threatType'] as String,
      deviceId: jsonSerialization['deviceId'] as String,
      state: jsonSerialization['state'] as String,
    );
  }

  /// The database id, set if the object has been inserted into the
  /// database or if it has been fetched from the database. Otherwise,
  /// the id will be null.
  int? id;

  String timestamp;

  String threatType;

  String deviceId;

  String state;

  /// Returns a shallow copy of this [AlertLog]
  /// with some or all fields replaced by the given arguments.
  @_isc.useResult
  AlertLog copyWith({
    int? id,
    String? timestamp,
    String? threatType,
    String? deviceId,
    String? state,
  });
  @override
  Map<String, dynamic> toJson() {
    return {
      '__className__': 'AlertLog',
      if (id != null) 'id': id,
      'timestamp': timestamp,
      'threatType': threatType,
      'deviceId': deviceId,
      'state': state,
    };
  }

  @override
  Map<String, dynamic> toJsonForProtocol() {
    return {
      '__className__': 'AlertLog',
      if (id != null) 'id': id,
      'timestamp': timestamp,
      'threatType': threatType,
      'deviceId': deviceId,
      'state': state,
    };
  }

  @override
  String toString() {
    return _isc.SerializationManager.encode(this);
  }
}

class _Undefined {}

class _AlertLogImpl extends AlertLog {
  _AlertLogImpl({
    int? id,
    required String timestamp,
    required String threatType,
    required String deviceId,
    required String state,
  }) : super._(
         id: id,
         timestamp: timestamp,
         threatType: threatType,
         deviceId: deviceId,
         state: state,
       );

  /// Returns a shallow copy of this [AlertLog]
  /// with some or all fields replaced by the given arguments.
  @_isc.useResult
  @override
  AlertLog copyWith({
    Object? id = _Undefined,
    String? timestamp,
    String? threatType,
    String? deviceId,
    String? state,
  }) {
    return AlertLog(
      id: id is int? ? id : this.id,
      timestamp: timestamp ?? this.timestamp,
      threatType: threatType ?? this.threatType,
      deviceId: deviceId ?? this.deviceId,
      state: state ?? this.state,
    );
  }
}
