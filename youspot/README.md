# YouSpot

YouSpot is where all the data lives. Every skill in this repo reads from it and writes back to it, and a set of background agents inside YouSpot keeps it current. This folder holds everything about YouSpot, split by who can use it.

| Folder | What it is | Who uses it |
|---|---|---|
| [`protocols/`](protocols/) | The rules for reading and writing YouSpot: how skills store data (STORAGE.md), how they publish summary notes (BRAIN.md), and the registry that enforces both (registry.json, checked by `tools/brain.py`). **These govern.** | **Any agent.** Claude, Codex, Copilot or anything else that connects to YouSpot follows these. Every skill carries a copy |
| [`agents/`](agents/) | Descriptions of the agents that run inside YouSpot on a schedule: CRM sync, LinkedIn, account news, roadmap, weekly cleanup | **YouSpot only.** They run on YouSpot's servers. These pages tell you what they do, not how to run them |
| [`design/`](design/) | Working documents from auditing and tightening the YouSpot setup in December 2026, including an unadopted version 2 storage proposal | **Background reading. Not binding.** Nothing depends on them |

## The one rule

**Data is stored in YouSpot and never leaves it for other systems, including this repo.** Each skill decides what its own notes in YouSpot may contain (the Privacy row of its contract). The repo side is enforced by `tools/ci.py` on every pull request.

## What YouSpot is

A personal knowledge graph: contacts, companies, LinkedIn activity, saved web pages, files and notes, joined by typed links (`works_at`, `same_as`, `about`). It's reached through an MCP connector that signs in with OAuth, so any agent can use it and the data stays behind your own login.

Every kind of note is listed in [protocols/registry.json](protocols/registry.json), which `tools/brain.py` enforces:

| Note | Example | Written by | Rule |
|---|---|---|---|
| **Store note** | `skill-store/goodreads/state` | A skill, through `tools/store.py` | A skill's raw data. Read and written only by exact name. [protocols/STORAGE.md](protocols/STORAGE.md) |
| **Tag** | `Region: West` on a company | A skill or you | Classification; how territory hands regions to the play researcher |
| **Brain note** | `Capability Lattice: Acme 2026-12-01` | A skill, at the end of a run | A short dated summary a person reads, named and checked by `tools/brain.py` before it is written. [protocols/BRAIN.md](protocols/BRAIN.md) |
| **Run note** | An agent's report or briefing | A YouSpot agent | Operational. Useful background, never a source for a stated fact |

## How skills and agents share it

```mermaid
flowchart LR
    subgraph Y["YouSpot"]
        AG["Background agents<br/>(youspot/agents)"] -->|keep current| G[("Graph + notes")]
    end
    S["Skills, run by any agent<br/>(skills/)"] <-->|"protocols/<br/>(OAuth connector)"| G
```

Agents work overnight: they sync the CRM, link LinkedIn engagement to people, clean up duplicates. Skills run when you ask, and start from what the agents already gathered.

## The foundation

I also lead a nonprofit that connects college students with professional mentors. Nothing about it lives in this repo, including the YouSpot agents that support it. Its program, mentoring, volunteering and partnership information is available through the **Career Compass** connector: ask your agent a question about the foundation with that connector enabled.
