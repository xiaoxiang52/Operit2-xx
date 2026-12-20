#!/usr/bin/env python3
"""Generate all platform icons from the 安阳字都 brand logo.

Idempotent: safe to re-run. Reads the source logo (default: the 方logo.png the
user supplied) and writes Windows/macOS/iOS/Android/Web/Flutter app icons.

Usage:
    python tools/build_scripts/generate_ayagent_icons.py [path/to/logo.png]
"""

from pathlib import Path
import sys

from PIL import Image, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[2]
FLUTTER_APP = REPO_ROOT / "apps/flutter/app"
DEFAULT_LOGO = Path(r"E:\WPS\WPS云盘\1安阳数智集团\方logo.png")


def load_logo(path: Path) -> Image.Image:
    img = Image.open(path).convert("RGBA")
    return img


def square_logo(img: Image.Image, size: int, pad_ratio: float = 0.04) -> Image.Image:
    """Fit the logo into a square white canvas, preserving aspect ratio."""
    canvas = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    w, h = img.size
    inner = int(size * (1 - 2 * pad_ratio))
    scale = min(inner / w, inner / h)
    resized = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    x = (size - resized.width) // 2
    y = (size - resized.height) // 2
    canvas.alpha_composite(resized, (x, y))
    return canvas


def save_png(img: Image.Image, path: Path, size: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    square_logo(img, size).save(path, "PNG")


def generate_windows(img: Image.Image) -> None:
    ico_path = FLUTTER_APP / "windows/runner/resources/app_icon.ico"
    ico_path.parent.mkdir(parents=True, exist_ok=True)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    frames = [square_logo(img, s[0]) for s in sizes]
    frames[0].save(ico_path, "ICO", sizes=sizes)
    print(f"  Windows ICO: {ico_path.relative_to(REPO_ROOT)}")


def generate_android(img: Image.Image) -> None:
    res = FLUTTER_APP / "android/app/src/main/res"
    densities = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, size in densities.items():
        save_png(img, res / folder / "ic_launcher.png", size)
        save_png(img, res / folder / "ic_launcher_round.png", size)
    # Foreground for adaptive icon: use xxxhdpi PNG as a bitmap drawable.
    fg = res / "drawable-nodpi/ayagent_foreground.png"
    save_png(img, fg, 432)
    print(f"  Android mipmap + adaptive foreground: {res.relative_to(REPO_ROOT)}")


def generate_macos(img: Image.Image) -> None:
    iconset = FLUTTER_APP / "macos/Runner/Assets.xcassets/AppIcon.appiconset"
    sizes = {
        "app_icon_16.png": 16,
        "app_icon_32.png": 32,
        "app_icon_64.png": 64,
        "app_icon_128.png": 128,
        "app_icon_256.png": 256,
        "app_icon_512.png": 512,
        "app_icon_1024.png": 1024,
    }
    for name, size in sizes.items():
        save_png(img, iconset / name, size)
    print(f"  macOS icons: {iconset.relative_to(REPO_ROOT)}")


def generate_ios(img: Image.Image) -> None:
    iconset = FLUTTER_APP / "ios/Runner/Assets.xcassets/AppIcon.appiconset"
    if not iconset.exists():
        print("  iOS iconset not present, skipping")
        return
    for path in iconset.glob("*.png"):
        import re
        m = re.search(r"(\d+)x\d+", path.name)
        if m:
            base = int(m.group(1))
            # @2x/@3x means the physical pixels are base*scale
            scale = 2 if "@2x" in path.name else 3 if "@3x" in path.name else 1
            save_png(img, path, base * scale)
    print(f"  iOS icons: {iconset.relative_to(REPO_ROOT)}")


def generate_web(img: Image.Image) -> None:
    web = FLUTTER_APP / "web"
    save_png(img, web / "favicon.png", 32)
    for name, size in [("Icon-192.png", 192), ("Icon-512.png", 512),
                       ("Icon-maskable-192.png", 192), ("Icon-maskable-512.png", 512)]:
        save_png(img, web / "icons" / name, size)
    print(f"  Web icons: {web.relative_to(REPO_ROOT)}")


def generate_flutter_asset(img: Image.Image) -> None:
    """In-app logo asset used by OperitLogoMark widget."""
    save_png(img, FLUTTER_APP / "assets/images/ayagent_logo.png", 512)
    print("  Flutter in-app logo: assets/images/ayagent_logo.png")


def generate_ohos(img: Image.Image) -> None:
    for rel in [
        "ohos/AppScope/resources/base/media/app_icon.png",
        "ohos/entry/src/main/resources/base/media/icon.png",
    ]:
        save_png(img, FLUTTER_APP / rel, 216)
    print("  OHOS icons: done")


def main() -> None:
    logo_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_LOGO
    if not logo_path.exists():
        raise SystemExit(f"Logo not found: {logo_path}")
    img = load_logo(logo_path)
    print(f"Source logo: {logo_path} ({img.size[0]}x{img.size[1]})")
    generate_windows(img)
    generate_android(img)
    generate_macos(img)
    generate_ios(img)
    generate_web(img)
    generate_flutter_asset(img)
    generate_ohos(img)
    print("Done.")


if __name__ == "__main__":
    main()
