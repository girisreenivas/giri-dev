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
  `vercel.json`, `.vercelignore`, `package.json` or build configuration only
  when the work item says to.
- Vercel builds a preview deployment for every pull request and posts its link
  on the pull request. Previews sit behind a Vercel login, so check your work
  locally.
- The site is React, TypeScript and Tailwind CSS, built with Vite (`npm run
  build` writes `dist/`). Routes live in `src/App.tsx`; content lives in
  `data/*.json` and `content/writing/*.md`. Don't add dependencies unless the
  work item says to; the stack is installed. No third-party scripts, trackers
  or requests: fonts are self-hosted.
- Check your work locally: `npm ci`, `npm run dev` for every acceptance
  criterion with no console errors, then `npm run build` and the checks in
  `scripts/README.md`.

## When you are done

1. Push the branch and open a pull request titled `GD-<n>: <summary>`, using
   the pull request template. Declare the risk honestly: the risk check
   compares it with the paths you changed.
2. Comment on the work item: what changed, the pull request link, how you
   checked each acceptance criterion, open questions, and minutes spent.
3. Log your time on the work item.
4. Move the work item to the review status. Do not merge.

## Risk and autonomy

Labels on the work item decide who merges:

| Label | Risk | Who merges |
| --- | --- | --- |
| `autonomy-l3` | Low: copy, styling, data entries, posts | The agent merges once every check passes |
| `autonomy-l2` | Medium: components and app code, data formats | Giri |
| `autonomy-l1` | High: dependencies, build and CI configuration, Vercel, repository settings, secrets, DNS | Giri, after pairing with the agent |

`scripts/risk-policy.json` maps paths to these levels. A pull request with a
failing check is never merged.

If you think a label is wrong, say so in your comment on the work item.
