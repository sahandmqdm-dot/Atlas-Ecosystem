# SQLite backup and recovery

## Scope and safety
The utility in scripts/sqlite_recovery.py provides a reusable recovery primitive. It does not discover databases, stop application writers, delete old archives, or modify live application databases. Operators must identify the database path, owner, active writers, retention policy, and storage destination before running it.

It uses SQLite's online backup API (Connection.backup) rather than copying a live database file. This is important for databases using WAL mode. The source is opened read-only. Backup and restore destinations must be new paths; the tool refuses to overwrite existing files. Final publication uses an atomic same-filesystem hard-link create-if-absent operation for both database files and manifests. If the filesystem does not support this operation, the tool fails closed rather than falling back to an overwrite-capable rename. Keep staging files and destination paths on the same filesystem (the tool stages beside each destination).

## Commands

Create a consistent backup and adjacent JSON manifest:

```powershell
python scripts/sqlite_recovery.py backup --source 'D:\Atlas\data\research.sqlite3' --destination 'E:\AtlasBackups\research-20261218.sqlite3'
```

Verify manifest, file size, SHA-256, and SQLite integrity:

```powershell
python scripts/sqlite_recovery.py verify --backup 'E:\AtlasBackups\research-20261218.sqlite3'
```

Restore to a NEW staging path; this never overwrites an existing target:

```powershell
python scripts/sqlite_recovery.py restore --backup 'E:\AtlasBackups\research-20261218.sqlite3' --target 'D:\AtlasRestoreTest\research.sqlite3'
```

The adjacent manifest is named <backup-file>.manifest.json. It records UTC creation time, source basename (not its absolute path), byte size, SHA-256, SQLite version, backup method, and the successful PRAGMA integrity_check result.

## Operational runbook

1. Inventory the database and identify its owning process/service.
2. Confirm sufficient free space on the backup volume and that it is not the same failure domain as the source.
3. Create the backup to a new, timestamped destination.
4. Run verify; retain both the database and manifest together.
5. Restore to a new isolated staging directory, never over the production database.
6. Run application-level smoke tests against the restored copy, including schema/version checks and representative read queries.
7. Record source identity, backup SHA-256, restore SHA-256, timestamps, operator, application version, and test results.
8. Only after a separately reviewed retention policy exists may old backups be pruned. This utility intentionally has no delete/prune command.

## Current certification boundary

Automated tests cover round-trip restore, integrity, tamper detection, missing source, ordinary overwrite refusal, and a simulated concurrent destination-creation race. Passing these tests does not certify any Atlas/APEX/ChartAnalyzer database. No live database has been selected, backed up, or restored by this change. A clean-machine recovery drill and application-level validation remain mandatory.