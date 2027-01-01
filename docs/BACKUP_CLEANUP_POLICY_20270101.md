# ATLAS Data and Backup Preservation Policy

## Non-negotiable preservation

Never delete, rewrite, relocate, truncate, or regenerate authoritative market data, SQLite databases, WAL/SHM files, PIT evidence, raw payload archives, event journals, snapshots, or the only known recoverable copy of any of them.

Preserve the active database and every recovery snapshot unless a separate verified restore exists and an explicit, scoped approval authorizes a specific operation.

## Source and build artifact cleanup

Only reproducible source backups or build artifacts may be considered for cleanup. Before any cleanup:

1. Identify the exact candidate file and its owning project.
2. Compare its full SHA-256 and content against a tracked Git revision.
3. Confirm that the candidate contains no unique source, configuration, runtime state, credentials, or recovery material.
4. Confirm that the candidate is reproducible from the verified source.
5. Record the candidate, evidence, and expected space recovery before removal.

A matching filename, timestamp, or approximate size is not sufficient evidence for deletion.

## SQLite recovery

Use SQLite's online backup API or another transactionally consistent backup mechanism. Restore only to a new staging path; run `PRAGMA integrity_check` and application-level validation; compare row counts, ranges, and checksums where appropriate. Preserve the source until the restored copy is independently validated and separately backed up.

Do not run VACUUM, checkpoint, schema migration, data backfill, or database rewrite as part of source-tree cleanup.

## Public repository boundary

No runtime database, WAL/SHM, market-history dataset, snapshot, event journal, populated environment file, API token, SSH key, log, browser profile, or backup belongs in the public source repository.
