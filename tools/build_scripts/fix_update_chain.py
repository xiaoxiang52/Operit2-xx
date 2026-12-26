#!/usr/bin/env python3
"""Idempotent: align Windows in-app updater, portable installer and CLI downloader
with 安阳字都 / ayagent identity and ayagent-* release assets.

These strings live outside GithubReleaseUtil.rs; without this fix the in-app
MSI self-update, portable ZIP update, and server-connect CLI download still
look for upstream Operit2 packages.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REWRITES = {
    "hosts/windows/src/tools/system/application_update.ps1": [
        ("{A60B4E40-8A60-4BCD-AB33-DA7D939E436D}",
         "{6E7B3D34-98E1-464A-B38D-6665A536244E}"),
        ("Software\\Operit\\Operit2\\Installer",
         "Software\\Anyang\\ayagent\\Installer"),
        ("$Metadata.productName -cne 'Operit2' -or $Metadata.manufacturer -cne 'Operit'",
         "$Metadata.productName -cne '安阳字都' -or $Metadata.manufacturer -cne '安阳字都'"),
        ("('operit2-app-windows-x86_64-' + $Metadata.release + '.msi')",
         "('ayagent-app-windows-x86_64-' + $Metadata.release + '.msi')"),
        ("'Operit 更新需要重启 Windows 才能完成。请保存其他工作后重启电脑。' 'Operit 更新'",
         "'安阳字都 更新需要重启 Windows 才能完成。请保存其他工作后重启电脑。' '安阳字都 更新'"),
        ("'Operit 更新未完成。'", "'安阳字都 更新未完成。'"),
        ("'Operit 更新失败'", "'安阳字都 更新失败'"),
    ],
    "hosts/common/operit-host-native-common/src/AppInstaller.rs": [
        ('name.starts_with("operit2-app-windows-")',
         'name.starts_with("ayagent-app-windows-")'),
        ('name.starts_with("operit2-app-linux-")',
         'name.starts_with("ayagent-app-linux-")'),
    ],
    "plugins/skills/buildin/server-connect/scripts/download_cli.py": [
        ('f"operit2-cli-linux-{architectures[machine]}-{version}.tar.gz"',
         'f"ayagent-cli-linux-{architectures[machine]}-{version}.tar.gz"'),
        ("https://github.com/AAswordman/Operit2/releases/download/",
         "https://github.com/xiaoxiang52/Operit2-xx/releases/download/"),
        ("https://api.github.com/repos/AAswordman/Operit2/releases/tags/",
         "https://api.github.com/repos/xiaoxiang52/Operit2-xx/releases/tags/"),
    ],
}


def main() -> None:
    total = 0
    for rel, pairs in REWRITES.items():
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        changed = 0
        for old, new in pairs:
            n = text.count(old)
            if n:
                text = text.replace(old, new)
                changed += n
        if changed:
            path.write_text(text, encoding="utf-8")
        total += changed
        print(f"[update-chain] {rel}: {changed} replacements")
    # Verify no stale update-chain identifiers remain in the primary files.
    ps1 = (ROOT / "hosts/windows/src/tools/system/application_update.ps1").read_text(encoding="utf-8")
    assert "Software\\Operit\\Operit2\\Installer" not in ps1
    assert "operit2-app-windows-x86_64-" not in ps1
    assert "6E7B3D34-98E1-464A-B38D-6665A536244E" in ps1
    app = (ROOT / "hosts/common/operit-host-native-common/src/AppInstaller.rs").read_text(encoding="utf-8")
    assert "operit2-app-" not in app
    cli = (ROOT / "plugins/skills/buildin/server-connect/scripts/download_cli.py").read_text(encoding="utf-8")
    assert "operit2-cli-linux-" not in cli and "AAswordman/Operit2" not in cli
    print(f"[update-chain] ok total={total}")


if __name__ == "__main__":
    main()
