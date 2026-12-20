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
    # Local thirdparty Flutter plugins compiled into the app (package + namespace).
    ("apps/flutter/thirdparty/operit_keep_alive", "**/*.java", "app.operit.keep_alive", "app.ayagent.keep_alive"),
    ("apps/flutter/thirdparty/operit_folder_access", "**/*.java", "app.operit.folder_access", "app.ayagent.folder_access"),
    ("apps/flutter/thirdparty/operit_system_fonts", "**/*.java", "app.operit.system_fonts", "app.ayagent.system_fonts"),
    ("apps/android-module/android", "**/*.kt", "app.operit", "app.ayagent"),
]

# build.gradle namespace declarations for the local plugin modules.
NAMESPACE_FILES = [
    ("apps/flutter/thirdparty/operit_keep_alive/android/build.gradle.kts", 'namespace = "app.operit.keep_alive"', 'namespace = "app.ayagent.keep_alive"'),
    ("apps/flutter/thirdparty/operit_folder_access/android/build.gradle.kts", 'namespace = "app.operit.folder_access"', 'namespace = "app.ayagent.folder_access"'),
    ("apps/flutter/thirdparty/operit_system_fonts/android/build.gradle.kts", 'namespace = "app.operit.system_fonts"', 'namespace = "app.ayagent.system_fonts"'),
    # pubspec android.package drives the generated GeneratedPluginRegistrant.java.
    ("apps/flutter/thirdparty/operit_keep_alive/pubspec.yaml", 'package: app.operit.keep_alive', 'package: app.ayagent.keep_alive'),
    ("apps/flutter/thirdparty/operit_folder_access/pubspec.yaml", 'package: app.operit.folder_access', 'package: app.ayagent.folder_access'),
    ("apps/flutter/thirdparty/operit_system_fonts/pubspec.yaml", 'package: app.operit.system_fonts', 'package: app.ayagent.system_fonts'),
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
    for rel, old, new in NAMESPACE_FILES:
        path = REPO_ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        n = text.count(old)
        if n:
            path.write_text(text.replace(old, new), encoding="utf-8")
            total_files += 1
            total_hits += n
            print(f"[ok] {rel}: {n}x")
    print(f"=== {total_files} files, {total_hits} replacements ===")


if __name__ == "__main__":
    main()
