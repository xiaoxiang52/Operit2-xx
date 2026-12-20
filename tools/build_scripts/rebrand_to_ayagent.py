#!/usr/bin/env python3
"""Rebrand Operit2 -> 安阳字都 / ayagent as a fully independent application.

Idempotent and assertion-based. Run from anywhere; paths are repo-relative.

Goals:
  * Visible text (Chinese): 字都智能体 -> 安阳字都; user-facing Operit2 -> 安阳字都
  * English identifiers -> ayagent: install dir, exe/process, data dirs,
    Android applicationId/namespace, macOS bundle id, registry keys,
    MSI UpgradeCode, release asset prefix.
  * Independent install: new UpgradeCode + new registry keys so the MSI is not
    seen as an upgrade of Operit2 and cannot overwrite it.

Preserved on purpose (must NOT be changed):
  * Class names / imports / API symbols (OperitKeepAlive, OperitTheme, ...)
  * GitHub update repos (Operit2 / Operit2-nightly) - handled separately once
    the user's fork coordinates are known.
  * Internal virtual paths (.operit, /operitapp, /data/user/0/...) that are
    protocol/runtime-layout constants, not user-visible brand strings.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

# (relative path, old, new, expected_count)
# expected_count is the number of occurrences expected in the ORIGINAL file;
# the script is idempotent because once replaced, old no longer appears and we
# verify the new string is present instead.
REPLACEMENTS = [
    # ---------- Windows installer: Package.wxs ----------
    ("tools/release/windows-installer/Package.wxs",
     'UpgradeCode="A60B4E40-8A60-4BCD-AB33-DA7D939E436D"',
     'UpgradeCode="6E7B3D34-98E1-464A-B38D-6665A536244E"', 1),
    ("tools/release/windows-installer/Package.wxs",
     'Key="Software\\Operit\\Operit2\\Installer"',
     'Key="Software\\Anyang\\ayagent\\Installer"', 3),
    ("tools/release/windows-installer/Package.wxs",
     '<Directory Id="INSTALLFOLDER" Name="字都智能体" />',
     '<Directory Id="INSTALLFOLDER" Name="ayagent" />', 1),
    ("tools/release/windows-installer/Package.wxs",
     'Value="https://github.com/AAswordman/Operit2"',
     'Value="https://github.com/xiaoxiang52/Operit2-xx"', 1),

    # ---------- Windows app identity (runner) ----------
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_APP_NAME "Operit2"',
     '#define OPERIT_APP_NAME "ayagent"', 1),
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_APP_DISPLAY_NAME "\\u5B57\\u90FD\\u667A\\u80FD\\u4F53"',
     '#define OPERIT_APP_DISPLAY_NAME "\\u5B89\\u9633\\u5B57\\u90FD"', 1),
    # Independent URL protocol / taskbar grouping / debug identity.
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_APP_NAME "Operit2 Debug"',
     '#define OPERIT_APP_NAME "ayagent Debug"', 1),
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_APP_USER_MODEL_ID "app.operit.operit2.debug"',
     '#define OPERIT_APP_USER_MODEL_ID "app.ayagent.ayagent.debug"', 1),
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_APP_USER_MODEL_ID "app.operit.operit2"',
     '#define OPERIT_APP_USER_MODEL_ID "app.ayagent.ayagent"', 1),
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_URI_SCHEME "operit2-debug"',
     '#define OPERIT_URI_SCHEME "ayagent-debug"', 1),
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_URI_SCHEME "operit2"',
     '#define OPERIT_URI_SCHEME "ayagent"', 1),
    ("apps/flutter/app/windows/runner/operit_app_identity.h",
     '#define OPERIT_APP_DISPLAY_NAME "\\u5B57\\u90FD\\u667A\\u80FD\\u4F53 Debug"',
     '#define OPERIT_APP_DISPLAY_NAME "\\u5B89\\u9633\\u5B57\\u90FD Debug"', 1),

    # ---------- Dart display name ----------
    ("apps/flutter/app/lib/core/application/OperitBuildIdentity.dart",
     "'字都智能体 Debug' : '字都智能体'",
     "'安阳字都 Debug' : '安阳字都'", 1),
    ("apps/flutter/app/lib/ui/main/components/DrawerContent.dart",
     "brandName: '字都智能体'",
     "brandName: '安阳字都'", 1),

    # ---------- User-visible English error copy -> Chinese brand ----------
    ("apps/flutter/app/lib/core/errors/UnhandledErrorReporter.dart",
     "Text('Operit2 encountered an error')",
     "Text('安阳字都 遇到错误')", 1),
    ("apps/flutter/app/lib/core/errors/UnhandledErrorReporter.dart",
     "'Operit2 could not start'",
     "'安阳字都 无法启动'", 1),
    ("apps/flutter/app/lib/core/errors/UnhandledErrorReporter.dart",
     "title: '字都智能体'",
     "title: '安阳字都'", 1),

    # ---------- Android: applicationId / namespace (independent install) ----------
    ("apps/flutter/app/android/app/build.gradle.kts",
     'namespace = "app.operit"',
     'namespace = "app.ayagent"', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'applicationId = if (operitExternalRuntime) "app.operit.module" else "app.operit"',
     'applicationId = if (operitExternalRuntime) "app.ayagent.module" else "app.ayagent"', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'manifestPlaceholders["operitAccessibilityPackage"] = "app.operit.accessibility"',
     'manifestPlaceholders["operitAccessibilityPackage"] = "app.ayagent.accessibility"', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'buildConfigField("String", "OPERIT_ACCESSIBILITY_PACKAGE", "\\"app.operit.accessibility\\"")',
     'buildConfigField("String", "OPERIT_ACCESSIBILITY_PACKAGE", "\\"app.ayagent.accessibility\\"")', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'manifestPlaceholders["operitAccessibilityPackage"] = "app.operit.accessibility.debug"',
     'manifestPlaceholders["operitAccessibilityPackage"] = "app.ayagent.accessibility.debug"', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'buildConfigField("String", "OPERIT_ACCESSIBILITY_PACKAGE", "\\"app.operit.accessibility.debug\\"")',
     'buildConfigField("String", "OPERIT_ACCESSIBILITY_PACKAGE", "\\"app.ayagent.accessibility.debug\\"")', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'manifestPlaceholders["operitAppLabel"] = if (operitExternalRuntime) "字都智能体 (模块)" else "字都智能体"',
     'manifestPlaceholders["operitAppLabel"] = if (operitExternalRuntime) "安阳字都 (模块)" else "安阳字都"', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'manifestPlaceholders["operitAppLabel"] = "字都智能体 Debug"',
     'manifestPlaceholders["operitAppLabel"] = "安阳字都 Debug"', 1),
    ("apps/flutter/app/android/app/src/main/res/xml/shortcuts.xml",
     'android:targetPackage="app.operit"',
     'android:targetPackage="app.ayagent"', 1),
    ("apps/flutter/app/android/app/src/main/res/xml/shortcuts.xml",
     'android:targetClass="app.operit.DataRescueActivity"',
     'android:targetClass="app.ayagent.DataRescueActivity"', 1),
    ("apps/flutter/app/android/app/src/debug/res/xml/debug_shortcuts.xml",
     'android:targetPackage="app.operit.debug"',
     'android:targetPackage="app.ayagent.debug"', 1),
    ("apps/flutter/app/android/app/src/debug/res/xml/debug_shortcuts.xml",
     'android:targetClass="app.operit.DataRescueActivity"',
     'android:targetClass="app.ayagent.DataRescueActivity"', 1),

    # ---------- Android companion apps (independent package names) ----------
    ("tools/apps/builtin/android-accessibility/build.gradle.kts",
     'namespace = "app.operit.accessibility"',
     'namespace = "app.ayagent.accessibility"', 1),
    ("tools/apps/builtin/android-accessibility/build.gradle.kts",
     'applicationId = "app.operit.accessibility"',
     'applicationId = "app.ayagent.accessibility"', 1),
    ("tools/apps/builtin/android-shizuku/build.gradle.kts",
     'namespace = "app.operit.embeddedshizuku"',
     'namespace = "app.ayagent.embeddedshizuku"', 1),
    ("tools/apps/builtin/android-ui-server/build.gradle.kts",
     'namespace = "app.operit.uiserver"',
     'namespace = "app.ayagent.uiserver"', 1),
    ("tools/apps/builtin/android-ui-server/build.gradle.kts",
     'applicationId = "app.operit.uiserver"',
     'applicationId = "app.ayagent.uiserver"', 1),

    # ---------- macOS bundle id (independent install) ----------
    ("apps/flutter/app/macos/Runner.xcodeproj/project.pbxproj",
     'PRODUCT_BUNDLE_IDENTIFIER = com.ai.assistance.operit2.RunnerTests;',
     'PRODUCT_BUNDLE_IDENTIFIER = com.ai.assistance.ayagent.RunnerTests;', 3),
    ("apps/flutter/app/macos/Runner.xcodeproj/project.pbxproj",
     'PRODUCT_BUNDLE_IDENTIFIER = com.ai.assistance.operit2.debug;',
     'PRODUCT_BUNDLE_IDENTIFIER = com.ai.assistance.ayagent.debug;', 1),

    # ---------- iOS bundle id (independent install) ----------
    ("apps/flutter/app/ios/Runner.xcodeproj/project.pbxproj",
     'app.operit', 'app.ayagent', 12),
    ("apps/flutter/app/ios/Flutter/DebugIdentity.xcconfig",
     'app.operit.debug', 'app.ayagent.debug', 1),

    # ---------- Data dirs: hosts (Windows/Apple/Linux) ----------
    ("hosts/windows/src/tools/storage/mod.rs",
     'if is_debug_variant() { "Operit2 Debug" } else { "Operit2" }',
     'if is_debug_variant() { "ayagent Debug" } else { "ayagent" }', 1),
    ("hosts/apple/src/tools/storage/mod.rs",
     '"Operit2 Debug"\n    } else {\n        "Operit2"',
     '"ayagent Debug"\n    } else {\n        "ayagent"', 1),
    ("hosts/linux/src/tools/storage/mod.rs",
     '"operit2-debug"\n    } else {\n        "operit2"',
     '"ayagent-debug"\n    } else {\n        "ayagent"', 1),

    # ---------- Windows main exe / process name ----------
    ("apps/flutter/app/windows/CMakeLists.txt",
     'set(BINARY_NAME "operit2")',
     'set(BINARY_NAME "ayagent")', 1),
    ("apps/flutter/app/windows/CMakeLists.txt",
     'project(operit2 LANGUAGES CXX)',
     'project(ayagent LANGUAGES CXX)', 1),
    ("apps/flutter/app/windows/runner/Runner.rc",
     'VALUE "CompanyName", "app.operit" "\\0"',
     'VALUE "CompanyName", "app.ayagent" "\\0"', 1),
    ("apps/flutter/app/windows/runner/Runner.rc",
     'VALUE "InternalName", "operit2" "\\0"',
     'VALUE "InternalName", "ayagent" "\\0"', 1),
    ("apps/flutter/app/windows/runner/Runner.rc",
     'VALUE "LegalCopyright", "Copyright (C) 2026 app.operit. All rights reserved." "\\0"',
     'VALUE "LegalCopyright", "Copyright (C) 2026 app.ayagent. All rights reserved." "\\0"', 1),
    ("apps/flutter/app/windows/runner/Runner.rc",
     'VALUE "OriginalFilename", "operit2.exe" "\\0"',
     'VALUE "OriginalFilename", "ayagent.exe" "\\0"', 1),
    # MSI packaging script: main exe path changed; CLI companions keep old names.
    ("tools/build_scripts/build_windows_msi.py",
     '"operit2.exe", "operit2-cli.exe"', '"ayagent.exe", "operit2-cli.exe"', 1),
    ("tools/build_scripts/build_windows_msi.py",
     'relative == Path("operit2.exe")', 'relative == Path("ayagent.exe")', 1),
    ("tools/build_scripts/build_windows_msi.py",
     'executable_arch(release_dir / "operit2.exe")', 'executable_arch(release_dir / "ayagent.exe")', 1),
    ("tools/build_scripts/build_windows_msi.py",
     'executable_arch(args.release_dir / "operit2.exe")', 'executable_arch(args.release_dir / "ayagent.exe")', 1),

    # Installer process detection + shortcut targets point to the new main exe.
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     'Process.GetProcessesByName("operit2")',
     'Process.GetProcessesByName("ayagent")', 1),
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     '"operit2.exe"', '"ayagent.exe"', 5),

    # ---------- User-visible copy ----------
    ("apps/flutter/app/lib/ui/features/packages/market/PluginCreationIntent.dart",
     "'Operit2 新建 ToolPkg 显式声明 api_version 为 2.0.1；其对 1.0.0 和 1.0.1 的加载支持并不完整。Operit1 完整支持 1.0.0 和 1.0.1，这两个版本主要面向 Android，是旧版 API 形式。'",
     "'安阳字都 新建 ToolPkg 显式声明 api_version 为 2.0.1；其对 1.0.0 和 1.0.1 的加载支持并不完整。旧版完整支持 1.0.0 和 1.0.1，这两个版本主要面向 Android，是旧版 API 形式。'", 1),

    # ---------- Release asset prefix ----------
    ("tools/build_scripts/release_artifacts.py",
     'return f"operit2-{product}-{platform}-{arch}{suffix}-{release_version()}.{extension}"',
     'return f"ayagent-{product}-{platform}-{arch}{suffix}-{release_version()}.{extension}"', 1),

    # ---------- Remaining native crash dialogs / restart mutexes ----------
    # Windows C++ uses MSVC GBK code page: Chinese must be \u-escaped wide chars.
    ("apps/flutter/app/windows/runner/administrator_restart.cpp",
     'L"Local\\\\Operit2.AdminRestart."',
     'L"Local\\\\ayagent.AdminRestart."', 2),
    ("apps/flutter/app/windows/runner/crash_channel.cpp",
     'L"Operit2 has stopped"',
     'L"\\u5B89\\u9633\\u5B57\\u90FD has stopped"', 1),
    ("apps/flutter/app/windows/runner/native_crash_report.cpp",
     'L"Operit2 has stopped"',
     'L"\\u5B89\\u9633\\u5B57\\u90FD has stopped"', 2),
    # Linux crash dialog (UTF-8 source, plain Chinese is fine).
    ("apps/flutter/app/linux/runner/crash_channel.cc",
     '"Operit2 has stopped"',
     '"安阳字都 has stopped"', 1),
    # CLI error banner (Rust, UTF-8 safe).
    ("apps/cli/src/error.rs",
     '"Operit2 has stopped\\n\\n"',
     '"安阳字都 has stopped\\n\\n"', 1),

    # ---------- Update source -> user's fork (xiaoxiang52/Operit2-xx) ----------
    ("core/crates/foundation/util/src/GithubReleaseUtil.rs",
     'const GITHUB_RELEASE_OWNER: &str = "AAswordman";',
     'const GITHUB_RELEASE_OWNER: &str = "xiaoxiang52";', 1),
    ("core/crates/foundation/util/src/GithubReleaseUtil.rs",
     'const GITHUB_RELEASE_REPO: &str = "Operit2";',
     'const GITHUB_RELEASE_REPO: &str = "Operit2-xx";', 1),
    ("core/crates/foundation/util/src/GithubReleaseUtil.rs",
     'const GITHUB_PATCH_REPO: &str = "Operit2-nightly";',
     'const GITHUB_PATCH_REPO: &str = "Operit2-xx";', 1),
    # About screen project link + source subtitle.
    ("apps/flutter/app/lib/ui/features/settings/about/AboutOperitScreen.dart",
     "https://github.com/AAswordman/Operit2'",
     "https://github.com/xiaoxiang52/Operit2-xx'", 1),
    ("apps/flutter/app/lib/ui/features/settings/about/AboutOperitScreen.dart",
     "'github.com/AAswordman/Operit2'",
     "'github.com/xiaoxiang52/Operit2-xx'", 1),
    # Update-source validation tests: the "legitimate source" URLs must match the
    # new fork constants, while foreign/evil sources stay rejected.
    ("core/crates/foundation/util/src/GithubReleaseUtil.rs",
     'https://github.com/AAswordman/Operit2/releases/',
     'https://github.com/xiaoxiang52/Operit2-xx/releases/', 5),
    ("core/crates/foundation/util/src/GithubReleaseUtil.rs",
     'https://github.com/AAswordman/Operit2-nightly/releases/download/v2.0.0/{name}.update.json',
     'https://github.com/xiaoxiang52/Operit2-xx/releases/download/v2.0.0/{name}.update.json', 1),
    ("core/crates/foundation/util/src/GithubReleaseUtil.rs",
     'html_url: "https://github.com/AAswordman/Operit2/releases/tag/v2.0.0-preview.1"',
     'html_url: "https://github.com/xiaoxiang52/Operit2-xx/releases/tag/v2.0.0-preview.1"', 1),
]

# Installer-layer visible text (字都智能体 -> 安阳字都) across installer files.
# These are simple global replacements within the listed files.
TEXT_FILES = [
    "tools/release/windows-installer/Package.wxs",
    "tools/release/windows-installer/README-Windows.txt",
    "tools/release/windows-installer/shared/SetupDiagnostics.cs",
    "tools/release/windows-installer/shared/SetupOperation.cs",
    "tools/release/windows-installer/shared/InstallerApplications.cs",
    "tools/release/windows-installer/shared/UserDataCleanup.cs",
    "tools/release/windows-installer/ui/EmbeddedUI.cs",
    "tools/release/windows-installer/ui/SetupWindow.xaml",
    "tools/release/windows-installer/ui/SetupWindow.xaml.cs",
    "tools/release/windows-installer/cleanup/Program.cs",
    # Localization bundles (arb sources + generated Dart) carry the old brand
    # name across many UI strings compiled into Dart AOT.
    "apps/flutter/app/lib/l10n/app_en.arb",
    "apps/flutter/app/lib/l10n/app_fr.arb",
    "apps/flutter/app/lib/l10n/app_ru.arb",
    "apps/flutter/app/lib/l10n/app_zh.arb",
    "apps/flutter/app/lib/l10n/generated/app_localizations.dart",
    "apps/flutter/app/lib/l10n/generated/app_localizations_en.dart",
    "apps/flutter/app/lib/l10n/generated/app_localizations_fr.dart",
    "apps/flutter/app/lib/l10n/generated/app_localizations_ru.dart",
    "apps/flutter/app/lib/l10n/generated/app_localizations_zh.dart",
    # Remaining user-visible Dart string literals across the UI tree.
    "apps/flutter/app/lib/ui/common/AppToastHost.dart",
    "apps/flutter/app/lib/ui/common/RuntimeBootstrapScreen.dart",
    "apps/flutter/app/lib/ui/features/chat/components/ChatArea.dart",
    "apps/flutter/app/lib/ui/features/chat/components/NewChatIntro.dart",
    "apps/flutter/app/lib/ui/features/chat/components/share/ChatShareImageGenerator.dart",
    "apps/flutter/app/lib/ui/features/chat/components/workspace/browser/userscripts/WorkspaceUserscriptRuntime.dart",
    "apps/flutter/app/lib/ui/features/settings/about/AboutOperitScreen.dart",
    "apps/flutter/app/lib/ui/features/settings/appearance/ChatAppearancePreview.dart",
    "apps/flutter/app/lib/ui/features/settings/appearance/ThemeLivePreviewDialog.dart",
    "apps/flutter/app/lib/ui/features/settings/model/ProviderBillingEditor.dart",
    "apps/flutter/app/lib/ui/main/screens/ScreenRouteRegistry.dart",
    "apps/flutter/app/lib/ui/window/MediaStage.dart",
    # Android resource strings (document roots, core service name).
    "apps/flutter/app/android/app/src/main/res/values/strings.xml",
    "apps/flutter/app/android/app/src/main/res/values-ru/strings.xml",
    "apps/flutter/app/android/app/src/main/res/values-zh/strings.xml",
]


def apply_exact() -> None:
    for rel, old, new, expected in REPLACEMENTS:
        if expected == 0:
            continue  # informational no-op entries
        path = REPO_ROOT / rel
        text = path.read_text(encoding="utf-8")
        count = text.count(old)
        if count == expected:
            path.write_text(text.replace(old, new), encoding="utf-8")
            print(f"[ok] {rel}: replaced {count}x -> {new[:40]}")
        elif count == 0 and new in text:
            print(f"[skip] {rel}: already applied")
        else:
            raise SystemExit(
                f"[FAIL] {rel}: expected {expected} occurrences of {old!r}, found {count}"
            )


def apply_text() -> None:
    for rel in TEXT_FILES:
        path = REPO_ROOT / rel
        if not path.exists():
            print(f"[skip] {rel}: not found")
            continue
        text = path.read_text(encoding="utf-8")
        n = text.count("字都智能体")
        if n:
            path.write_text(text.replace("字都智能体", "安阳字都"), encoding="utf-8")
            print(f"[ok] {rel}: 字都智能体 -> 安阳字都 ({n}x)")


def main() -> None:
    apply_exact()
    apply_text()
    print("=== rebrand_to_ayagent applied ===")


if __name__ == "__main__":
    main()
