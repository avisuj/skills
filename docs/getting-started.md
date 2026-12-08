# Getting started

From a fresh copy of this repo to your first skill run. About 30 minutes, most of it answering your agent's setup questions.

## 1. Pick your skills

You don't need all of them. Pick the ones you want from the [README](../README.md), and note two dependencies:

- **Play researcher** and **capability lattice** both need your sales playbook in the [shared plays record](../skills/shared/).
- **Weekly check-in** and **goodreads** read the development plan that **month in review** keeps. Set up month in review first, or at least its plan.

## 2. Copy the repo

Fork it or clone it. Keep your copy public or private; it will never hold your data either way.

```
git clone https://github.com/avisuj/skills.git
```

## 3. Get an agent and YouSpot connected

You need:

- **An agent** that can read files, run Python 3 and use MCP connectors. The skills were written for Claude, which loads them natively. Other agents such as Codex or GitHub Copilot can follow the same `SKILL.md` files and will substitute where a Claude-only tool is named.
- **A YouSpot account**, connected to your agent as an MCP connector. It signs in with OAuth, so your data stays behind your own login. Ask your agent to "check that YouSpot is connected" before going further.

## 4. Connect what your skills use

| Skill | Needs | Optional |
|---|---|---|
| Territory assignment | Web search | |
| Play researcher | Web search | ZoomInfo |
| Capability lattice | Web search, Microsoft release communications (roadmap) | ZoomInfo |
| Weekly check-in | | Chat history |
| Month in review | | Calendar, email, documents, your blog |
| Health tracker | PDF reading | A wearables connector (Oura, Withings and others) |
| Financial tracking | Web search | |
| Goodreads | Web fetch, browser control signed in to Goodreads and Audible | |

All of them need YouSpot.

## 5. Set each skill up

Open your agent in the repo and say:

> Set up `<skill>` for me.

It reads the skill's files, interviews you for what the skill's `profile` needs (your regions, your goals, your reading slots), and saves your answers to your YouSpot. [AGENTS.md](../AGENTS.md) tells it how. For the selling skills, first edit [`skills/shared/ORG.md`](../skills/shared/ORG.md) (your company, verticals and brand) and run `python3 build.py --sync`, then say "set up the shared plays record" and walk your agent through your playbook.

## 6. Run it

Either:

- **Run from the repo.** Say what you want ("build a capability lattice for Acme Health"). Point the agent at `skills/<skill>/` the first time if it doesn't find it on its own.
- **Install it.** `python3 build.py <skill>` writes `dist/<skill>.skill`; upload that wherever your agent installs skills. Installed skills start automatically when your request matches them.

Every run reads your data from YouSpot and writes back only what changed, so nothing needs reinstalling after a run.

## 7. Optional: dashboards

Each skill has a dashboard page that reads your YouSpot data live when opened. My links won't show your data. Build your own from `live/` (see [dashboards.md](dashboards.md)) and publish them wherever your agent hosts pages.

## Before you commit

Run `python3 tools/ci.py`. It checks that the skill folders are in sync, that every hand-off between skills is declared on both sides, that links work, and that nothing personal is in the files. GitHub runs it on every pull request.

## When something's unclear

Ask your agent. Everything it needs to answer is in this repo.
