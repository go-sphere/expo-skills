#!/usr/bin/env python3
"""Check an Expo app's icon, adaptive icon, splash and notification assets. Read-only, stdlib only.

Usage: check_app_assets.py PROJECT [--json] [--strict] [--max-issues N]
Reads app.json (static config only). Exit: 0 no errors, 1 errors (or warnings with --strict), 2 not an Expo project.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def png_info(path: Path):
    """Return (width, height, has_alpha) or None when the file is not a PNG."""
    data = path.read_bytes()
    if data[:8] != PNG_SIG:
        return None
    width, height, _depth, ctype = struct.unpack(">IIBB", data[16:26])
    has_alpha = ctype in (4, 6)
    pos = 8
    while pos + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        if kind == b"tRNS":
            has_alpha = True
        if kind == b"IDAT":
            break
        pos += 12 + length
    return width, height, has_alpha


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--max-issues", type=int, default=0)
    a = ap.parse_args()

    root = Path(a.target)
    cfg_path = root / "app.json"
    if not root.is_dir() or not (cfg_path.is_file() or any((root / n).is_file() for n in ("app.config.js", "app.config.ts"))):
        print(f"error: {root} has no app.json or app.config.*", file=sys.stderr)
        return 2

    errors, warnings, notes = [], [], []

    def add(bucket, code, msg, fix, where="app.json"):
        bucket.append({"path": where, "line": 0, "code": code, "message": msg, "fix": fix})

    checked = 0
    if not cfg_path.is_file():
        add(notes, "dynamic-config", "only a dynamic app.config.* exists; the checker cannot read it", "check icon, adaptive icon and splash by hand", "app.config.*")
        cfg = {}
    else:
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"error: app.json is not valid JSON: {exc}", file=sys.stderr)
            return 2
    expo = cfg.get("expo", cfg)

    def load(rel, label, want_square=True, size=None, alpha=None, fix_alpha=""):
        """Check one referenced image. alpha: 'forbid' | 'require' | None."""
        nonlocal checked
        if not isinstance(rel, str):
            return
        f = (root / rel).resolve()
        if not f.is_file():
            add(errors, "missing-file", f"{label}: '{rel}' does not exist", "fix the path or add the file")
            return
        if f.suffix.lower() != ".png":
            add(notes, "not-png", f"{label}: '{rel}' is not a PNG; skipped", "")
            return
        checked += 1
        w, h, has_alpha = png_info(f) or (0, 0, False)
        if w == 0:
            add(errors, "bad-png", f"{label}: '{rel}' has a .png name but is not a PNG", "re-export as PNG")
            return
        if want_square and w != h:
            add(errors, "not-square", f"{label}: '{rel}' is {w}x{h}, must be square", "crop or pad to a square canvas")
        if size and w == h and w != size:
            add(warnings, "size", f"{label}: '{rel}' is {w}x{h}, expected {size}x{size}", f"export at {size}x{size}")
        if alpha == "forbid" and has_alpha:
            add(errors, "alpha", f"{label}: '{rel}' has transparency; the App Store rejects it", fix_alpha or "flatten onto a solid color")
        if alpha == "require" and not has_alpha:
            add(warnings, "no-alpha", f"{label}: '{rel}' has no transparency", fix_alpha or "export with a transparent background")

    ios = expo.get("ios", {}) if isinstance(expo.get("ios"), dict) else {}
    android = expo.get("android", {}) if isinstance(expo.get("android"), dict) else {}

    if not expo.get("icon") and not ios.get("icon"):
        add(warnings, "no-icon", "no icon set (expo.icon); the default placeholder icon ships", "set expo.icon to a 1024x1024 PNG")
    load(expo.get("icon"), "icon", size=1024, alpha="forbid", fix_alpha="flatten onto the brand color: magick in.png -background '#RRGGBB' -alpha remove -alpha off out.png")
    load(ios.get("icon"), "ios.icon", size=1024, alpha="forbid")

    adaptive = android.get("adaptiveIcon", {}) if isinstance(android.get("adaptiveIcon"), dict) else {}
    if adaptive:
        load(adaptive.get("foregroundImage"), "android.adaptiveIcon.foregroundImage", size=1024, alpha="require", fix_alpha="the foreground should be transparent with art in the central 66%")
        load(adaptive.get("backgroundImage"), "android.adaptiveIcon.backgroundImage", size=1024)
        load(adaptive.get("monochromeImage"), "android.adaptiveIcon.monochromeImage", size=1024, alpha="require")
        if not adaptive.get("backgroundColor") and not adaptive.get("backgroundImage"):
            add(warnings, "adaptive-bg", "adaptiveIcon has no backgroundColor or backgroundImage", "set backgroundColor")
        if not adaptive.get("monochromeImage"):
            add(notes, "no-monochrome", "no monochromeImage; Android 13+ themed icons fall back to a default", "add a single-color transparent PNG")
    else:
        add(notes, "no-adaptive", "no android.adaptiveIcon; Android shows the plain icon on a white backing", "add adaptiveIcon for a native look")

    plugins = expo.get("plugins", []) if isinstance(expo.get("plugins"), list) else []
    splash_seen = False
    for pl in plugins:
        if isinstance(pl, list) and len(pl) > 1 and isinstance(pl[1], dict):
            if pl[0] == "expo-splash-screen":
                splash_seen = True
                load(pl[1].get("image"), "expo-splash-screen image", want_square=False)
                dark = pl[1].get("dark")
                if isinstance(dark, dict):
                    load(dark.get("image"), "expo-splash-screen dark.image", want_square=False)
            if pl[0] == "expo-notifications":
                load(pl[1].get("icon"), "expo-notifications icon", alpha="require", fix_alpha="notification icons must be white on transparent")
        elif pl == "expo-splash-screen":
            splash_seen = True
    legacy = expo.get("splash")
    if isinstance(legacy, dict):
        splash_seen = True
        load(legacy.get("image"), "splash.image", want_square=False)
    if not splash_seen and cfg_path.is_file():
        add(notes, "no-splash", "no splash configuration found", "add the expo-splash-screen plugin entry")

    failed = bool(errors) or (a.strict and bool(warnings))
    if a.json:
        print(json.dumps({"tool": "check_app_assets", "schema": 1, "root": str(root), "files_checked": checked,
                          "error_count": len(errors), "warning_count": len(warnings), "note_count": len(notes),
                          "errors": errors, "warnings": warnings, "notes": notes, "truncated": False}, indent=2))
    else:
        shown = 0
        for label, bucket in (("ERROR", errors), ("WARNING", warnings), ("NOTE", notes)):
            for it in bucket:
                if a.max_issues and shown >= a.max_issues:
                    break
                print(f"{label} {it['path']}: {it['message']} [{it['code']}]" + (f"\n  fix: {it['fix']}" if it["fix"] else ""))
                shown += 1
        print(f"Summary: {len(errors)} error(s), {len(warnings)} warning(s), {len(notes)} note(s); {checked} image(s) checked")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
