#!/usr/bin/env python3
"""Browser check for giri.dev: accessibility, console errors and failed requests.

Serves the site locally (only the files Vercel would serve) and opens every page
in headless Chrome, in light mode and in dark mode. On each page it runs axe-core
against WCAG 2.1 levels A and AA. The check fails on any accessibility violation,
any console error or uncaught exception, and any same-origin request that fails.

Needs Playwright (pip install -r scripts/requirements-browser.txt), Google Chrome,
and axe.min.js from the axe-core npm package (pass its path with --axe).
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

from sitefiles import ROOT, ignore_patterns, is_served, report, site_files, summary

AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]
# Browsers ask for /favicon.ico on their own, and the site has none yet.
IGNORED_PATHS = {"/favicon.ico"}

AXE_RUN = """async (tags) => {
  const result = await axe.run(document, {
    runOnly: { type: 'tag', values: tags },
    resultTypes: ['violations'],
  });
  return result.violations.map((v) => ({
    id: v.id,
    impact: v.impact,
    help: v.help,
    helpUrl: v.helpUrl,
    count: v.nodes.length,
    targets: v.nodes.slice(0, 3).map((n) => n.target.join(' ')),
  }));
}"""


class SiteHandler(SimpleHTTPRequestHandler):
    """Serves the repository the way Vercel does: paths in .vercelignore return 404."""

    patterns: list[str] = []

    def send_head(self):  # noqa: ANN201 - signature comes from the base class
        rel = unquote(urlsplit(self.path).path).lstrip("/")
        if rel and not is_served(rel.rstrip("/"), self.patterns):
            self.send_error(404, "Not served")
            return None
        return super().send_head()

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 - base class name
        pass


def page_urls(pages: list[str]) -> list[tuple[str, str]]:
    """(URL path, source file) for every page, plus a detail page for each project slug."""
    urls = [("/" if page == "index.html" else "/" + page, page) for page in pages]
    if "project.html" in pages:
        slugs: list[str] = []
        try:
            projects = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
            slugs = [p["slug"] for p in projects if isinstance(p, dict) and isinstance(p.get("slug"), str)]
        except (OSError, ValueError, TypeError):
            pass
        urls += [(f"/project.html?slug={quote(slug)}", "project.html") for slug in slugs]
        urls.append(("/project.html?slug=no-such-project", "project.html"))
    return urls


def launch(playwright, chrome: str | None):  # noqa: ANN001, ANN201 - Playwright types
    if chrome:
        return playwright.chromium.launch(executable_path=chrome)
    try:
        return playwright.chromium.launch(channel="chrome")
    except PlaywrightError:
        found = shutil.which("google-chrome") or shutil.which("google-chrome-stable") or shutil.which("chromium")
        if not found:
            raise
        return playwright.chromium.launch(executable_path=found)


def check_page(context, base: str, url: str, axe: str) -> tuple[list[str], list[dict]]:  # noqa: ANN001
    problems: list[str] = []
    page = context.new_page()

    def on_console(message) -> None:  # noqa: ANN001
        # Failed loads also appear as responses below, with their path.
        if message.type == "error" and not message.text.startswith("Failed to load resource"):
            problems.append(f"console error: {message.text}")

    def on_response(response) -> None:  # noqa: ANN001
        path = urlsplit(response.url).path
        if response.url.startswith(base) and response.status >= 400 and path not in IGNORED_PATHS:
            problems.append(f"{path} returned HTTP {response.status}")

    def on_request_failed(request) -> None:  # noqa: ANN001
        path = urlsplit(request.url).path
        if request.url.startswith(base) and path not in IGNORED_PATHS:
            problems.append(f"{path} failed to load: {request.failure}")

    page.on("console", on_console)
    page.on("pageerror", lambda exc: problems.append(f"uncaught exception: {exc}"))
    page.on("response", on_response)
    page.on("requestfailed", on_request_failed)
    violations: list[dict] = []
    try:
        page.goto(base + url, wait_until="networkidle", timeout=20_000)
        page.add_script_tag(path=axe)
        violations = page.evaluate(AXE_RUN, AXE_TAGS)
    except PlaywrightError as exc:
        problems.append(f"the page could not be checked: {exc.message.splitlines()[0]}")
    finally:
        page.close()
    return problems, violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Accessibility, console and request check for every page.")
    parser.add_argument("--axe", required=True, help="path to axe.min.js from the axe-core npm package")
    parser.add_argument("--chrome", help="path to a Chrome binary (default: Playwright's 'chrome' channel)")
    args = parser.parse_args()

    axe = Path(args.axe)
    if not axe.is_file():
        report("error", f"axe-core was not found at {axe}", title="Browser check")
        return 1
    pages = site_files(".html")
    if not pages:
        summary("### Accessibility and console\n\nNo HTML pages found, so there is nothing to check.")
        return 0

    SiteHandler.patterns = ignore_patterns()
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SiteHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    failures = 0
    rows: list[str] = []
    try:
        with sync_playwright() as playwright:
            browser = launch(playwright, args.chrome)
            for scheme in ("light", "dark"):
                context = browser.new_context(color_scheme=scheme, bypass_csp=True)
                for url, source in page_urls(pages):
                    problems, violations = check_page(context, base, url, str(axe))
                    for problem in problems:
                        report("error", f"{url} in {scheme} mode: {problem}", file=source, title="Browser check")
                    for v in violations:
                        examples = ", ".join(v["targets"])
                        report(
                            "error",
                            f"{url} in {scheme} mode: {v['help']} [{v['id']}, {v['impact']}] "
                            f"on {v['count']} element(s), such as {examples}. {v['helpUrl']}",
                            file=source,
                            title="Accessibility",
                        )
                    failures += len(problems) + len(violations)
                    rows.append(f"| `{url}` | {scheme} | {len(violations)} | {len(problems)} |")
                context.close()
            browser.close()
    finally:
        server.shutdown()

    summary(
        "\n".join(
            [
                "### Accessibility and console",
                "",
                "axe-core rules: WCAG 2.1 A and AA. Each page is checked in light and dark mode.",
                "",
                "| Page | Mode | Accessibility violations | Console and request problems |",
                "| --- | --- | --- | --- |",
                *rows,
            ]
        )
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
