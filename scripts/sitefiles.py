"""Shared helpers for the giri.dev checks.

The site is whatever Vercel serves: every file in the repository except the
paths listed in .vercelignore. The checks apply the same rule, so they look at
exactly the pages and files a visitor can reach.
"""

from __future__ import annotations

import fnmatch
import os
import subprocess
from pathlib import Path

ALWAYS_IGNORED = {".git", "node_modules"}


def repo_root() -> Path:
    """The repository the checks run against: the git checkout that holds the current directory."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return Path(out)
    except (OSError, subprocess.CalledProcessError):
        return Path(__file__).resolve().parent.parent


ROOT = repo_root()


def ignore_patterns(root: Path = ROOT) -> list[str]:
    """The patterns in .vercelignore, without comments or blank lines."""
    path = root / ".vercelignore"
    if not path.is_file():
        return []
    patterns = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            patterns.append(line.strip("/"))
    return patterns


def is_served(rel: str, patterns: list[str] | None = None) -> bool:
    """Whether Vercel serves this repository-relative path.

    A pattern without a slash matches a file or folder name at any depth, as in
    .gitignore. A pattern with a slash matches from the repository root.
    """
    if patterns is None:
        patterns = ignore_patterns()
    parts = [part for part in rel.strip("/").split("/") if part]
    if any(part in ALWAYS_IGNORED for part in parts):
        return False
    for pattern in patterns:
        if "/" in pattern:
            prefixes = ("/".join(parts[:i]) for i in range(1, len(parts) + 1))
            if any(fnmatch.fnmatchcase(prefix, pattern) for prefix in prefixes):
                return False
        elif any(fnmatch.fnmatchcase(part, pattern) for part in parts):
            return False
    return True


def repo_files(root: Path = ROOT) -> list[str]:
    """Tracked files, plus new files that are not committed yet and not gitignored."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return sorted({path for path in out.split("\0") if path and (root / path).is_file()})


def site_files(suffix: str = "", root: Path = ROOT) -> list[str]:
    """Repository-relative paths of the files Vercel serves, optionally filtered by suffix."""
    patterns = ignore_patterns(root)
    return [path for path in repo_files(root) if path.endswith(suffix) and is_served(path, patterns)]


IN_ACTIONS = os.environ.get("GITHUB_ACTIONS") == "true"


def _escape_data(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _escape_property(text: str) -> str:
    return _escape_data(text).replace(":", "%3A").replace(",", "%2C")


def report(
    level: str,
    message: str,
    file: str | None = None,
    line: int | None = None,
    title: str | None = None,
) -> None:
    """Print one finding. In GitHub Actions it becomes an annotation on the pull request."""
    if IN_ACTIONS:
        props = []
        if file:
            props.append(f"file={_escape_property(file)}")
        if line:
            props.append(f"line={line}")
        if title:
            props.append(f"title={_escape_property(title)}")
        joined = " " + ",".join(props) if props else ""
        print(f"::{level}{joined}::{_escape_data(message)}", flush=True)
    else:
        where = file or ""
        if file and line:
            where += f":{line}"
        prefix = f"{where}: " if where else ""
        print(f"{level.upper()}: {prefix}{message}", flush=True)


def summary(markdown: str) -> None:
    """Add markdown to the job summary in GitHub Actions, or print it when run locally."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(markdown.rstrip() + "\n\n")
    else:
        print(markdown.rstrip() + "\n")
