#!/usr/bin/env python3
"""HTML validation for giri.dev.

Runs html-validate, with the rules in scripts/htmlvalidate.json, on every HTML
file in the built site (dist/). Needs Node.js 20 or later; npx fetches the pinned version.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys

from sitefiles import ROOT, report, site_files, summary

HTML_VALIDATE = "html-validate@11.29.0"
CONFIG = "scripts/htmlvalidate.json"


def main() -> int:
    pages = site_files(".html")
    if not pages:
        summary("### HTML validation\n\nNo HTML pages found, so there is nothing to check.")
        return 0

    npx = shutil.which("npx")
    if not npx:
        report("error", "npx was not found. Install Node.js 20 or later to run this check.", title="HTML validation")
        return 1

    proc = subprocess.run(
        [npx, "--yes", HTML_VALIDATE, "--config", CONFIG, "--formatter", "json", *[f"dist/{p}" for p in pages]],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    try:
        results = json.loads(proc.stdout or "[]")
    except json.JSONDecodeError:
        detail = (proc.stderr or proc.stdout).strip()[-800:]
        report("error", f"html-validate did not return results: {detail}", title="HTML validation")
        return 1

    errors = 0
    rows = []
    for result in results:
        page = result.get("filePath", "")
        if page.startswith(str(ROOT) + "/"):
            page = page[len(str(ROOT)) + 1 :]
        for message in result.get("messages", []):
            level = "error" if message.get("severity") == 2 else "warning"
            errors += level == "error"
            text = f"{message.get('message')} ({message.get('ruleId')})"
            report(level, text, file=page, line=message.get("line"), title="HTML validation")
            rows.append(f"| `{page}` | {message.get('line')} | {level} | {text} |")

    if proc.returncode not in (0, 1) or (proc.returncode == 1 and not errors):
        detail = (proc.stderr or proc.stdout).strip()[-800:]
        report("error", f"html-validate exited with code {proc.returncode}: {detail}", title="HTML validation")
        return 1

    lines = ["### HTML validation", "", f"Validated {len(pages)} pages with {HTML_VALIDATE}."]
    if rows:
        lines += ["", "| Page | Line | Level | Message |", "| --- | --- | --- | --- |", *rows]
    else:
        lines += ["", "Every page is valid."]
    summary("\n".join(lines))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
