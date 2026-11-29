#!/usr/bin/env python3
"""Validate every skill in this repo. Stdlib only.

Checks: frontmatter (name equals directory, description length and 'Not for' clause), body size,
required sections, bundled resource links resolve, agents/openai.yaml fields, marketplace
bundles, README catalog. Errors fail the run; warnings fail only with --strict.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    fm, key, buf = {}, None, []
    for line in m.group(1).splitlines():
        km = re.match(r"^([a-z-]+):\s*(.*)$", line)
        if km and not line.startswith(" "):
            if key:
                fm[key] = " ".join(buf).strip()
            key, rest = km.group(1), km.group(2).strip()
            buf = [] if rest in (">", "|") else [rest]
        elif key:
            buf.append(line.strip())
    if key:
        fm[key] = " ".join(buf).strip()
    return fm, text[m.end():]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    errors, warnings = [], []
    skill_files = sorted((ROOT / "skills").glob("*/*/SKILL.md"))
    names = []
    for sf in skill_files:
        d = sf.parent
        rel = sf.relative_to(ROOT)
        text = sf.read_text(encoding="utf-8")
        fm, body = frontmatter(text)
        if fm is None:
            errors.append(f"{rel}: missing frontmatter")
            continue
        extra = set(fm) - {"name", "description"}
        if extra:
            errors.append(f"{rel}: unexpected frontmatter keys {sorted(extra)}")
        name, desc = fm.get("name", ""), fm.get("description", "")
        names.append(name)
        if not NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{rel}: bad name '{name}'")
        if name != d.name:
            errors.append(f"{rel}: name '{name}' does not match directory '{d.name}'")
        if not desc or len(desc) > 1024:
            errors.append(f"{rel}: description empty or over 1024 chars ({len(desc)})")
        if "<" in desc or ">" in desc:
            errors.append(f"{rel}: description contains angle brackets")
        if "Not for" not in desc:
            warnings.append(f"{rel}: description has no 'Not for' clause")
        if len(desc) > 700:
            warnings.append(f"{rel}: description is {len(desc)} chars (aim for 300 to 700)")
        if len(text.splitlines()) > 500:
            errors.append(f"{rel}: over 500 lines")
        for heading in ("## When to use", "## Gotchas", "## Version notes"):
            if heading not in body:
                warnings.append(f"{rel}: missing '{heading}'")
        # resource links: backticked or markdown paths under references/ scripts/ assets/
        # Only the Resources section is checked: elsewhere paths may name another skill's files
        # or the user's project (for example assets/icon.png).
        res = re.search(r"^## Resources\n(.*?)(?=^## |\Z)", body, re.S | re.M)
        for m in re.finditer(r"((?:references|scripts|assets)/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)", res.group(1) if res else ""):
            if not (d / m.group(1)).exists():
                errors.append(f"{rel}: referenced file '{m.group(1)}' does not exist")
        for sc in sorted((d / "scripts").glob("*")) if (d / "scripts").is_dir() else []:
            if f"scripts/{sc.name}" not in body:
                errors.append(f"{rel}: script '{sc.name}' is not mentioned in SKILL.md")
        for ref in sorted((d / "references").glob("*.md")) if (d / "references").is_dir() else []:
            if f"references/{ref.name}" not in body:
                errors.append(f"{rel}: reference '{ref.name}' is not linked from SKILL.md")
        oy = d / "agents" / "openai.yaml"
        if not oy.is_file():
            warnings.append(f"{rel}: no agents/openai.yaml")
        else:
            t = oy.read_text(encoding="utf-8")
            sd = re.search(r'short_description:\s*"([^"]*)"', t)
            dp = re.search(r'default_prompt:\s*"([^"]*)"', t)
            if not re.search(r'display_name:\s*"[^"]+"', t):
                errors.append(f"{oy.relative_to(ROOT)}: missing display_name")
            if not sd or not 25 <= len(sd.group(1)) <= 64:
                errors.append(f"{oy.relative_to(ROOT)}: short_description must be 25 to 64 chars")
            if not dp or f"${name}" not in dp.group(1):
                errors.append(f"{oy.relative_to(ROOT)}: default_prompt must mention ${name}")
    if len(set(names)) != len(names):
        errors.append("duplicate skill names")

    mk = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    on_disk = {"./" + str(sf.parent.relative_to(ROOT)) for sf in skill_files}
    for plug in mk["plugins"]:
        for s in plug.get("skills", []):
            if s not in on_disk:
                errors.append(f"marketplace '{plug['name']}': '{s}' is not a skill directory")
    allp = next((p for p in mk["plugins"] if p["name"] == "expo-flow"), None)
    if not allp:
        errors.append("marketplace has no 'expo-flow' bundle")
    else:
        for s in sorted(on_disk - set(allp["skills"])):
            errors.append(f"marketplace 'expo-flow' is missing {s}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for n in names:
        if f"`{n}`" not in readme:
            errors.append(f"README.md does not list `{n}`")

    for w in warnings:
        print("WARNING", w)
    for e in errors:
        print("ERROR", e)
    print(f"Summary: {len(skill_files)} skills, {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors or (a.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
