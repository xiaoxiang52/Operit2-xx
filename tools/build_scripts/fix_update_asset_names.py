#!/usr/bin/env python3
"""Idempotent: align in-app updater asset names with ayagent release artifacts.

release_artifacts.py produces `ayagent-<product>-<platform>-<arch>...` assets,
while upstream GithubReleaseUtil.rs still validates/expects `operit2-...`.
Both sides must agree or in-app updates from the fork Release will never match.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "core/crates/foundation/util/src/GithubReleaseUtil.rs"


def main() -> None:
    text = TARGET.read_text(encoding="utf-8")
    changed = text.count("operit2-")
    if changed:
        text = text.replace("operit2-", "ayagent-")
        TARGET.write_text(text, encoding="utf-8")
    assert "operit2-" not in TARGET.read_text(encoding="utf-8"), "stale operit2- asset prefix"
    assert 'starts_with("ayagent-")' in TARGET.read_text(encoding="utf-8"), "asset prefix validator missing"
    print(f"[update-assets] ok {TARGET.relative_to(ROOT)}: replaced {changed} occurrences -> ayagent-")


if __name__ == "__main__":
    main()
