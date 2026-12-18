use std::{env, path::PathBuf, process::Command};

/// Compiles the native GPU capture/encoder helper with the Windows SDK at build time.
fn main() {
    println!("cargo:rerun-if-changed=src/device_video.cpp");
    if env::var("CARGO_CFG_TARGET_OS").as_deref() != Ok("windows") { return; }

    // ZIDU FIX (local packaging only): 本机只有 VS2019 的 MSVC 14.29，
    // 它编译 10.0.26100 SDK 的 C++/WinRT 头 (winrt/base.h) 会触发内部编译器错误 C1001，
    // 且缺少 std::jthread/stop_token 所需的 C++20 库支持。
    // 构建环境提供 clang 21 (--driver-mode=cl)，对 C++20 支持完整且无此 ICE，
    // 用 MSVC link.exe 链接即可。环境变量均未设置时回退到原始的 cc::windows_registry 路径，
    // 因此不影响上游 / 官方 CI 构建。
    let directory = PathBuf::from(env::var_os("OUT_DIR").unwrap());
    let executable = directory.join("operit-device-video.exe");
    let obj = directory.join("device_video.obj");

    let zidu_compiler = env::var_os("ZIDU_VIDEO_COMPILER");
    let status = if let Some(compiler) = zidu_compiler {
        let mut cmd = Command::new(compiler);
        if let Some(prefix_args) = env::var_os("ZIDU_VIDEO_COMPILER_PREFIX_ARGS") {
            // 例如 "--driver-mode=cl"，用空格分隔
            for arg in prefix_args.to_string_lossy().split_whitespace() {
                cmd.arg(arg);
            }
        }
        cmd.args(["/nologo", "/std:c++20", "/EHsc", "/O2", "/D_WIN32_WINNT=0x0A00", "/DWINVER=0x0A00"])
            .arg("src/device_video.cpp").arg(format!("/Fo{}", obj.display()))
            .arg(format!("/Fe{}", executable.display()))
            .args(["/link", "windowsapp.lib", "mfplat.lib", "mf.lib", "mfuuid.lib",
                "wmcodecdspuuid.lib", "d3d11.lib", "dxgi.lib", "ole32.lib", "oleaut32.lib",
                "user32.lib", "gdi32.lib", "dwmapi.lib"])
            .status().expect("Could not invoke the Windows video compiler (ZIDU_VIDEO_COMPILER)")
    } else {
        let target = env::var("TARGET").unwrap();
        let tool = cc::windows_registry::find_tool(&target, "cl.exe")
            .expect("The Windows video Host requires the MSVC toolchain");
        tool.to_command()
            .args(["/nologo", "/std:c++20", "/EHsc", "/O2", "/D_WIN32_WINNT=0x0A00", "/DWINVER=0x0A00"])
            .arg("src/device_video.cpp").arg(format!("/Fo{}", obj.display()))
            .arg(format!("/Fe{}", executable.display()))
            .args(["/link", "windowsapp.lib", "mfplat.lib", "mf.lib", "mfuuid.lib",
                "wmcodecdspuuid.lib", "d3d11.lib", "dxgi.lib", "ole32.lib", "oleaut32.lib",
                "user32.lib", "gdi32.lib", "dwmapi.lib"])
            .status().expect("Could not invoke the Windows video compiler")
    };
    assert!(status.success(), "Native Windows GPU video helper compilation failed");
}
