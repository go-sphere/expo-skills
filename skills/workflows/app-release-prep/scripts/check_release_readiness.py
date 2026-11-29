#!/usr/bin/env python3
"""Check an Expo project's static release configuration. Read-only, stdlib only, no network.

Usage: check_release_readiness.py PROJECT [--json] [--strict] [--max-issues N]
Reads app.json, eas.json, package.json, .env* and .gitignore.
Exit: 0 no errors, 1 errors (or warnings with --strict), 2 not an Expo project.
"""
import argparse
import json
import re
import sys
from pathlib import Path

PERMISSIONS = {
    "expo-camera": ({"cameraPermission", "microphonePermission"}, {"NSCameraUsageDescription"}),
    "expo-image-picker": ({"photosPermission", "cameraPermission"}, {"NSPhotoLibraryUsageDescription", "NSCameraUsageDescription"}),
    "expo-location": ({"locationWhenInUsePermission", "locationAlwaysAndWhenInUsePermission", "locationAlwaysPermission"}, {"NSLocationWhenInUseUsageDescription"}),
    "expo-contacts": ({"contactsPermission"}, {"NSContactsUsageDescription"}),
    "expo-media-library": ({"photosPermission", "savePhotosPermission"}, {"NSPhotoLibraryUsageDescription"}),
    "expo-local-authentication": ({"faceIDPermission"}, {"NSFaceIDUsageDescription"}),
    "expo-calendar": ({"calendarPermission", "remindersPermission"}, {"NSCalendarsUsageDescription"}),
    "expo-tracking-transparency": ({"userTrackingPermission"}, {"NSUserTrackingUsageDescription"}),
}
SECRET_NAME = re.compile(r"^EXPO_PUBLIC_\w*(SECRET|PRIVATE|PASSWORD|SERVICE_ROLE|TOKEN)\w*=", re.I)
LOCAL_URL = re.compile(r"(localhost|127\.0\.0\.1|10\.0\.2\.2|192\.168\.\d+\.\d+|ngrok|\.local\b)", re.I)


