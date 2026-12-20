#!/usr/bin/env python3
"""Rebrand the *installer/distribution layer* visible names from Operit2 to 字都智能体.

This is the second rebrand layer. The first (rebrand_to_zidu.py) covered the
running app's visible names (window title, drawer brand, l10n). This script
covers what the user sees in the installer itself:

  * Windows MSI product name / publisher / install directory / feature title
  * Windows installer UI text, shortcut names, diagnostic log file names
  * Windows README shipped inside the install directory
  * Android launcher label (desktop icon name), notification-access label,
    Android document-root display names, and the bundled accessibility APK name

STRICTLY PRESERVED (internal identifiers — changing them breaks upgrades or
loses user data):

  * MSI UpgradeCode (A60B4E40-...) and all component/product GUIDs
  * Registry keys  Software\\Operit\\Operit2\\Installer  and  Software\\Classes\\operit2
  * Data dirs      %APPDATA%\\Operit2, %LOCALAPPDATA%\\app.operit\\Operit2, ...
  * Credential prefix  Operit2:
  * Process / binary names  operit2.exe, Operit2DataCleanup.exe, operit-core.exe
  * Android applicationId  app.operit  (and all .accessibility suffixes)
  * Official upstream URLs (github.com/AAswordman/Operit2, operit.app)

Idempotent: re-running is safe. Every replacement asserts an exact expected
count, so upstream drift surfaces as a hard error instead of a silent miss.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIN = ROOT / "tools/release/windows-installer"
ANDROID_APP = ROOT / "apps/flutter/app/android/app/src/main"
ACC = ROOT / "tools/apps/builtin/android-accessibility/src/main/res"

# (relative path, old substring, new substring, expected occurrence count)
REPLACEMENTS: list[tuple[str, str, str, int]] = [
    # ---------------- Windows MSI package metadata ----------------
    ("tools/release/windows-installer/Package.wxs",
     '<Package Name="Operit2" Manufacturer="Operit" Language="2052" Codepage="65001"',
     '<Package Name="字都智能体" Manufacturer="字都智能体" Language="2052" Codepage="65001"', 1),
    ("tools/release/windows-installer/Package.wxs",
     'Description="Operit2 $(var.ReleaseVersion) Windows 安装程序"',
     'Description="字都智能体 $(var.ReleaseVersion) Windows 安装程序"', 1),
    ("tools/release/windows-installer/Package.wxs",
     'DowngradeErrorMessage="已安装更新版本的 Operit2，请使用更新的安装包。"',
     'DowngradeErrorMessage="已安装更新版本的 字都智能体，请使用更新的安装包。"', 1),
    ("tools/release/windows-installer/Package.wxs",
     'Message="Operit2 需要 Windows 10 1809 或更新版本的 64 位 Windows。"',
     'Message="字都智能体 需要 Windows 10 1809 或更新版本的 64 位 Windows。"', 1),
    ("tools/release/windows-installer/Package.wxs",
     'Value="Operit2 $(var.ReleaseVersion) · AI 工作空间"',
     'Value="字都智能体 $(var.ReleaseVersion) · AI 工作空间"', 1),
    ("tools/release/windows-installer/Package.wxs",
     '<Directory Id="INSTALLFOLDER" Name="Operit2" />',
     '<Directory Id="INSTALLFOLDER" Name="字都智能体" />', 1),
    ("tools/release/windows-installer/Package.wxs",
     '<Feature Id="Complete" Title="Operit2" Level="1">',
     '<Feature Id="Complete" Title="字都智能体" Level="1">', 1),

    # ---------------- Windows installer UI (XAML) ----------------
    ("tools/release/windows-installer/ui/SetupWindow.xaml",
     'Title="Operit2 安装"', 'Title="字都智能体 安装"', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml",
     '<TextBlock Text="Operit2" FontFamily="Segoe UI"',
     '<TextBlock Text="字都智能体" FontFamily="Segoe UI"', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml",
     'Text="安装 Operit2"', 'Text="安装 字都智能体"', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml",
     'Content="安装 Operit2"', 'Content="安装 字都智能体"', 1),

    # ---------------- Windows installer UI (code-behind) ----------------
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     '"更新 Operit2"', '"更新 字都智能体"', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     'removing ? "卸载 Operit2" : "管理 Operit2"',
     'removing ? "卸载 字都智能体" : "管理 字都智能体"', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     '此安装位置的 Operit2。', '此安装位置的 字都智能体。', 2),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     '例如 D:\\\\Apps\\\\Operit2。', '例如 D:\\\\Apps\\\\字都智能体。', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     'Heading.Text = "卸载 Operit2";', 'Heading.Text = "卸载 字都智能体";', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     'Description = "选择 Operit2 的安装文件夹"',
     'Description = "选择 字都智能体 的安装文件夹"', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     'Title = "Operit2 安装日志与诊断"', 'Title = "字都智能体 安装日志与诊断"', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     '"本机用户数据和 Operit2 凭据已删除。',
     '"本机用户数据和 字都智能体 凭据已删除。', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     '"Operit2 已更新到新版本。', '"字都智能体 已更新到新版本。', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     '"你可以从桌面或开始菜单打开 Operit2。',
     '"你可以从桌面或开始菜单打开 字都智能体。', 1),
    ("tools/release/windows-installer/ui/SetupWindow.xaml.cs",
     '? "完成" : "打开 Operit2"', '? "完成" : "打开 字都智能体"', 1),

    # ---------------- Embedded UI / progress / errors ----------------
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     'Desktop\\\\Operit2-install.log', 'Desktop\\\\字都智能体-install.log', 1),
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     '"Operit2 安装失败"', '"字都智能体 安装失败"', 1),
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     '"Operit2 安装初始化失败："', '"字都智能体 安装初始化失败："', 1),
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     '"Operit2 安装界面无法启动。"', '"字都智能体 安装界面无法启动。"', 1),
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     '"Programs", "Operit2")', '"Programs", "字都智能体")', 1),
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     '"现有 Operit2 安装信息不完整：缺少安装目录。"',
     '"现有 字都智能体 安装信息不完整：缺少安装目录。"', 1),
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     '"正在关闭已运行的 Operit2…"', '"正在关闭已运行的 字都智能体…"', 1),
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     '"Operit2 或相关文件正在使用中。请退出 Operit2 的所有窗口、托盘和后台进程后重新运行安装程序。',
     '"字都智能体 或相关文件正在使用中。请退出 字都智能体 的所有窗口、托盘和后台进程后重新运行安装程序。', 1),

    # ---------------- Non-fatal 1926 rollback-cleanup warning ----------------
    # MSI error 1926 during RollbackCleanup (ACL on D:\Config.Msi\*.rbf) is emitted
    # by the Windows Installer service while removing the OLD product during a
    # major upgrade. The engine continues and the transaction commits; the old
    # ProcessMessage handler treated it as fatal, so Shutdown() reported
    # "operation incomplete" although the new version was fully installed.
    ("tools/release/windows-installer/ui/EmbeddedUI.cs",
     """            if (messageType == InstallMessage.Error || messageType == InstallMessage.FatalExit)
            {
                committed = false;
                int code = record != null && record.FieldCount >= 1 ? record.GetInteger(1) : 0;
                diagnostics.AddFailure(code, record == null ? "Windows Installer 报告致命错误，但未提供错误记录。" : record.ToString());
                window.Dispatcher.Invoke(new Action(window.ShowFailure));
            }""",
     """            if (messageType == InstallMessage.Error || messageType == InstallMessage.FatalExit)
            {
                int code = record != null && record.FieldCount >= 1 ? record.GetInteger(1) : 0;
                string detail = record == null ? "Windows Installer 报告致命错误，但未提供错误记录。" : record.ToString();
                // 1926 during RollbackCleanup is a non-fatal ACL cleanup warning from the
                // Windows Installer service on the rollback scripts (D:\\Config.Msi\\*.rbf).
                // The engine continues and the transaction still commits (InstallFinalize,
                // RegisterProduct and this UI's own RegisterShellEntries all return success).
                // Treating it as a failure makes Shutdown() report "operation incomplete"
                // even though the new version is fully installed. Keep it in the log as a
                // warning for diagnostics, but do not clear committed or show the error UI.
                if (code == 1926 && diagnostics.CurrentAction == "RollbackCleanup"
                    && messageType == InstallMessage.Error)
                {
                    diagnostics.Write("Warning", "错误码：1926（回滚脚本清理，非致命）\\r\\n" + detail);
                    return MessageResult.OK;
                }
                committed = false;
                diagnostics.AddFailure(code, detail);
                window.Dispatcher.Invoke(new Action(window.ShowFailure));
            }""", 1),

    # ---------------- Shared installer logic ----------------
    ("tools/release/windows-installer/shared/SetupOperation.cs",
     '已安装更新版本的 Operit2，请使用更新的安装包。',
     '已安装更新版本的 字都智能体，请使用更新的安装包。', 1),
    ("tools/release/windows-installer/shared/InstallerApplications.cs",
     '无法自动关闭正在运行的 Operit2（系统错误 ',
     '无法自动关闭正在运行的 字都智能体（系统错误 ', 1),
    ("tools/release/windows-installer/shared/InstallerApplications.cs",
     '）。请右键任务栏右下角的 Operit2 图标，选择“退出”，再重新安装。若仍有后台进程，请在任务管理器中结束 Operit2。',
     '）。请右键任务栏右下角的 字都智能体 图标，选择“退出”，再重新安装。若仍有后台进程，请在任务管理器中结束 字都智能体。', 1),

    # ---------------- Diagnostics ----------------
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '"Operit2-setup-"', '"字都智能体-setup-"', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '"Operit2 安装诊断\\r\\n版本："', '"字都智能体 安装诊断\\r\\n版本："', 2),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     'title = "Operit2 还在运行";', 'title = "字都智能体 还在运行";', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '1. 右键任务栏右下角的 Operit2 图标，选择“退出”。\\n2. 仍无法退出时，在任务管理器中结束 Operit2，然后重新安装。',
     '1. 右键任务栏右下角的 字都智能体 图标，选择“退出”。\\n2. 仍无法退出时，在任务管理器中结束 字都智能体，然后重新安装。', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '电脑中已有与此安装包冲突的 Operit2 版本。',
     '电脑中已有与此安装包冲突的 字都智能体 版本。', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '在 Windows 设置 → 应用中查看 Operit2 版本，下载相同或更新版本的安装包。',
     '在 Windows 设置 → 应用中查看 字都智能体 版本，下载相同或更新版本的安装包。', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     'Desktop\\\\Operit2-install.log', 'Desktop\\\\字都智能体-install.log', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '结束后在桌面找到 Operit2-install.log',
     '结束后在桌面找到 字都智能体-install.log', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '5. Operit2 默认仅为当前用户安装。',
     '5. 字都智能体 默认仅为当前用户安装。', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '从 Operit2 官方发布页重新下载。',
     '从 字都智能体 官方发布页重新下载。', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '确认 Operit2 版本，并下载相同或更新版本的安装包',
     '确认 字都智能体 版本，并下载相同或更新版本的安装包', 1),
    ("tools/release/windows-installer/shared/SetupDiagnostics.cs",
     '关闭 Operit2 的所有窗口及后台进程后重试',
     '关闭 字都智能体 的所有窗口及后台进程后重试', 1),

    # ---------------- Shortcut names (create + remove must stay in sync) ----------------
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     '请先退出所有 Operit2 窗口、后台进程及命令行，再继续。 ',
     '请先退出所有 字都智能体 窗口、后台进程及命令行，再继续。 ', 1),
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     'Path.Combine(programs, "Operit2")',
     'Path.Combine(programs, "字都智能体")', 2),
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     '"Operit2.lnk"', '"字都智能体.lnk"', 4),
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     '"Operit2 Data Rescue.lnk"', '"字都智能体 数据救援.lnk"', 2),
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     '"Operit2 Data Cleanup.lnk"', '"字都智能体 数据清理.lnk"', 2),
    ("tools/release/windows-installer/shared/UserDataCleanup.cs",
     '"Operit2 Uninstall.lnk"', '"字都智能体 卸载.lnk"', 2),

    # ---------------- README shipped in the install dir (visible text only) ----------------
    ("tools/release/windows-installer/README-Windows.txt",
     'Operit2 — Windows 安装排错、卸载与用户数据',
     '字都智能体 — Windows 安装排错、卸载与用户数据', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     '此安装位置的 Operit2', '此安装位置的 字都智能体', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     '其他目录的 Operit2 副本', '其他目录的 字都智能体 副本', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     'Operit2 安装诊断：', '字都智能体 安装诊断：', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     'Operit2-setup-日期时间', '字都智能体-setup-日期时间', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     'D:\\Downloads\\Operit2.msi', 'D:\\Downloads\\字都智能体.msi', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     'Operit2-install.log', '字都智能体-install.log', 2),
    ("tools/release/windows-installer/README-Windows.txt",
     'Operit2 默认仅为当前用户安装。', '字都智能体 默认仅为当前用户安装。', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     '退出 Operit2 的窗口', '退出 字都智能体 的窗口', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     '卸载 Operit2。', '卸载 字都智能体。', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     '开始菜单的 Operit2 Uninstall', '开始菜单的 字都智能体 卸载', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     '请先退出所有 Operit2 窗口', '请先退出所有 字都智能体 窗口', 1),
    ("tools/release/windows-installer/README-Windows.txt",
     '关闭所有 Operit2 进程', '关闭所有 字都智能体 进程', 1),

    # ---------------- Android launcher label (desktop icon name) ----------------
    ("apps/flutter/app/android/app/build.gradle.kts",
     'manifestPlaceholders["operitAppLabel"] = if (operitExternalRuntime) "Operit2 (Module)" else "Operit2"',
     'manifestPlaceholders["operitAppLabel"] = if (operitExternalRuntime) "字都智能体 (模块)" else "字都智能体"', 1),
    ("apps/flutter/app/android/app/build.gradle.kts",
     'manifestPlaceholders["operitAppLabel"] = "Operit2 Debug"',
     'manifestPlaceholders["operitAppLabel"] = "字都智能体 Debug"', 1),
    ("apps/flutter/app/android/app/src/main/AndroidManifest.xml",
     'android:label="Operit notification access"',
     'android:label="字都智能体 通知访问"', 1),

    # ---------------- Android document-root display names ----------------
    ("apps/flutter/app/android/app/src/main/res/values/strings.xml",
     '>Operit2 App Data<', '>字都智能体 App Data<', 1),
    ("apps/flutter/app/android/app/src/main/res/values/strings.xml",
     '>Operit2 Runtime Data<', '>字都智能体 Runtime Data<', 1),
    ("apps/flutter/app/android/app/src/main/res/values/strings.xml",
     '>Operit2 Workspaces<', '>字都智能体 Workspaces<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-zh/strings.xml",
     '>Operit2 应用数据<', '>字都智能体 应用数据<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-zh/strings.xml",
     '>Operit2 运行数据<', '>字都智能体 运行数据<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-zh/strings.xml",
     '>Operit2 工作区<', '>字都智能体 工作区<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-ru/strings.xml",
     '>Данные приложения Operit2<', '>Данные приложения 字都智能体<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-ru/strings.xml",
     '>Данные среды Operit2<', '>Данные среды 字都智能体<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-ru/strings.xml",
     '>Рабочие области Operit2<', '>Рабочие области 字都智能体<', 1),
    ("apps/flutter/app/android/app/src/main/res/values/strings.xml",
     '>Operit Core<', '>字都智能体 Core<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-zh/strings.xml",
     '>Operit 核心服务<', '>字都智能体 核心服务<', 1),
    ("apps/flutter/app/android/app/src/main/res/values-ru/strings.xml",
     '>Ядро Operit<', '>Ядро 字都智能体<', 1),

    # ---------------- Bundled accessibility APK (visible in system settings) ----------------
    ("tools/apps/builtin/android-accessibility/src/main/res/values/strings.xml",
     '<string name="app_name">Operit2 Accessibility</string>',
     '<string name="app_name">字都智能体 无障碍服务</string>', 1),
    ("tools/apps/builtin/android-accessibility/src/main/res/values/strings.xml",
     'Let Operit2 discover', '让 字都智能体 发现', 1),
    ("tools/apps/builtin/android-accessibility/src/main/res/values/strings.xml",
     'enable Operit2 Accessibility', '启用 字都智能体 无障碍服务', 1),
    ("tools/apps/builtin/android-accessibility/src/main/res/values-zh/strings.xml",
     '<string name="app_name">Operit2 无障碍服务</string>',
     '<string name="app_name">字都智能体 无障碍服务</string>', 1),
    ("tools/apps/builtin/android-accessibility/src/main/res/values-zh/strings.xml",
     '允许 Operit2 发现', '让 字都智能体 发现', 1),
    ("tools/apps/builtin/android-accessibility/src/main/res/values-zh/strings.xml",
     '「Operit2 无障碍服务」', '「字都智能体 无障碍服务」', 1),
    ("tools/apps/builtin/android-accessibility/src/main/res/values-ru/strings.xml",
     '<string name="app_name">Operit2 · Спецвозможности</string>',
     '<string name="app_name">字都智能体 · Спецвозможности</string>', 1),
    ("tools/apps/builtin/android-accessibility/src/main/res/values-ru/strings.xml",
     'Позволяет Operit2', 'Позволяет 字都智能体', 1),
    ("tools/apps/builtin/android-accessibility/src/debug/res/values/launcher_name.xml",
     '>Operit2 Debug Accessibility<', '>字都智能体 Debug Accessibility<', 1),
]


def main() -> int:
    changed = 0
    skipped = 0
    errors: list[str] = []

    for rel, old, new, expected in REPLACEMENTS:
        path = ROOT / rel
        if not path.is_file():
            errors.append(f"MISSING FILE: {rel}")
            continue
        text = path.read_text(encoding="utf-8")
        count = text.count(old)
        if count == expected:
            path.write_text(text.replace(old, new), encoding="utf-8")
            changed += 1
        elif count == 0 and text.count(new) == expected:
            skipped += 1  # already applied (idempotent re-run)
        else:
            errors.append(
                f"COUNT MISMATCH: {rel}\n"
                f"  old={old!r} expected {expected}, found {count}; "
                f"new already present {text.count(new)} time(s)"
            )

    print(f"rebrand_installer_layer: {changed} applied, {skipped} already-applied, "
          f"{len(errors)} errors")
    for e in errors:
        print("  " + e, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
