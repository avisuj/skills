# skills

Eight AI agent skills I use every week (three for selling, five for running my life), plus the YouSpot agents that keep their data current in the background. Copy the repo, connect your own data, and your agent can run the skills for you.

**You don't need me to explain any of this.** Point your agent at this repo and ask it. [`AGENTS.md`](AGENTS.md) tells it how to answer questions, set a skill up for you, and run one.

---

## The idea in one minute

A skill here is a folder of plain instructions (`SKILL.md`) plus a few scripts. The agent reads the instructions and does the work: research, a spreadsheet, a reflection, a dashboard update.

Three rules shape everything else:

1. **Skills hold no personal data.** Instructions and code live in this public repo. Your data lives in your own YouSpot account, behind your own sign-in. The same skill works for anyone.
2. **Every skill checks the brain first and publishes to it last.** It reads what earlier runs and other skills already found, then saves a short dated note. Skills build on each other instead of starting over.
3. **Dashboards hold no data either.** Each one is a web page that reads your YouSpot data when it opens, so it is always current and safe to share as a link.

```mermaid
flowchart LR
    R["This repo<br/>instructions + code"] -->|agent reads| A["Your agent<br/>Claude, Codex, Copilot…"]
    A <-->|reads and writes, OAuth| Y[("Your YouSpot<br/>store + brain notes")]
    Y -->|read live on open| D["Dashboards"]
```

## The skills

### Selling

I sell Microsoft business applications into healthcare and manufacturing. These three take a raw list of accounts to a researched, prioritized plan for one of them.

| Skill | What it does | Ask it |
|---|---|---|
| [Territory assignment](skills/account-territory-assignment-skill/) | Sorts a list of accounts into sales regions by headquarters | "Assign these 40 accounts to regions" |
| [Account play researcher](skills/account-play-researcher/) | Researches several companies and scores which of your sales plays fits each, as a heat map | "Score these six companies against our plays" |
| [Capability lattice](skills/capability-lattice/) | Deep dive on one company: where AI and ERP/CRM can help, function by function, ranked into scenarios with buyers and dollar impact | "Build a lattice for Acme Health" |
| [Shared plays](skills/shared/) | Not a skill: your sales playbook, which the two research skills score against | *maintained by hand* |

How I use them: territory first, then the heat map across a region, then a lattice on the account that comes out on top. All three feed one dashboard, the Account Board.

### Life

These five make up a weekly and monthly review habit. Each tracks one area, and the monthly review pulls them together and checks them against a written development plan.

| Skill | What it does | Ask it |
|---|---|---|
| [Weekly check-in](skills/weekly-checkin/) | A Friday reflection, run as a conversation and saved as a short written page | "Let's do the Friday check-in" |
| [Month in review](skills/month-in-review/) | A 30-day retrospective against your development plan, with a hard-questions goals audit; rolls up into year and decade reviews | "Run my month in review" |
| [Health tracker](skills/health-tracker/) | Labs, supplements, workouts and wearable data in one place | "Here's my new lab PDF" |
| [Financial tracking](skills/financial-tracking/) | Household balance sheet from your statements, plus a written financial plan on request | "Update my financials" (attach a statement) |
| [Goodreads](skills/goodreads/) | Keeps your reading library in sync, including Audible, and always five books in progress | "What should I read next?" |

How they connect:

```mermaid
flowchart LR
    W[Weekly check-in] --> M[Month in review]
    H[Health tracker] --> M
    F[Financial tracking] --> M
    G[Goodreads] --> M
    M -->|development plan| W
    M -->|reading plan| G
```

Each skill folder has its own README: what it's for, what to say, what you get, and what it needs.

## YouSpot: where the data lives

Everything the skills read and write is in YouSpot, a personal knowledge graph that any agent can reach through its OAuth-secured connector. [`youspot/`](youspot/) keeps everything about it in one place, split by who can use it:

- [`youspot/protocols/`](youspot/protocols/): the rules **any agent** follows to store skill data and publish summary notes.
- [`youspot/agents/`](youspot/agents/): fifteen background agents that **live only in YouSpot** and run on a schedule. They sync the CRM, keep LinkedIn activity and contacts current, watch target accounts and Microsoft's roadmap, and clean up the graph weekly. One page each says what it does, when it runs, what it writes, and which skills depend on it.
- [`youspot/design/`](youspot/design/): background reading on how the setup was audited and tightened.

## The foundation

I also lead a nonprofit that connects college students with professional mentors. None of it lives in this repo. Ask your agent about the foundation (its program, mentoring, volunteering, partnering) with the **Career Compass** connector enabled.

## Use them yourself

Short version: **copy the repo, connect YouSpot, then ask your agent to "set up `<skill>` for me."** It will interview you and save your answers to your own YouSpot.

The full walkthrough, including which connectors each skill needs, is in [docs/getting-started.md](docs/getting-started.md).

## What's in the repo

```
AGENTS.md          for your AI agent: how to answer questions, set up and run skills
skills/<skill>/    one folder per skill, complete and runnable as-is
  README.md          for people: what it does and how to use it
  SKILL.md           for the agent: the instructions
  CONTRACT.md        what it reads, writes and hands to other skills
docs/              getting started, dashboards
youspot/           the data source: protocols (any agent), background agents (YouSpot only), design notes
live/              source for the dashboards
tools/            store.py (save and load skill data), brain.py (note registry checks), ci.py (every check)
build.py           keeps shared files in sync and builds installable packages
```

## Privacy

One rule: **your data is stored in YouSpot and never leaves it for other systems, including this repo.** The repo holds instructions and code only; anything personal a skill needs lives in its `profile` record in your YouSpot, behind your own sign-in. Inside YouSpot, each skill decides what its own notes may contain (the Privacy row in its contract).

The repo side is enforced, not just stated. `python3 tools/ci.py` runs on every pull request and fails on data folders, spreadsheets or exports outside a template folder, stored skill data, YouSpot object IDs, email addresses, phone numbers, long number strings and large dollar amounts.

## License

[Apache 2.0](LICENSE)
