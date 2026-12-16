# Instructions for coding agents

This site is built by a small software factory run on Jira. Every change starts
from a work item in the **GD** space on https://giri-sreenivas.atlassian.net.

- Product spec: https://giri-sreenivas.atlassian.net/wiki/spaces/GDF/pages/1507329/giri.dev+v1+spec
- Factory rules: https://giri-sreenivas.atlassian.net/wiki/spaces/GDF/pages/1474562/Factory+rules

If you can reach Jira and Confluence (for example through the Atlassian MCP
server), read the work item, its comments and the spec section it links. The
rules below are the short version of the factory rules page.

## Before you write code

1. Read the work item and every comment on it. A readiness review may have
   tightened the acceptance criteria.
2. If anything is unclear, post your question as a comment on the work item and
   stop until someone answers.
3. Move the work item to the in-progress status.

## While you work

- Branch from `main` as `GD-<n>-<short-name>`. Never commit to `main`.
- Commit messages start with the key: `GD-<n>: <imperative summary>`.
- Stay inside the work item's boundaries. Touch `.github/workflows/`,
  `vercel.json` or `.vercelignore` only when the work item says to.
- Vercel builds a preview deployment for every pull request and posts its link
  on the pull request. Previews sit behind a Vercel login, so check your work
  locally.
- The site is static HTML, CSS and plain JavaScript. No build step, frameworks,
  npm packages, web fonts or third-party scripts.
- Check your work locally (`python3 -m http.server 8000`, then open
  http://localhost:8000): every acceptance criterion, plus no errors in the
  browser console.

## When you are done

1. Push the branch and open a pull request titled `GD-<n>: <summary>`, using
   the pull request template.
2. Comment on the work item: what changed, the pull request link, how you
   checked each acceptance criterion, open questions, and minutes spent.
3. Log your time on the work item.
4. Move the work item to the review status. Do not merge.

## Risk and autonomy

Labels on the work item decide who merges:

| Label | Risk | Who merges |
| --- | --- | --- |
| `autonomy-l3` | Low: copy, styling, data entries, a page that touches no shared code | Auto-merge once every check passes |
| `autonomy-l2` | Medium: shared JavaScript, data formats, page structure | Giri |
| `autonomy-l1` | High: CI workflows, Vercel configuration, repository settings, secrets, DNS | Giri, after pairing with the agent |

If you think a label is wrong, say so in your comment on the work item.
