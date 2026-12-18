from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import sqlite_recovery as recovery_module  # noqa: E402
from sqlite_recovery import RecoveryError, create_backup, restore_backup, verify_backup  # noqa: E402


def make_database(path: Path) -> None:
    with sqlite3.connect(path) as connection:
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("CREATE TABLE ticks (symbol TEXT, price REAL)")
        connection.executemany(
            "INSERT INTO ticks VALUES (?, ?)",
            [("BTCUSDT", 42000.5), ("ETHUSDT", 2200.25)],
        )
        connection.commit()


def test_backup_verify_and_restore_round_trip(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    backup = tmp_path / "archives" / "source.backup.sqlite3"
    target = tmp_path / "recovered" / "restored.sqlite3"
    make_database(source)

    metadata = create_backup(source, backup)
    assert metadata["integrity_check"] == "ok"
    assert metadata["method"] == "sqlite3.Connection.backup"
    assert verify_backup(backup)["sha256"] == metadata["sha256"]

    result = restore_backup(backup, target)
    assert result["integrity_check"] == "ok"
    assert result["restored_sha256"]
    with sqlite3.connect(target) as connection:
        rows = connection.execute("SELECT symbol, price FROM ticks ORDER BY symbol").fetchall()
    assert rows == [("BTCUSDT", 42000.5), ("ETHUSDT", 2200.25)]


def test_backup_refuses_overwrite(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    make_database(source)
    create_backup(source, backup)
    with pytest.raises(RecoveryError, match="refusing to overwrite"):
        create_backup(source, backup)


def test_restore_refuses_existing_target(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    target = tmp_path / "existing.sqlite3"
    make_database(source)
    create_backup(source, backup)
    target.write_bytes(b"do not replace")
    with pytest.raises(RecoveryError, match="refusing to overwrite"):
        restore_backup(backup, target)
    assert target.read_bytes() == b"do not replace"


def test_verify_detects_tampering(tmp_path: Path) -> None:
    source = tmp_path / "source.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    make_database(source)
    create_backup(source, backup)
    original_size = backup.stat().st_size
    with backup.open("r+b") as stream:
        stream.seek(original_size // 2)
        original = stream.read(1)
        stream.seek(original_size // 2)
        stream.write(bytes([original[0] ^ 0x01]))
    assert backup.stat().st_size == original_size
    with pytest.raises(RecoveryError, match="SHA-256"):
        verify_backup(backup)


def test_missing_source_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(RecoveryError, match="does not exist"):
        create_backup(tmp_path / "missing.sqlite3", tmp_path / "backup.sqlite3")


def test_atomic_publish_refuses_racing_destination(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    staged = tmp_path / "staged.sqlite3"
    destination = tmp_path / "destination.sqlite3"
    staged.write_bytes(b"completed backup")
    sentinel = b"created by competing process"

    def competing_create(source: Path, target: Path) -> None:
        target.write_bytes(sentinel)
        raise FileExistsError(target)

    monkeypatch.setattr(recovery_module.os, "link", competing_create)
    with pytest.raises(RecoveryError, match="appeared during publication"):
        recovery_module._publish_no_replace(staged, destination)

    assert destination.read_bytes() == sentinel
    assert staged.read_bytes() == b"completed backup"
