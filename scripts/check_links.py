#!/usr/bin/env python3
"""Broken-link check for giri.dev.

Every local link and asset reference in the site's HTML must point at a file
that Vercel serves, and every #fragment must match an id on the target page.

External links (http, https, mailto and the like) are not fetched. Most of
the site's outside links go to Jira and a private GitHub repository, which
need a login, and fetching them would make CI flaky. Links that JavaScript
adds at runtime are not seen here either; the browser check fails on any
script, style or data file that does not load.
"""

from __future__ import annotations

import posixpath
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

from sitefiles import ROOT, ignore_patterns, is_served, report, site_files, summary

URL_ATTRIBUTES = {
    ("a", "href"),
    ("area", "href"),
    ("link", "href"),
    ("use", "href"),
    ("script", "src"),
    ("img", "src"),
    ("iframe", "src"),
    ("embed", "src"),
    ("source", "src"),
    ("track", "src"),
    ("audio", "src"),
    ("video", "src"),
    ("video", "poster"),
    ("object", "data"),
    ("form", "action"),
}
SRCSET_ATTRIBUTES = {("img", "srcset"), ("source", "srcset")}
EXTERNAL_SCHEMES = {"http", "https", "mailto", "tel", "sms", "ftp", "data", "blob", "javascript"}


class PageParser(HTMLParser):
    """Collects the URL references and the anchor ids on one page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.references: list[tuple[int, str]] = []
        self.anchors: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line = self.getpos()[0]
        for name, value in attrs:
            if value is None:
                continue
            if name == "id" or (tag == "a" and name == "name"):
                self.anchors.add(value)
            if (tag, name) in URL_ATTRIBUTES:
                self.references.append((line, value.strip()))
            elif (tag, name) in SRCSET_ATTRIBUTES:
                for candidate in value.split(","):
                    words = candidate.split()
                    if words:
                        self.references.append((line, words[0]))


_parsed: dict[str, PageParser] = {}


def parse(rel: str) -> PageParser:
    if rel not in _parsed:
        parser = PageParser()
        parser.feed((ROOT / rel).read_text(encoding="utf-8", errors="replace"))
        parser.close()
        _parsed[rel] = parser
    return _parsed[rel]


def is_external(url: str) -> bool:
    if url.startswith("//"):
        return True
    scheme = urlsplit(url).scheme.lower()
    return scheme in EXTERNAL_SCHEMES


def problem_with(page: str, url: str, patterns: list[str]) -> str | None:
    """Why a local reference on `page` is broken, or None if it resolves."""
    parts = urlsplit(url)
    if parts.scheme:
        return f"unsupported scheme '{parts.scheme}'"
    path = unquote(parts.path)
    if not path:
        target = "/" + page
    elif path.startswith("/"):
        target = path
    else:
        target = posixpath.join(posixpath.dirname("/" + page), path)
    wants_folder = target.endswith("/")
    # Browsers resolve ../ past the site root to the root, and so does normpath.
    target = posixpath.normpath(target).lstrip("/")
    if target in ("", "."):
        target = "index.html"
    elif wants_folder or (ROOT / target).is_dir():
        target = posixpath.join(target, "index.html")
    if not (ROOT / target).is_file():
        return f"{target} does not exist"
    if not is_served(target, patterns):
        return f"{target} is listed in .vercelignore, so the site does not serve it"
    fragment = unquote(parts.fragment)
    if fragment and fragment != "top" and target.endswith(".html"):
        if fragment not in parse(target).anchors:
            return f"{target} has no element with id '{fragment}'"
    return None


def main() -> int:
    patterns = ignore_patterns()
    pages = site_files(".html")
    if not pages:
        summary("### Broken links\n\nNo HTML pages found, so there is nothing to check.")
        return 0

    local = external = 0
    broken: list[tuple[str, int, str, str]] = []
    for page in pages:
        for line, url in parse(page).references:
            if not url:
                continue
            if is_external(url):
                external += 1
                continue
            local += 1
            problem = problem_with(page, url, patterns)
            if problem:
                broken.append((page, line, url, problem))
                report("error", f"Broken link {url}: {problem}", file=page, line=line, title="Broken link")

    lines = [
        "### Broken links",
        "",
        f"Checked {local} local links and assets on {len(pages)} pages. "
        f"Skipped {external} external links, which this check does not fetch.",
    ]
    if broken:
        lines += ["", "| Page | Line | Link | Problem |", "| --- | --- | --- | --- |"]
        lines += [f"| `{page}` | {line} | `{url}` | {problem} |" for page, line, url, problem in broken]
    else:
        lines += ["", "No broken links."]
    summary("\n".join(lines))
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
