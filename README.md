# giri.dev

A gallery of things I build with AI. Every change ships through a small software
factory on Jira, with people and coding agents working from one board.

- Hosting: Vercel. Every pull request gets a preview deployment; `main` deploys to production.
- How agents work in this repository: [AGENTS.md](AGENTS.md)

## Run locally

```sh
npm ci
npm run dev      # http://localhost:5173
npm run build    # writes dist/, which Vercel serves
```

React, TypeScript, Tailwind CSS and Vite. The design is ported from a Lovable
prototype ("Terminal · panes"). Checks: [scripts/README.md](scripts/README.md).

## How changes ship

1. Each change starts as a work item in the GD Jira space.
2. Branches, commits and pull requests carry the work item key (for example
   `GD-12`), which links them to the work item in Jira.
3. Vercel deploys each pull request as a preview and each merge to `main` to production.
4. A change counts as done only once the live site confirms it.
