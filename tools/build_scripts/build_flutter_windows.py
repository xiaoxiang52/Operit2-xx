#!/usr/bin/env python3
from app_build_options import add_app_build_options, apply_app_build_options, flutter_build_options

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from build_windows_msi import WINDOWS_ARCHITECTURES, build_windows_msi
import rebrand_installer_residue

from common import (
    DIST_DIR,
    release_asset_name,
    FLUTTER_APP_DIR,
    RELEASE_DIR,
    flutter_command,
    flutter_pub_get,
    host_arch,
    prepare_plugin_assets,
    require_command,
    run,
)

# Installs only the current CMake payload into a fresh tree before packaging it.
def package_windows_app(installer_path: Path) -> None:
    cmake_arch, _ = WINDOWS_ARCHITECTURES[host_arch()]
    work = (RELEASE_DIR / "work").resolve()
    work.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=work, prefix="windows-app-") as temporary:
        release_dir = Path(temporary).resolve()
        if release_dir.parent != work:
            raise RuntimeError(f"Windows release staging escapes its workspace: {release_dir}")
        run([
            require_command("cmake"), "--install",
            FLUTTER_APP_DIR / "build/windows" / cmake_arch, "--config", "Release",
            "--prefix", release_dir, "--component", "Runtime",
        ])
        build_windows_msi(release_dir, installer_path)


# Parses command-line options for the Windows Flutter build.
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the Operit2 Windows Flutter app.")
    parser.add_argument("--build-name")
    parser.add_argument("--build-number")
    parser.add_argument("--installer-path", type=Path)
    parser.add_argument("--enforce-lockfile", action="store_true")
    add_app_build_options(parser)
    return parser.parse_args()


# Builds the Windows Flutter app and writes its MSI installer.
def main() -> int:
    args = parse_args()
    apply_app_build_options(args)
    prepare_plugin_assets(flutter_assets=True)
    patch_flutter_sdk_ninja_build_mode()
    flutter_pub_get(enforce_lockfile=args.enforce_lockfile)
    patch_geolocator_cppwinrt_input()
    patch_audioplayers_windows_targets()
    # ZIDU FIX: 安装器层的可见文案、注册表键、协议键、清理工具文件名仍为 Operit2，
    # 每次打包前幂等重写，确保 MSI 内不含旧品牌标识。
    rebrand_installer_residue.main()
    # ZIDU FIX: 本地离线 SDK 无标准 upstream remote，禁用 Flutter 更新检查避免 git ls-remote 卡住
    command = [flutter_command(), "--no-version-check", "build", "windows", "--release", "--no-pub"]
    command.extend(flutter_build_options(args))
    if args.build_name:
        command.extend(["--build-name", args.build_name])
    if args.build_number:
        command.extend(["--build-number", args.build_number])
    run(command, cwd=FLUTTER_APP_DIR)
    installer_path = args.installer_path or DIST_DIR / release_asset_name("app", "windows", host_arch(), "msi")
    package_windows_app(installer_path)
    print(f"Windows installer: {installer_path}", flush=True)
    return 0


def patch_flutter_sdk_ninja_build_mode() -> None:
    """给项目内 Flutter SDK 的 Windows 构建打补丁：Ninja 下单配置必须显式设 CMAKE_BUILD_TYPE。

    外层 `flutter build windows --release` 在 Ninja 生成器下若不设置 CMAKE_BUILD_TYPE，
    tool_backend 会以 Debug 模式生成 JIT kernel_blob.bin 而非 AOT app.so，
    导致 release 产物缺少 Dart 代码。该修复位于 .fvm/flutter_sdk（不在 git 仓库中），
    故由构建脚本幂等注入，避免重装 SDK 后丢失。修改 dart 源码后删除 snapshot 以强制重建。
    """
    src = (
        FLUTTER_APP_DIR
        / ".fvm/flutter_sdk/packages/flutter_tools/lib/src/windows/build_windows.dart"
    )
    if not src.is_file():
        return
    content = src.read_text(encoding="utf-8")
    anchor = "'-DCMAKE_BUILD_TYPE=${sentenceCase(buildModeName)}'"
    if anchor in content:
        return  # 已应用（含官方未来可能内置的情况），保持幂等

    call_old = """      buildDir: buildDirectory,
      sourceDir: windowsProject.cmakeFile.parent,
    );"""
    call_new = """      buildDir: buildDirectory,
      sourceDir: windowsProject.cmakeFile.parent,
      buildModeName: buildModeName,
    );"""
    sig_old = """  required Directory sourceDir,
}) async {"""
    sig_new = """  required Directory sourceDir,
  required String buildModeName,
}) async {"""
    arg_old = "      if (generator == 'Ninja') '-DCMAKE_VS_PLATFORM_NAME=${getCmakeWindowsArch(targetPlatform).toLowerCase()}',"
    arg_new = (
        arg_old
        + "\n      // ZIDU FIX: single-config Ninja needs CMAKE_BUILD_TYPE so tool_backend\n"
        + "      // emits AOT app.so (Release/Profile) instead of JIT kernel_blob (Debug).\n"
        + "      " + anchor + ","
    )
    if not all(x in content for x in (call_old, sig_old, arg_old)):
        print("Warning: Flutter SDK build_windows.dart layout changed; skip CMAKE_BUILD_TYPE patch", flush=True)
        return
    content = content.replace(call_old, call_new, 1).replace(sig_old, sig_new, 1).replace(arg_old, arg_new, 1)
    src.write_text(content, encoding="utf-8")
    # dart 源码变更必须让 flutter tool 重新编译 snapshot 才生效
    snapshot = FLUTTER_APP_DIR / ".fvm/flutter_sdk/bin/cache/flutter_tools.snapshot"
    if snapshot.exists():
        snapshot.unlink()
    print(f"Patched Flutter SDK Ninja build mode in {src}", flush=True)


