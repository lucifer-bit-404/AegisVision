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
import 'dart:async' as _ida;
import 'package:serverpod/serverpod.dart' as _is;

abstract class AlertLog
    implements _is.TableRow<int?>, _is.ProtocolSerialization {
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

  static final t = AlertLogTable();

  static const db = AlertLogRepository._();

  @override
  int? id;

  String timestamp;

  String threatType;

  String deviceId;

  String state;

  @override
  _is.Table<int?> get table => t;

  /// Returns a shallow copy of this [AlertLog]
  /// with some or all fields replaced by the given arguments.
  @_is.useResult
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

  static AlertLogInclude include() {
    return AlertLogInclude._();
  }

  static AlertLogIncludeList includeList({
    _is.WhereExpressionBuilder<AlertLogTable>? where,
    int? limit,
    int? offset,
    _is.OrderByBuilder<AlertLogTable>? orderBy,
    _is.OrderByListBuilder<AlertLogTable>? orderByList,
    AlertLogInclude? include,
  }) {
    return AlertLogIncludeList._(
      where: where,
      limit: limit,
      offset: offset,
      orderBy: orderBy?.call(AlertLog.t),
      orderByList: orderByList?.call(AlertLog.t),
      include: include,
    );
  }

  @override
  String toString() {
    return _is.SerializationManager.encode(this);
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
  @_is.useResult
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

class AlertLogUpdateTable extends _is.UpdateTable<AlertLogTable> {
  AlertLogUpdateTable(super.table);

  _is.ColumnValue<String, String> timestamp(String value) => _is.ColumnValue(
    table.timestamp,
    value,
  );

  _is.ColumnValue<String, String> threatType(String value) => _is.ColumnValue(
    table.threatType,
    value,
  );

  _is.ColumnValue<String, String> deviceId(String value) => _is.ColumnValue(
    table.deviceId,
    value,
  );

  _is.ColumnValue<String, String> state(String value) => _is.ColumnValue(
    table.state,
    value,
  );
}

class AlertLogTable extends _is.Table<int?> {
  AlertLogTable({super.tableRelation}) : super(tableName: 'aegis_alert_log') {
    updateTable = AlertLogUpdateTable(this);
    timestamp = _is.ColumnString(
      'timestamp',
      this,
    );
    threatType = _is.ColumnString(
      'threatType',
      this,
    );
    deviceId = _is.ColumnString(
      'deviceId',
      this,
    );
    state = _is.ColumnString(
      'state',
      this,
    );
  }

  late final AlertLogUpdateTable updateTable;

  late final _is.ColumnString timestamp;

  late final _is.ColumnString threatType;

  late final _is.ColumnString deviceId;

  late final _is.ColumnString state;

  @override
  List<_is.Column> get columns => [
    id,
    timestamp,
    threatType,
    deviceId,
    state,
  ];
}

class AlertLogInclude extends _is.IncludeObject {
  AlertLogInclude._();

  @override
  Map<String, _is.Include?> get includes => {};

  @override
  _is.Table<int?> get table => AlertLog.t;
}

class AlertLogIncludeList extends _is.IncludeList {
  AlertLogIncludeList._({
    _is.WhereExpressionBuilder<AlertLogTable>? where,
    super.limit,
    super.offset,
    super.orderBy,
    super.orderByList,
    super.include,
  }) {
    super.where = where?.call(AlertLog.t);
  }

  @override
  Map<String, _is.Include?> get includes => include?.includes ?? {};

  @override
  _is.Table<int?> get table => AlertLog.t;
}

class AlertLogRepository {
  const AlertLogRepository._();

  /// Returns a list of [AlertLog]s matching the given query parameters.
  ///
  /// Use [where] to specify which items to include in the return value.
  /// If none is specified, all items will be returned.
  ///
  /// To specify the order of the items use [orderBy] or [orderByList]
  /// when sorting by multiple columns.
  ///
  /// The maximum number of items can be set by [limit]. If no limit is set,
  /// all items matching the query will be returned.
  ///
  /// [offset] defines how many items to skip, after which [limit] (or all)
  /// items are read from the database.
  ///
  /// ```dart
  /// var persons = await Persons.db.find(
  ///   session,
  ///   where: (t) => t.lastName.equals('Jones'),
  ///   orderBy: (t) => t.firstName,
  ///   limit: 100,
  /// );
  /// ```
  Future<List<AlertLog>> find(
    _is.DatabaseSession session, {
    _is.WhereExpressionBuilder<AlertLogTable>? where,
    int? limit,
    int? offset,
    _is.OrderByBuilder<AlertLogTable>? orderBy,
    _is.OrderByListBuilder<AlertLogTable>? orderByList,
    _is.Transaction? transaction,
    _is.LockMode? lockMode,
    _is.LockBehavior? lockBehavior,
  }) async {
    return session.db.find<AlertLog>(
      where: where?.call(AlertLog.t),
      orderBy: orderBy?.call(AlertLog.t),
      orderByList: orderByList?.call(AlertLog.t),
      limit: limit,
      offset: offset,
      transaction: transaction,
      lockMode: lockMode,
      lockBehavior: lockBehavior,
    );
  }

  /// Emits [AlertLog]s matching the given query parameters every time the
  /// source tables are modified.
  ///
  /// Use [where] to specify which items to include in the return value.
  /// If none is specified, all items will be returned.
  ///
  /// To specify the order of the items use [orderBy] or [orderByList]
  /// when sorting by multiple columns.
  ///
  /// The maximum number of items can be set by [limit]. If no limit is set,
  /// all items matching the query will be returned.
  ///
  /// [offset] defines how many items to skip, after which [limit] (or all)
  /// items are read from the database.
  ///
  /// Use [throttle] to specify the minimum interval between queries. It can
  /// also be set to `null`, in which case the stream will only be throttled
  /// when its subscription is paused.
  ///
  /// Source tables are collected from the queried table, [where], [orderBy],
  /// [orderByList], and the [include] graph. [alsoTriggerOnTables] is added
  /// to that set. Pass [Table] instances such as `AlertLog.t`.
  ///
  /// Raw [Expression] SQL is not inspected. Tables referenced only in raw
  /// SQL must be passed via [alsoTriggerOnTables].
  ///
  /// The stream always reads committed state and never joins an ambient
  /// [Transaction]. Emissions for a write fire after that write commits.
  ///
  /// Currently only supported on SQLite. Calling this method on PostgreSQL
  /// throws an [UnsupportedError].
  ///
  /// ```dart
  /// var subscription = Persons.db.watch(
  ///   session,
  ///   where: (t) => t.lastName.equals('Jones'),
  ///   orderBy: (t) => t.firstName,
  ///   limit: 100,
  /// ).listen((persons) {
  ///   // Handle the latest matching rows.
  /// });
  /// ```
  _ida.Stream<List<AlertLog>> watch(
    _is.DatabaseSession session, {
    _is.WhereExpressionBuilder<AlertLogTable>? where,
    int? limit,
    int? offset,
    _is.OrderByBuilder<AlertLogTable>? orderBy,
    _is.OrderByListBuilder<AlertLogTable>? orderByList,
    Duration? throttle = const Duration(milliseconds: 30),
    Iterable<_is.Table>? alsoTriggerOnTables,
  }) {
    return session.db.watch<AlertLog>(
      where: where?.call(AlertLog.t),
      orderBy: orderBy?.call(AlertLog.t),
      orderByList: orderByList?.call(AlertLog.t),
      limit: limit,
      offset: offset,
      throttle: throttle,
      alsoTriggerOnTables: alsoTriggerOnTables,
    );
  }

  /// Returns the first matching [AlertLog] matching the given query parameters.
  ///
  /// Use [where] to specify which items to include in the return value.
  /// If none is specified, all items will be returned.
  ///
  /// To specify the order use [orderBy] or [orderByList]
  /// when sorting by multiple columns.
  ///
  /// [offset] defines how many items to skip, after which the next one will be picked.
  ///
  /// ```dart
  /// var youngestPerson = await Persons.db.findFirstRow(
  ///   session,
  ///   where: (t) => t.lastName.equals('Jones'),
  ///   orderBy: (t) => t.age,
  /// );
  /// ```
  Future<AlertLog?> findFirstRow(
    _is.DatabaseSession session, {
    _is.WhereExpressionBuilder<AlertLogTable>? where,
    int? offset,
    _is.OrderByBuilder<AlertLogTable>? orderBy,
    _is.OrderByListBuilder<AlertLogTable>? orderByList,
    _is.Transaction? transaction,
    _is.LockMode? lockMode,
    _is.LockBehavior? lockBehavior,
  }) async {
    return session.db.findFirstRow<AlertLog>(
      where: where?.call(AlertLog.t),
      orderBy: orderBy?.call(AlertLog.t),
      orderByList: orderByList?.call(AlertLog.t),
      offset: offset,
      transaction: transaction,
      lockMode: lockMode,
      lockBehavior: lockBehavior,
    );
  }

  /// Finds a single [AlertLog] by its [id] or null if no such row exists.
  Future<AlertLog?> findById(
    _is.DatabaseSession session,
    int id, {
    _is.Transaction? transaction,
    _is.LockMode? lockMode,
    _is.LockBehavior? lockBehavior,
  }) async {
    return session.db.findById<AlertLog>(
      id,
      transaction: transaction,
      lockMode: lockMode,
      lockBehavior: lockBehavior,
    );
  }

  /// Inserts all [AlertLog]s in the list and returns the inserted rows.
  ///
  /// The returned [AlertLog]s will have their `id` fields set.
  ///
  /// This is an atomic operation, meaning that if one of the rows fails to
  /// insert, none of the rows will be inserted.
  ///
  /// If [ignoreConflicts] is set to `true`, rows that conflict with existing
  /// rows are silently skipped, and only the successfully inserted rows are
  /// returned.
  ///
  /// If [noReturn] is set to `true`, the inserted rows are not read back from
  /// the database and an empty list is returned. This avoids the overhead of
  /// transferring and deserializing the rows when the result is not needed.
  Future<List<AlertLog>> insert(
    _is.DatabaseSession session,
    List<AlertLog> rows, {
    _is.Transaction? transaction,
    bool ignoreConflicts = false,
    bool noReturn = false,
  }) async {
    return session.db.insert<AlertLog>(
      rows,
      transaction: transaction,
      ignoreConflicts: ignoreConflicts,
      noReturn: noReturn,
    );
  }

  /// Inserts a single [AlertLog] and returns the inserted row.
  ///
  /// The returned [AlertLog] will have its `id` field set.
  Future<AlertLog> insertRow(
    _is.DatabaseSession session,
    AlertLog row, {
    _is.Transaction? transaction,
  }) async {
    return session.db.insertRow<AlertLog>(
      row,
      transaction: transaction,
    );
  }

  /// Upserts all [AlertLog]s in the list and returns the resulting rows.
  ///
  /// If a row conflicts on the given [conflictColumns], the existing row is
  /// updated with the new values. Otherwise, a new row is inserted.
  ///
  /// If [updateColumns] is provided, only those columns will be updated on
  /// conflict. If null, all non-conflict, non-id columns are updated.
  ///
  /// If [updateWhere] is provided, the update only applies to rows matching the
  /// given expression. Conflicting rows that don't match are skipped and not
  /// returned, so the resulting list may be shorter than [rows].
  ///
  /// The returned [AlertLog]s will have their `id` fields set.
  ///
  /// This is an atomic operation, meaning that if one of the rows fails,
  /// none of the rows will be affected.
  ///
  /// If [noReturn] is set to `true`, the resulting rows are not read back from
  /// the database and an empty list is returned. This avoids the overhead of
  /// transferring and deserializing the rows when the result is not needed.
  Future<List<AlertLog>> upsert(
    _is.DatabaseSession session,
    List<AlertLog> rows, {
    required _is.ColumnSelections<AlertLogTable> conflictColumns,
    _is.ColumnSelections<AlertLogTable>? updateColumns,
    _is.WhereExpressionBuilder<AlertLogTable>? updateWhere,
    _is.Transaction? transaction,
    bool noReturn = false,
  }) async {
    return session.db.upsert<AlertLog>(
      rows,
      conflictColumns: conflictColumns(AlertLog.t),
      updateColumns: updateColumns?.call(AlertLog.t),
      updateWhere: updateWhere?.call(AlertLog.t),
      transaction: transaction,
      noReturn: noReturn,
    );
  }

  /// Upserts a single [AlertLog] and returns the resulting row.
  ///
  /// If the row conflicts on the given [conflictColumns], the existing row is
  /// updated. Otherwise, a new row is inserted.
  ///
  /// If [updateColumns] is provided, only those columns will be updated on
  /// conflict. If null, all non-conflict, non-id columns are updated.
  ///
  /// If [updateWhere] is provided, the update only applies when the existing
  /// row matches the expression. Returns `null` if no row was affected — for
  /// example when [updateWhere] does not match the conflicting row.
  ///
  /// The returned [AlertLog] will have its `id` field set.
  Future<AlertLog?> upsertRow(
    _is.DatabaseSession session,
    AlertLog row, {
    required _is.ColumnSelections<AlertLogTable> conflictColumns,
    _is.ColumnSelections<AlertLogTable>? updateColumns,
    _is.WhereExpressionBuilder<AlertLogTable>? updateWhere,
    _is.Transaction? transaction,
  }) async {
    return session.db.upsertRow<AlertLog>(
      row,
      conflictColumns: conflictColumns(AlertLog.t),
      updateColumns: updateColumns?.call(AlertLog.t),
      updateWhere: updateWhere?.call(AlertLog.t),
      transaction: transaction,
    );
  }

  /// Updates all [AlertLog]s in the list and returns the updated rows. If
  /// [columns] is provided, only those columns will be updated. Defaults to
  /// all columns.
  /// This is an atomic operation, meaning that if one of the rows fails to
  /// update, none of the rows will be updated.
  ///
  /// If [noReturn] is set to `true`, the updated rows are not read back from
  /// the database and an empty list is returned. This avoids the overhead of
  /// transferring and deserializing the rows when the result is not needed.
  Future<List<AlertLog>> update(
    _is.DatabaseSession session,
    List<AlertLog> rows, {
    _is.ColumnSelections<AlertLogTable>? columns,
    _is.Transaction? transaction,
    bool noReturn = false,
  }) async {
    return session.db.update<AlertLog>(
      rows,
      columns: columns?.call(AlertLog.t),
      transaction: transaction,
      noReturn: noReturn,
    );
  }

  /// Updates a single [AlertLog]. The row needs to have its id set.
  /// Optionally, a list of [columns] can be provided to only update those
  /// columns. Defaults to all columns.
  Future<AlertLog> updateRow(
    _is.DatabaseSession session,
    AlertLog row, {
    _is.ColumnSelections<AlertLogTable>? columns,
    _is.Transaction? transaction,
  }) async {
    return session.db.updateRow<AlertLog>(
      row,
      columns: columns?.call(AlertLog.t),
      transaction: transaction,
    );
  }

  /// Updates a single [AlertLog] by its [id] with the specified [columnValues].
  /// Returns the updated row or null if no row with the given id exists.
  Future<AlertLog?> updateById(
    _is.DatabaseSession session,
    int id, {
    required _is.ColumnValueListBuilder<AlertLogUpdateTable> columnValues,
    _is.Transaction? transaction,
  }) async {
    return session.db.updateById<AlertLog>(
      id,
      columnValues: columnValues(AlertLog.t.updateTable),
      transaction: transaction,
    );
  }

  /// Updates all [AlertLog]s matching the [where] expression with the specified [columnValues].
  /// Returns the list of updated rows.
  ///
  /// If [noReturn] is set to `true`, the updated rows are not read back from
  /// the database and an empty list is returned. This avoids the overhead of
  /// transferring and deserializing the rows when the result is not needed.
  Future<List<AlertLog>> updateWhere(
    _is.DatabaseSession session, {
    required _is.ColumnValueListBuilder<AlertLogUpdateTable> columnValues,
    required _is.WhereExpressionBuilder<AlertLogTable> where,
    int? limit,
    int? offset,
    _is.OrderByBuilder<AlertLogTable>? orderBy,
    _is.OrderByListBuilder<AlertLogTable>? orderByList,
    _is.Transaction? transaction,
    bool noReturn = false,
  }) async {
    return session.db.updateWhere<AlertLog>(
      columnValues: columnValues(AlertLog.t.updateTable),
      where: where(AlertLog.t),
      limit: limit,
      offset: offset,
      orderBy: orderBy?.call(AlertLog.t),
      orderByList: orderByList?.call(AlertLog.t),
      transaction: transaction,
      noReturn: noReturn,
    );
  }

  /// Deletes all [AlertLog]s in the list and returns the deleted rows.
  ///
  /// To specify the order of the returned rows use [orderBy] or [orderByList]
  /// when sorting by multiple columns.
  ///
  /// This is an atomic operation, meaning that if one of the rows fail to
  /// be deleted, none of the rows will be deleted.
  ///
  /// If [noReturn] is set to `true`, the deleted rows are not read back from
  /// the database and an empty list is returned. This avoids the overhead of
  /// transferring and deserializing the rows when the result is not needed.
  Future<List<AlertLog>> delete(
    _is.DatabaseSession session,
    List<AlertLog> rows, {
    _is.OrderByBuilder<AlertLogTable>? orderBy,
    _is.OrderByListBuilder<AlertLogTable>? orderByList,
    _is.Transaction? transaction,
    bool noReturn = false,
  }) async {
    return session.db.delete<AlertLog>(
      rows,
      orderBy: orderBy?.call(AlertLog.t),
      orderByList: orderByList?.call(AlertLog.t),
      transaction: transaction,
      noReturn: noReturn,
    );
  }

  /// Deletes a single [AlertLog].
  Future<AlertLog> deleteRow(
    _is.DatabaseSession session,
    AlertLog row, {
    _is.Transaction? transaction,
  }) async {
    return session.db.deleteRow<AlertLog>(
      row,
      transaction: transaction,
    );
  }

  /// Deletes all rows matching the [where] expression.
  ///
  /// To specify the order of the returned rows use [orderBy] or [orderByList]
  /// when sorting by multiple columns.
  ///
  /// If [noReturn] is set to `true`, the deleted rows are not read back from
  /// the database and an empty list is returned. This avoids the overhead of
  /// transferring and deserializing the rows when the result is not needed.
  Future<List<AlertLog>> deleteWhere(
    _is.DatabaseSession session, {
    required _is.WhereExpressionBuilder<AlertLogTable> where,
    _is.OrderByBuilder<AlertLogTable>? orderBy,
    _is.OrderByListBuilder<AlertLogTable>? orderByList,
    _is.Transaction? transaction,
    bool noReturn = false,
  }) async {
    return session.db.deleteWhere<AlertLog>(
      where: where(AlertLog.t),
      orderBy: orderBy?.call(AlertLog.t),
      orderByList: orderByList?.call(AlertLog.t),
      transaction: transaction,
      noReturn: noReturn,
    );
  }

  /// Counts the number of rows matching the [where] expression. If omitted,
  /// will return the count of all rows in the table.
  Future<int> count(
    _is.DatabaseSession session, {
    _is.WhereExpressionBuilder<AlertLogTable>? where,
    int? limit,
    _is.Transaction? transaction,
  }) async {
    return session.db.count<AlertLog>(
      where: where?.call(AlertLog.t),
      limit: limit,
      transaction: transaction,
    );
  }

  /// Acquires row-level locks on [AlertLog] rows matching the [where] expression.
  Future<void> lockRows(
    _is.DatabaseSession session, {
    required _is.WhereExpressionBuilder<AlertLogTable> where,
    required _is.LockMode lockMode,
    required _is.Transaction transaction,
    _is.LockBehavior lockBehavior = _is.LockBehavior.wait,
  }) async {
    return session.db.lockRows<AlertLog>(
      where: where(AlertLog.t),
      lockMode: lockMode,
      lockBehavior: lockBehavior,
      transaction: transaction,
    );
  }
}
