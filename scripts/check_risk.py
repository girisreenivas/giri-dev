#!/usr/bin/env python3
"""Risk check for giri.dev pull requests.

The pull request template asks the author, person or agent, to declare a risk
(Risk: low, medium or high) and the autonomy that goes with it (Autonomy: L3,
L2 or L1). This check classifies every changed path with scripts/risk-policy.json
and fails when:

- the declaration is missing, or names more than one level;
- the declared risk is lower than the riskiest changed path;
- the declared autonomy does not match the declared risk.

In CI the workflow runs the base branch's copy of this script and its policy,
so a pull request cannot loosen the check that judges it.

Run it locally before opening a pull request:
    python3 scripts/check_risk.py --base origin/main --body-file my-pr-description.md
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from sitefiles import report, summary

LEVELS = ["low", "medium", "high"]
AUTONOMY = {"low": "L3", "medium": "L2", "high": "L1"}


def glob_regex(pattern: str) -> re.Pattern[str]:
    """Glob to regex: ** spans folders, * and ? stay within one folder."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def load_policy(path: Path) -> tuple[list[dict], dict]:
    policy = json.loads(path.read_text(encoding="utf-8"))
    rules = policy["rules"]
    for rule in rules:
        if rule["risk"] not in LEVELS:
            raise ValueError(f"unknown risk '{rule['risk']}' in {path}")
        rule["_regex"] = [glob_regex(p) for p in rule["paths"]]
    return rules, policy["default"]


def changed_paths(base: str, head: str) -> list[tuple[str, str]]:
    """(path, added|modified|deleted) for each path the pull request changes."""
    out = subprocess.run(
        ["git", "diff", "--name-status", "-M", "-z", f"{base}...{head}"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    fields = out.split("\0")
    changes: list[tuple[str, str]] = []
    i = 0
    while i < len(fields) and fields[i]:
        status = fields[i]
        if status[0] in "RC":
            old, new = fields[i + 1], fields[i + 2]
            if status[0] == "R":
                changes.append((old, "deleted"))
            changes.append((new, "added"))
            i += 3
        else:
            kind = {"A": "added", "D": "deleted"}.get(status[0], "modified")
            changes.append((fields[i + 1], kind))
            i += 2
    return changes


def classify(path: str, kind: str, rules: list[dict], default: dict) -> dict:
    for rule in rules:
        if rule.get("when") and rule["when"] != kind:
            continue
        if any(regex.match(path) for regex in rule["_regex"]):
            return rule
    return default


def declaration(body: str) -> tuple[str | None, str | None, list[str]]:
    """The risk and autonomy the pull request declares, and any problems with them."""
    text = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    heading = re.search(r"(?im)^#+\s*risk\b.*$", text)
    if heading:
        rest = text[heading.end() :]
        following = re.search(r"(?m)^#+\s", rest)
        text = rest[: following.start()] if following else rest

    problems: list[str] = []
    risk = autonomy = None

    found = re.search(r"(?i)\brisk\b[^:\n]*:([^.\n]*)", text)
    levels = sorted({w.lower() for w in re.findall(r"(?i)\b(low|medium|high)\b", found.group(1))}, key=LEVELS.index) if found else []
    if len(levels) == 1:
        risk = levels[0]
    elif not found:
        problems.append("No 'Risk:' line. Fill in the Risk and autonomy section of the pull request template.")
    elif not levels:
        problems.append("The 'Risk:' line names no level. Write Risk: low, Risk: medium or Risk: high.")
    else:
        problems.append(f"The 'Risk:' line names {', '.join(levels)}. Keep exactly one.")

    found = re.search(r"(?i)\bautonomy\b[^:\n]*:([^.\n]*)", text)
    labels = sorted({w.upper() for w in re.findall(r"(?i)\bL[123]\b", found.group(1))}) if found else []
    if len(labels) == 1:
        autonomy = labels[0]
    elif not found:
        problems.append("No 'Autonomy:' line. Fill in the Risk and autonomy section of the pull request template.")
    elif not labels:
        problems.append("The 'Autonomy:' line names no level. Write Autonomy: L3, L2 or L1.")
    else:
        problems.append(f"The 'Autonomy:' line names {', '.join(labels)}. Keep exactly one.")

    if risk and autonomy and AUTONOMY[risk] != autonomy:
        problems.append(f"Risk {risk} goes with autonomy {AUTONOMY[risk]}, not {autonomy}.")
    return risk, autonomy, problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare a pull request's declared risk with the paths it changes.")
    parser.add_argument("--base", required=True, help="base commit or branch, such as origin/main")
    parser.add_argument("--head", default="HEAD", help="head commit or branch (default: HEAD)")
    parser.add_argument("--body-file", help="read the pull request description from this file instead of $PR_BODY")
    parser.add_argument("--policy", default=str(Path(__file__).with_name("risk-policy.json")))
    args = parser.parse_args()

    body = Path(args.body_file).read_text(encoding="utf-8") if args.body_file else os.environ.get("PR_BODY", "")
    rules, default = load_policy(Path(args.policy))
    changes = changed_paths(args.base, args.head)

    needed = "low"
    rows = []
    for path, kind in changes:
        rule = classify(path, kind, rules, default)
        rows.append((path, kind, rule["risk"], rule["why"]))
        if LEVELS.index(rule["risk"]) > LEVELS.index(needed):
            needed = rule["risk"]

    risk, autonomy, problems = declaration(body)
    if risk and LEVELS.index(risk) < LEVELS.index(needed):
        drivers = [f"{path} ({why})" for path, _, level, why in rows if level == needed]
        more = f", and {len(drivers) - 5} more" if len(drivers) > 5 else ""
        problems.append(
            f"Declared risk is {risk}, but this pull request changes paths that need {needed}: "
            + "; ".join(drivers[:5])
            + more
            + f". Declare Risk: {needed}. Autonomy: {AUTONOMY[needed]}."
        )

    for problem in problems:
        report("error", problem, title="Risk check")

    declared = f"{risk} ({autonomy})" if risk else "not declared"
    verdict = "Fails" if problems else "Passes"
    lines = [
        "### Risk check",
        "",
        f"Declared: **{declared}**. The changed paths need: **{needed}**. {verdict}.",
        "",
        "| Path | Change | Risk | Why |",
        "| --- | --- | --- | --- |",
        *[f"| `{path}` | {kind} | {level} | {why} |" for path, kind, level, why in rows[:100]],
    ]
    if len(rows) > 100:
        lines.append(f"\n…and {len(rows) - 100} more paths.")
    if problems:
        lines += ["", *[f"- {problem}" for problem in problems]]
    summary("\n".join(lines))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
