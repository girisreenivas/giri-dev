# Checks

Every pull request runs five checks. HTML, links and the browser check first
build the site (`npm ci && npm run build`) and check `dist/`, which is what
Vercel serves. Each shows as its own check on the pull
request, and a failing check marks the pull request red. A red pull request is
not merged, whatever its risk (see the factory rules in Confluence).

| Check | What fails it | Script | Workflow |
| --- | --- | --- | --- |
| HTML validation | Invalid markup in the built HTML | `check_html.py` (html-validate, rules in `htmlvalidate.json`) | `quality.yml` |
| Broken links | A local link or asset that isn't in the build, or a `#fragment` with no matching id | `check_links.py` | `quality.yml` |
| Data schema | A `data/*.json` file that doesn't parse, doesn't match `schemas/<name>.schema.json`, or has no schema | `check_data.py` | `quality.yml` |
| Accessibility and console | An axe-core WCAG 2.1 A or AA violation on any route, in light or dark mode, a console error, or a same-origin request that fails | `check_browser.py` | `quality.yml` |
| Declared risk | A declared risk lower than the riskiest changed path, a missing or ambiguous declaration, or autonomy that doesn't match the risk | `check_risk.py` (rules in `risk-policy.json`) | `risk.yml` |

The browser check visits `/`, `/factory`, a not-found route of each kind, and
one route per entry in `data/projects.json` and `data/posts.json`, in light
and dark mode. The home page is also checked in every palette (nord, gruvbox,
rosé pine).

## Run the checks locally

From the repository root, after `npm ci && npm run build`:

```sh
python3 scripts/check_links.py
python3 scripts/check_html.py

python3 -m venv .venv && . .venv/bin/activate
pip install -r scripts/requirements-data.txt -r scripts/requirements-browser.txt
python scripts/check_data.py

npm install --no-save --prefix /tmp/axe axe-core@4.14.1
python scripts/check_browser.py --axe /tmp/axe/node_modules/axe-core/axe.min.js   # needs Google Chrome

python3 scripts/check_risk.py --base origin/main --body-file my-pr-description.md
```

## How the risk check decides

The pull request template has a line such as `Risk: medium. Autonomy: L2.`
The check classifies each changed path with the first matching rule in
`risk-policy.json`, takes the highest level, and fails if the declared risk is
lower. Declaring a higher risk than needed is allowed.

| Paths | Risk |
| --- | --- |
| `.github/`, `vercel.json`, `.vercelignore`, dependencies and build configuration, `scripts/` (except schemas), `AGENTS.md`, `CLAUDE.md` | high |
| `src/` components and app code, `scripts/schemas/` (data formats), anything no rule covers | medium |
| `data/*.json` entries, `content/` posts, CSS, `public/` files, Markdown docs | low |

A path can't tell a copy edit from a structural change, so changes in `src/`
count as medium. Keep copy in data files to keep copy edits low risk.

In CI the risk check runs the base branch's copy of `check_risk.py` and
`risk-policy.json`, so a pull request can't loosen the check that judges it.
The workflow file itself still comes from the pull request. Protecting it
needs required reviews on `.github/`, which this repository's plan doesn't
offer (see Known gaps).

## When a data format changes

`check_data.py` matches `data/<name>.json` to `schemas/<name>.schema.json`.
If a work item changes the fields in a data file, change its schema in the
same pull request. Schema changes count as medium risk.

## Known gaps

- External links are not fetched. Most go to Jira or the private repository,
  which need a login.
- Links that React renders are not followed by the link check. The browser
  check visits every route and fails if a script, style or data file fails to
  load.
- The declared risk comes from the pull request itself. The risk label on the
  Jira work item is not compared yet, because that needs a Jira API token in
  GitHub secrets.