def patch_audioplayers_windows_targets() -> None:
    """Ninja 下 WIL 的 .targets 是 MSBuild XML，不能被当库链接（LNK1107）。

    audioplayers_windows 插件在 pub cache 中的 CMakeLists.txt 会把
    Microsoft.Windows.ImplementationLibrary.targets 传给 target_link_libraries；
    MSBuild 生成器能解析 .targets，但 Ninja 会把它当原生库导致链接失败。
    WIL 的 include 目录已在项目级 windows/CMakeLists.txt 中显式添加，
    因此这里把该链接行注释掉即可。函数幂等，可每次 pub get 后调用。
    """
    cmake_file = (
        FLUTTER_APP_DIR
        / "windows/flutter/ephemeral/.plugin_symlinks/audioplayers_windows/windows/CMakeLists.txt"
    ).resolve()
    if not cmake_file.is_file():
        return
    content = cmake_file.read_text(encoding="utf-8", errors="replace")
    marker = "ZIDU FIX (Ninja)"
    target = "Microsoft.Windows.ImplementationLibrary.targets"
    if marker in content or target not in content:
        return
    patched_lines: list[str] = []
    for line in content.splitlines(keepends=True):
        if "target_link_libraries" in line and target in line and not line.lstrip().startswith("#"):
            stripped = line.lstrip()
            indent = line[: len(line) - len(stripped)]
            patched_lines.append(
                f"{indent}# ZIDU FIX (Ninja): .targets 是 MSBuild XML，Ninja 会当库文件链接导致 LNK1107。\n"
                f"{indent}# WIL include 已在项目级 windows/CMakeLists.txt 中显式添加。\n"
                f"{indent}# {stripped}"
            )
        else:
            patched_lines.append(line)
    cmake_file.write_text("".join(patched_lines), encoding="utf-8")
    print(f"Patched audioplayers_windows .targets link in {cmake_file}", flush=True)


def patch_geolocator_cppwinrt_input() -> None:
    """Use the green Windows SDK winmd for cppwinrt when registry SDK is unusable."""
    cmake_file = (
        FLUTTER_APP_DIR
        / "windows/flutter/ephemeral/.plugin_symlinks/geolocator_windows/windows/CMakeLists.txt"
    ).resolve()
    if not cmake_file.is_file():
        return
    content = cmake_file.read_text(encoding="utf-8")
    correct = """# ZIDU FIX: cppwinrt resolves '-input sdk' only through the registry.
# The local green Windows SDK has valid winmd files but no registry entry,
# so allow an explicit metadata path supplied by the build environment.
set(CPPWINRT_INPUT "sdk")
if(DEFINED ENV{ZIDU_CPPWINRT_INPUT} AND NOT "$ENV{ZIDU_CPPWINRT_INPUT}" STREQUAL "")
  set(CPPWINRT_INPUT "$ENV{ZIDU_CPPWINRT_INPUT}")
endif()
execute_process(COMMAND
    ${CPPWINRT} -input ${CPPWINRT_INPUT} -output include
    WORKING_DIRECTORY ${CMAKE_BINARY_DIR}
    RESULT_VARIABLE ret)
"""
    marker = "# ZIDU FIX: cppwinrt resolves"
    correct_command = "execute_process(COMMAND\n    ${CPPWINRT} -input ${CPPWINRT_INPUT} -output include"
    if marker in content and correct_command in content:
        return
    if marker in content:
        # Normalize a previously written patch that put CMake commands inside COMMAND.
        start = content.find("execute_process(COMMAND\n    # ZIDU FIX")
        end_marker = "RESULT_VARIABLE ret)"
        end = content.find(end_marker, start) if start != -1 else -1
        if start == -1 or end == -1:
            raise RuntimeError(f"Cannot normalize cppwinrt patch in {cmake_file}")
        end += len(end_marker)
        patched = content[:start] + correct + content[end:]
    else:
        old = """execute_process(COMMAND
    ${CPPWINRT} -input sdk -output include
    WORKING_DIRECTORY ${CMAKE_BINARY_DIR}
    RESULT_VARIABLE ret)
"""
        if old not in content:
            raise RuntimeError(f"Cannot find cppwinrt input block in {cmake_file}")
        patched = content.replace(old, correct)
    if patched != content:
        cmake_file.write_text(patched, encoding="utf-8")
        print(f"Patched cppwinrt input in {cmake_file}", flush=True)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
