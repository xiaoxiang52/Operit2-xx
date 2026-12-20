#!/usr/bin/env python3
"""Sync Android Kotlin/Java package declarations with the ayagent namespace.

The namespace/applicationId were changed to app.ayagent.* but the Kotlin/Java
source files still declare `package app.operit...` and import `app.operit...`,
which breaks R-class and cross-module references. This script rewrites those
source-level identifiers. Idempotent.

Scope: only .kt/.java files under the Android modules whose namespace changed.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

# (glob root, glob pattern, old prefix, new prefix)
SCOPES = [
    ("apps/flutter/app/android/app/src", "**/*.kt", "app.operit", "app.ayagent"),
    ("apps/flutter/app/android/app/src", "**/*.java", "app.operit", "app.ayagent"),
    ("tools/apps/builtin/android-accessibility/src", "**/*.kt", "app.operit.accessibility", "app.ayagent.accessibility"),
    ("tools/apps/builtin/android-accessibility/src", "**/*.java", "app.operit.accessibility", "app.ayagent.accessibility"),
    ("tools/apps/builtin/android-shizuku/src", "**/*.java", "app.operit.embeddedshizuku", "app.ayagent.embeddedshizuku"),
    ("tools/apps/builtin/android-shizuku/src", "**/*.kt", "app.operit.embeddedshizuku", "app.ayagent.embeddedshizuku"),
    ("tools/apps/builtin/android-ui-server/src", "**/*.java", "app.operit.uiserver", "app.ayagent.uiserver"),
    ("tools/apps/builtin/android-ui-server/src", "**/*.kt", "app.operit.uiserver", "app.ayagent.uiserver"),
    # AIDL contract package + its importers (ui-server, smoke test fixtures).
    ("tools/apps/builtin/android-ui-server/contract", "**/*.aidl", "app.operit.windowserver", "app.ayagent.windowserver"),
    ("tools/apps/builtin/android-ui-server/src", "**/*.java", "app.operit.windowserver", "app.ayagent.windowserver"),
    ("tools/tests/fixtures/android_window_smoke", "**/*.java", "app.operit.windowserver", "app.ayagent.windowserver"),
    ("tools/tests/fixtures/android_video_smoke", "**/*.kt", "app.operit.windowserver", "app.ayagent.windowserver"),
    # All AIDL contract packages (accessibility provider, etc.).
    ("tools/apps/builtin", "**/*.aidl", "app.operit.", "app.ayagent."),
    # Vendored upstream sources + ProGuard rules under companion modules.
    ("tools/apps/builtin/android-shizuku", "**/*.java", "app.operit.embeddedshizuku", "app.ayagent.embeddedshizuku"),
    ("tools/apps/builtin/android-shizuku", "**/*.pro", "app.operit.embeddedshizuku", "app.ayagent.embeddedshizuku"),
    ("tools/apps/builtin/android-accessibility", "**/*.md", "app.operit.accessibility", "app.ayagent.accessibility"),
]


def main() -> None:
    total_files = total_hits = 0
    for root_rel, pattern, old, new in SCOPES:
        root = REPO_ROOT / root_rel
        if not root.exists():
            continue
        for path in root.glob(pattern):
            if "/build/" in path.as_posix() or "\\build\\" in str(path):
                continue
            text = path.read_text(encoding="utf-8")
            n = text.count(old)
            if n == 0:
                continue
            path.write_text(text.replace(old, new), encoding="utf-8")
            total_files += 1
            total_hits += n
            print(f"[ok] {path.relative_to(REPO_ROOT)}: {n}x")
    print(f"=== {total_files} files, {total_hits} replacements ===")


if __name__ == "__main__":
    main()
