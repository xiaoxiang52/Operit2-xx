#!/usr/bin/env python3
"""Rebrand the remaining Operit2 identifiers in the Windows installer layer.

Idempotent. Called by build_flutter_windows.py before packaging so the MSI
contains only ayagent / 安阳字都 identifiers in visible strings, registry keys,
protocol keys and helper executable names.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INSTALLER = ROOT / "tools/release/windows-installer"
BUILD_SCRIPTS = ROOT / "tools/build_scripts"


def rewrite(path: Path, pairs: list[tuple[str, str]]) -> None:
    if not path.is_file():
        print(f"[residue] missing {path.relative_to(ROOT)}, skip", flush=True)
        return
    text = path.read_text(encoding="utf-8")
    patched = text
    for old, new in pairs:
        patched = patched.replace(old, new)
    if patched != text:
        path.write_text(patched, encoding="utf-8")
        print(f"[residue] patched {path.relative_to(ROOT)}", flush=True)
    else:
        print(f"[residue] ok {path.relative_to(ROOT)}", flush=True)


def rename_legacy_files() -> None:
    old = INSTALLER / "cleanup/Operit2DataCleanup.csproj"
    new = INSTALLER / "cleanup/ayagent-data-cleanup.csproj"
    if old.exists() and not new.exists():
        old.rename(new)
        print(f"[residue] renamed {old.name} -> {new.name}", flush=True)


def main() -> None:
    rename_legacy_files()
    rewrite(INSTALLER / "Package.wxs", [
        ('Value="https://operit.app"',
         'Value="https://github.com/xiaoxiang52/Operit2-xx"'),
    ])

    rewrite(INSTALLER / "ui/SetupWindow.xaml.cs", [
        ('Path.Combine(InstallFolder, "operit2.exe")',
         'Path.Combine(InstallFolder, "ayagent.exe")'),
    ])

    rewrite(INSTALLER / "ui/EmbeddedUI.cs", [
        ('@"Software\\Operit\\Operit2\\Installer"',
         '@"Software\\Anyang\\ayagent\\Installer"'),
    ])

    rewrite(INSTALLER / "shared/UserDataCleanup.cs", [
        ('"\\n\\n同时删除 Windows 凭据管理器中的 Operit2: 凭据。\\n"',
         '"\\n\\n同时删除 Windows 凭据管理器中的 ayagent: 凭据。\\n"'),
        ('CredEnumerate("Operit2:*", 0, out var count, out var credentials)',
         'CredEnumerate("ayagent:*", 0, out var count, out var credentials)'),
        ('throw new Win32Exception(error, "无法枚举 Operit2 凭据。")',
         'throw new Win32Exception(error, "无法枚举 ayagent 凭据。")'),
        ('credential.TargetName.StartsWith("Operit2:", StringComparison.Ordinal)',
         'credential.TargetName.StartsWith("ayagent:", StringComparison.Ordinal)'),
        ('throw new Win32Exception(Marshal.GetLastWin32Error(), "无法删除 Operit2 凭据。")',
         'throw new Win32Exception(Marshal.GetLastWin32Error(), "无法删除 ayagent 凭据。")'),
        ('@"Software\\Classes\\operit2"', '@"Software\\Classes\\ayagent"'),
        ('Path.Combine(folder, "Operit2DataCleanup.exe")',
         'Path.Combine(folder, "ayagent-data-cleanup.exe")'),
    ])

    rewrite(INSTALLER / "cleanup/ayagent-data-cleanup.csproj", [
        ("<AssemblyName>Operit2DataCleanup</AssemblyName>",
         "<AssemblyName>ayagent-data-cleanup</AssemblyName>"),
    ])

    rewrite(INSTALLER / "cleanup/app.manifest", [
        ('name="Operit2DataCleanup"', 'name="ayagent-data-cleanup"'),
    ])

    rewrite(INSTALLER / "cleanup/Program.cs", [
        ('Title = "Operit2 用户数据清理"',
         'Title = "安阳字都 用户数据清理"'),
        ('Text = "清理本机 Operit2 用户数据"',
         'Text = "清理本机安阳字都用户数据"'),
        ('Content = "我已备份需要的数据，并理解这会影响本机所有 Operit2 副本。"',
         'Content = "我已备份需要的数据，并理解这会影响本机所有安阳字都副本。"'),
        ('"\\n\\n请先退出所有 Operit2 窗口和后台进程。\\n"',
         '"\\n\\n请先退出所有安阳字都窗口和后台进程。\\n"'),
        ('"重新运行任一 Operit2 副本会重新创建本机数据。"',
         '"重新运行任一安阳字都副本会重新创建本机数据。"'),
    ])

    rewrite(INSTALLER / "README-Windows.txt", [
        ("Operit2DataCleanup.exe", "ayagent-data-cleanup.exe"),
        ("%LOCALAPPDATA%\\app.operit\\Operit2", "%LOCALAPPDATA%\\app.ayagent\\ayagent"),
        ("%LOCALAPPDATA%\\webview_all_windows\\operit2", "%LOCALAPPDATA%\\webview_all_windows\\ayagent"),
        ("%LOCALAPPDATA%\\Operit2", "%LOCALAPPDATA%\\ayagent"),
        ("%APPDATA%\\Operit2", "%APPDATA%\\ayagent"),
        ("Windows 凭据管理器中以 Operit2: 开头", "Windows 凭据管理器中以 ayagent: 开头"),
        ("operit2:// 协议入口", "ayagent:// 协议入口"),
    ])

    rewrite(BUILD_SCRIPTS / "build_windows_msi.py", [
        ('"Operit2DataCleanup.exe", "README-Windows.txt"',
         '"ayagent-data-cleanup.exe", "README-Windows.txt"'),
        ('cleanup/Operit2DataCleanup.csproj', 'cleanup/ayagent-data-cleanup.csproj'),
        ('"build/cleanup/bin/Release/net472/Operit2DataCleanup.exe"',
         '"build/cleanup/bin/Release/net472/ayagent-data-cleanup.exe"'),
        ('Software\\\\Operit\\\\Operit2\\\\Installer\\\\Files',
         'Software\\\\Anyang\\\\ayagent\\\\Installer\\\\Files'),
        ('Key="Software\\\\Operit\\\\Operit2\\\\Installer"',
         'Key="Software\\\\Anyang\\\\ayagent\\\\Installer"'),
    ])


if __name__ == "__main__":
    main()
