#!/usr/bin/env python3
"""Auditable SQLite online backup, verification, and staged restore utility.

This utility never deletes a source database or overwrites an existing backup
or restore target. It uses SQLite's backup API so committed WAL content is
included consistently.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote


MANIFEST_SUFFIX = ".manifest.json"
MANIFEST_VERSION = 1


class RecoveryError(RuntimeError):
    """Raised when a backup or restore cannot be safely completed."""


def _manifest_path(backup_path: Path) -> Path:
    return Path(str(backup_path) + MANIFEST_SUFFIX)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _integrity_check(connection: sqlite3.Connection) -> None:
    rows = connection.execute("PRAGMA integrity_check").fetchall()
    if rows != [("ok",)]:
        raise RecoveryError(f"SQLite integrity_check failed: {rows[:10]!r}")


def _open_readonly(path: Path) -> sqlite3.Connection:
    # URI mode=ro prevents accidental writes; quote special URI characters.
    uri_path = quote(path.resolve().as_posix(), safe="/:")
    uri = f"file:{uri_path}?mode=ro"
    try:
        return sqlite3.connect(uri, uri=True, timeout=30)
    except sqlite3.Error as exc:
        raise RecoveryError(f"Cannot open SQLite database read-only: {path.name}") from exc


def _publish_no_replace(staged: Path, destination: Path) -> None:
    """Atomically publish a completed same-filesystem file without clobbering.

    os.link is an atomic create-if-absent operation. If the filesystem does not
    support hard links, fail closed rather than falling back to replace().
    """
    try:
        os.link(staged, destination)
    except FileExistsError as exc:
        raise RecoveryError(
            f"Destination appeared during publication; refusing to overwrite: {destination}"
        ) from exc
    staged.unlink()


def _write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    staged = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\\n") as stream:
            json.dump(payload, stream, indent=2, sort_keys=True)
            stream.write("\\n")
            stream.flush()
            os.fsync(stream.fileno())
        _publish_no_replace(staged, path)
    except Exception:
        try:
            staged.unlink()
        except FileNotFoundError:
            pass
        raise
def _online_copy(source: Path, staged: Path) -> None:
    source_db = _open_readonly(source)
    try:
        _integrity_check(source_db)
        destination_db = sqlite3.connect(staged, timeout=30)
        try:
            source_db.backup(destination_db, pages=256, sleep=0.05)
            _integrity_check(destination_db)
        finally:
            destination_db.close()
    finally:
        source_db.close()


def create_backup(source: Path, destination: Path) -> dict[str, Any]:
    source, destination = source.resolve(), destination.resolve()
    if not source.is_file():
        raise RecoveryError(f"Source database does not exist: {source}")
    if destination.exists() or _manifest_path(destination).exists():
        raise RecoveryError("Backup destination or its manifest already exists; refusing to overwrite.")
    destination.parent.mkdir(parents=True, exist_ok=True)

    fd, staged_name = tempfile.mkstemp(prefix=f".{destination.name}.", suffix=".staging", dir=destination.parent)
    os.close(fd)
    staged = Path(staged_name)
    try:
        _online_copy(source, staged)
        metadata = {
            "manifest_version": MANIFEST_VERSION,
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "backup_file": destination.name,
            "source_basename": source.name,
            "size_bytes": staged.stat().st_size,
            "sha256": _sha256(staged),
            "sqlite_version": sqlite3.sqlite_version,
            "integrity_check": "ok",
            "method": "sqlite3.Connection.backup",
        }
        _publish_no_replace(staged, destination)
        _write_json_atomic(_manifest_path(destination), metadata)
        return metadata
    except Exception:
        try:
            staged.unlink()
        except FileNotFoundError:
            pass
        # If manifest writing failed after the backup rename, retain the
        # database as evidence; verification will refuse it without a manifest.
        raise


def verify_backup(backup: Path) -> dict[str, Any]:
    backup = backup.resolve()
    manifest_path = _manifest_path(backup)
    if not backup.is_file() or not manifest_path.is_file():
        raise RecoveryError("Backup file or manifest is missing.")
    try:
        metadata = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RecoveryError("Backup manifest is unreadable.") from exc

    if metadata.get("manifest_version") != MANIFEST_VERSION:
        raise RecoveryError("Unsupported backup manifest version.")
    if metadata.get("backup_file") != backup.name:
        raise RecoveryError("Manifest filename does not match backup.")
    if metadata.get("size_bytes") != backup.stat().st_size:
        raise RecoveryError("Backup size does not match manifest.")
    if metadata.get("sha256") != _sha256(backup):
        raise RecoveryError("Backup SHA-256 does not match manifest.")

    connection = _open_readonly(backup)
    try:
        _integrity_check(connection)
    finally:
        connection.close()
    return metadata


def restore_backup(backup: Path, target: Path) -> dict[str, Any]:
    backup, target = backup.resolve(), target.resolve()
    metadata = verify_backup(backup)
    if target.exists():
        raise RecoveryError(f"Restore target already exists; refusing to overwrite: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)

    fd, staged_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".restore-staging", dir=target.parent)
    os.close(fd)
    staged = Path(staged_name)
    try:
        _online_copy(backup, staged)
        # Re-open and verify the staged copy before making it visible.
        connection = _open_readonly(staged)
        try:
            _integrity_check(connection)
        finally:
            connection.close()
        _publish_no_replace(staged, target)
    except Exception:
        try:
            staged.unlink()
        except FileNotFoundError:
            pass
        raise

    return {
        "restored_to": str(target),
        "backup_sha256": metadata["sha256"],
        "restored_sha256": _sha256(target),
        "integrity_check": "ok",
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    backup = subparsers.add_parser("backup", help="Create a consistent online backup and SHA-256 manifest.")
    backup.add_argument("--source", type=Path, required=True)
    backup.add_argument("--destination", type=Path, required=True)

    verify = subparsers.add_parser("verify", help="Verify manifest, SHA-256, and SQLite integrity.")
    verify.add_argument("--backup", type=Path, required=True)

    restore = subparsers.add_parser("restore", help="Restore to a new target path; existing targets are never overwritten.")
    restore.add_argument("--backup", type=Path, required=True)
    restore.add_argument("--target", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "backup":
            result = create_backup(args.source, args.destination)
        elif args.command == "verify":
            result = verify_backup(args.backup)
        else:
            result = restore_backup(args.backup, args.target)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (RecoveryError, OSError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
