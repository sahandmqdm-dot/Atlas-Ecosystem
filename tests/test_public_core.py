import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_public_manifest_contains_only_public_source_components():
    manifest = json.loads((ROOT / "public-core.lock.json").read_text(encoding="utf-8"))
    repositories = manifest["repositories"]
    assert set(repositories) == {"atlas", "chart_analyzer"}
    assert repositories["atlas"]["ref"] == "1387aa05e12cb4e08f1b8005f33bdff42ea615c8"
    assert repositories["chart_analyzer"]["ref"] == "7748792a67568d34d9584d03cf528cfdf8a95ac5"
    assert all(item["url"].startswith("https://github.com/") for item in repositories.values())


def test_private_components_are_explicitly_excluded():
    manifest = json.loads((ROOT / "public-core.lock.json").read_text(encoding="utf-8"))
    assert set(manifest["excluded_private_components"]) == {
        "APEX-Quant",
        "Trading-Market-Data-Contracts",
        "FuturesForecastEngine",
    }


def test_public_manifest_enforces_paper_only_safety():
    safety = json.loads((ROOT / "public-core.lock.json").read_text(encoding="utf-8"))["safety"]
    assert safety == {
        "paper_only": True,
        "dry_run": True,
        "monitoring_only": True,
        "live_trading_enabled": False,
        "execution_authorized": False,
    }


def test_dependency_lock_is_hash_pinned_and_matches_manifest():
    manifest = json.loads((ROOT / "public-core.lock.json").read_text(encoding="utf-8"))
    lock_path = ROOT / manifest["certification"]["dependency_lock"]
    lock_bytes = lock_path.read_bytes()
    assert hashlib.sha256(lock_bytes).hexdigest() == manifest["certification"]["dependency_lock_sha256"]
    assert "--hash=sha256:" in lock_bytes.decode("utf-8")


def test_public_initialization_and_verification_scripts_exist():
    assert (ROOT / "scripts" / "init-public-core.ps1").is_file()
    assert (ROOT / "scripts" / "verify-public-core.ps1").is_file()
