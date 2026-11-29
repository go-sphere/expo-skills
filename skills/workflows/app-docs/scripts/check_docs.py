#!/usr/bin/env python3
"""Check an app's product docs: feature index <-> feature specs. Read-only, stdlib only.

Usage: check_docs.py DOCS_DIR [--gdd FILE] [--json] [--strict] [--max-issues N]
Exit: 0 no errors, 1 errors (or warnings with --strict), 2 bad target.
"""
import argparse
import json
import re
import sys
from pathlib import Path

STATUSES = {"idea", "specced", "in progress", "shipped", "changed - code pending", "cut"}
ROW = re.compile(r"^\|\s*\[([^\]]+)\]\(([^)\s]+)\)\s*\|\s*([^|]*?)\s*\|")
SPEC_STATUS = re.compile(r"\*\*Status:\*\*\s*([^\n]+)")
EM, EN = chr(0x2014), chr(0x2013)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace(EM, "-").replace(EN, "-")).strip().lower()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--gdd", default="PRODUCT.md", help="product doc file name inside TARGET")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--max-issues", type=int, default=0)
    a = ap.parse_args()

    root = Path(a.target)
    prod = root / a.gdd
    if not root.is_dir() or not prod.is_file():
        print(f"error: {prod} not found (pass the docs folder, or --gdd NAME)", file=sys.stderr)
        return 2

    errors, warnings, notes = [], [], []

    def add(bucket, path, line, code, msg, fix):
        bucket.append({"path": str(path), "line": line, "code": code, "message": msg, "fix": fix})

    text = prod.read_text(encoding="utf-8")
    rows = []
    for i, line in enumerate(text.splitlines(), 1):
        m = ROW.match(line)
        if m:
            rows.append((i, m.group(1), m.group(2), norm(m.group(3))))
    if not rows:
        add(notes, prod, 1, "no-index", "no feature index table found", "fine for a plain doc; leave its structure alone")

    indexed = set()
    for line, title, link, status in rows:
        target = (prod.parent / link.split("#")[0]).resolve()
        indexed.add(target)
        if status not in STATUSES:
            add(errors, prod, line, "bad-status", f"status '{status}' for '{title}' is not one of {sorted(STATUSES)}", "use the shared status words")
        if not target.is_file():
            add(errors, prod, line, "broken-link", f"link '{link}' for '{title}' does not exist", "create the spec or fix the path")
            continue
        m = SPEC_STATUS.search(target.read_text(encoding="utf-8"))
        if not m:
            add(warnings, target, 1, "no-status-header", "spec has no **Status:** header", "add '**Status:** <status>' under the title")
        elif norm(m.group(1)) != status:
            add(errors, target, 1, "status-mismatch", f"spec says '{norm(m.group(1))}', index says '{status}'", "make both agree")

    specs = sorted((root / "features").glob("*/spec.md")) if (root / "features").is_dir() else []
    for spec in specs:
        if spec.resolve() not in indexed and rows:
            add(warnings, spec, 1, "not-indexed", "feature spec is not in the feature index", "add an index row")

    n_assume = text.count("[ASSUMPTION]")
    if n_assume:
        add(notes, prod, 1, "assumptions", f"{n_assume} [ASSUMPTION] marker(s) in the product doc", "confirm or replace with the user's answer")

    failed = bool(errors) or (a.strict and bool(warnings))
    if a.json:
        print(json.dumps({"tool": "check_docs", "schema": 1, "root": str(root), "files_checked": len(rows) + 1,
                          "error_count": len(errors), "warning_count": len(warnings), "note_count": len(notes),
                          "errors": errors, "warnings": warnings, "notes": notes, "truncated": False}, indent=2))
    else:
        shown = 0
        for label, bucket in (("ERROR", errors), ("WARNING", warnings), ("NOTE", notes)):
            for it in bucket:
                if a.max_issues and shown >= a.max_issues:
                    break
                print(f"{label} {it['path']}:{it['line']}: {it['message']} [{it['code']}]\n  fix: {it['fix']}")
                shown += 1
        print(f"Summary: {len(errors)} error(s), {len(warnings)} warning(s), {len(notes)} note(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