def as_dict(x):
    return x if isinstance(x, dict) else {}


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--max-issues", type=int, default=0)
    a = ap.parse_args()

    root = Path(a.target)
    pkg = load_json(root / "package.json") if (root / "package.json").is_file() else None
    deps = {}
    if pkg:
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    if not root.is_dir() or "expo" not in deps:
        print(f"error: {root} has no package.json with an expo dependency", file=sys.stderr)
        return 2

    errors, warnings, notes = [], [], []

    def add(bucket, where, code, msg, fix):
        bucket.append({"path": where, "line": 0, "code": code, "message": msg, "fix": fix})

    checked = 1
    cfg_file = root / "app.json"
    dynamic = not cfg_file.is_file() and any((root / n).is_file() for n in ("app.config.js", "app.config.ts"))
    cfg = {}
    if cfg_file.is_file():
        checked += 1
        cfg = load_json(cfg_file)
        if cfg is None:
            print("error: app.json is not valid JSON", file=sys.stderr)
            return 2
    elif dynamic:
        add(notes, "app.config.*", "dynamic-config", "dynamic config cannot be read; identifier, version and permission checks skipped", "review it by hand")
    else:
        add(errors, "app.json", "no-config", "no app.json or app.config.*", "create the Expo app config")
    expo = as_dict(as_dict(cfg).get("expo", cfg))
    ios = as_dict(expo.get("ios"))
    android = as_dict(expo.get("android"))

    if cfg_file.is_file():
        for key in ("name", "slug"):
            if not expo.get(key):
                add(errors, "app.json", "missing-" + key, f"expo.{key} is not set", f"set expo.{key}")
        if not expo.get("version"):
            add(warnings, "app.json", "missing-version", "expo.version is not set", "set a user-facing version such as 1.0.0")
        for label, val in (("ios.bundleIdentifier", ios.get("bundleIdentifier")), ("android.package", android.get("package"))):
            if not val:
                add(errors, "app.json", "missing-id", f"{label} is not set; non-interactive production builds need it", f"set {label} (reverse-DNS, final)")
            elif not re.match(r"^[A-Za-z][\w-]*(\.[A-Za-z][\w-]*)+$", val):
                add(warnings, "app.json", "odd-id", f"{label} '{val}' is not a reverse-DNS identifier", "use a form like com.company.app")
        if "expo-router" in deps and not expo.get("scheme"):
            add(warnings, "app.json", "no-scheme", "expo-router app without expo.scheme; deep links and some auth flows need one", "set expo.scheme")
        if not expo.get("icon") and not ios.get("icon"):
            add(warnings, "app.json", "no-icon", "no icon set", "see app-assets")
        enc = as_dict(ios.get("config")).get("usesNonExemptEncryption")
        plist = as_dict(ios.get("infoPlist"))
        if enc is None and "ITSAppUsesNonExemptEncryption" not in plist:
            add(notes, "app.json", "export-compliance", "export compliance not preset; App Store Connect asks on every upload", "set ios.config.usesNonExemptEncryption if it is false for your app")
        if "expo-updates" in deps:
            if not expo.get("runtimeVersion"):
                add(warnings, "app.json", "no-runtime-version", "expo-updates installed but expo.runtimeVersion is not set", "set a runtimeVersion policy (see eas-update)")
            if not as_dict(expo.get("updates")).get("url"):
                add(warnings, "app.json", "no-updates-url", "expo-updates installed but expo.updates.url is not set", "run eas update:configure (see eas-update)")
        plugins = expo.get("plugins") if isinstance(expo.get("plugins"), list) else []
        opts = {}
        for pl in plugins:
            if isinstance(pl, list) and pl and isinstance(pl[0], str):
                opts[pl[0]] = set(as_dict(pl[1] if len(pl) > 1 else None).keys())
            elif isinstance(pl, str):
                opts.setdefault(pl, set())
        for dep, (plugin_keys, plist_keys) in PERMISSIONS.items():
            if dep in deps and not (opts.get(dep, set()) & plugin_keys) and not (set(plist) & plist_keys):
                add(warnings, "app.json", "default-permission-text", f"{dep} is installed with no custom permission text; the generic default text invites review questions",
                    f"set one of {sorted(plugin_keys)} in the {dep} plugin options, or remove the package if unused")

    eas = root / "eas.json"
    if not eas.is_file():
        add(errors, "eas.json", "no-eas-json", "eas.json not found", "run build:configure through eas-cli (see eas-app-stores)")
    else:
        checked += 1
        ej = load_json(eas)
        if ej is None:
            add(errors, "eas.json", "bad-json", "eas.json is not valid JSON", "fix the syntax")
        else:
            prod = as_dict(as_dict(ej).get("build")).get("production")
            if prod is None:
                add(errors, "eas.json", "no-production", "no build.production profile", "add a production profile")
            else:
                if prod.get("developmentClient"):
                    add(errors, "eas.json", "dev-client-prod", "production profile has developmentClient true", "remove it; production must not be a dev client")
                if prod.get("distribution") == "internal":
                    add(warnings, "eas.json", "internal-prod", "production profile uses internal distribution; it cannot go to the stores", "use store distribution (the default) for production")
                for k, v in as_dict(prod.get("env")).items():
                    if LOCAL_URL.search(str(v)):
                        add(errors, "eas.json", "local-url-prod", f"production env {k} points at a local or tunnel URL: {v}", "use the production backend URL")
                    if SECRET_NAME.match(k + "="):
                        add(warnings, "eas.json", "public-secret", f"production env {k} is EXPO_PUBLIC_ and looks like a secret", "EXPO_PUBLIC_ values ship inside the app; move the secret server-side")
            if "appVersionSource" not in as_dict(ej.get("cli")):
                add(notes, "eas.json", "app-version-source", "cli.appVersionSource not set", "set it ('remote' lets EAS manage build numbers)")

    gi = root / ".gitignore"
    ignored = gi.read_text(encoding="utf-8").splitlines() if gi.is_file() else []
    for envf in sorted(root.glob(".env*")):
        if not envf.is_file() or envf.name.endswith(".example"):
            continue
        checked += 1
        text = envf.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            if SECRET_NAME.match(line.strip()):
                add(warnings, envf.name, "public-secret", f"{line.split('=')[0]} is EXPO_PUBLIC_ and looks like a secret", "EXPO_PUBLIC_ values ship inside the app; move the secret server-side")
            if envf.name == ".env.production" and LOCAL_URL.search(line):
                add(errors, envf.name, "local-url-prod", f"local or tunnel URL in .env.production: {line.strip()[:80]}", "use the production URL")
        if not any(l.strip().startswith(".env") for l in ignored):
            add(warnings, envf.name, "env-not-ignored", f"{envf.name} exists but .gitignore has no .env rule", "add '.env*.local' or the file to .gitignore, and rotate anything committed")

    failed = bool(errors) or (a.strict and bool(warnings))
    if a.json:
        print(json.dumps({"tool": "check_release_readiness", "schema": 1, "root": str(root), "files_checked": checked,
                          "error_count": len(errors), "warning_count": len(warnings), "note_count": len(notes),
                          "errors": errors, "warnings": warnings, "notes": notes, "truncated": False}, indent=2))
    else:
        shown = 0
        for label, bucket in (("ERROR", errors), ("WARNING", warnings), ("NOTE", notes)):
            for it in bucket:
                if a.max_issues and shown >= a.max_issues:
                    break
                print(f"{label} {it['path']}: {it['message']} [{it['code']}]\n  fix: {it['fix']}")
                shown += 1
        print(f"Summary: {len(errors)} error(s), {len(warnings)} warning(s), {len(notes)} note(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
