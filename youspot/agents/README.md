# YouSpot agents

**These agents live only in YouSpot.** Nothing in this folder runs. Each page describes an agent that runs on YouSpot's servers on a schedule, so you (and your agent) know what is already happening to the data every skill reads.

Their instructions, memory and run history are in YouSpot, behind your sign-in. To read or change one, open it in YouSpot, or ask your agent to read it with `get_graph_object` (each page gives the agent's `@handle`).

---

## Skills and agents: the difference

| | Skills (`skills/`) | Agents (this folder) |
|---|---|---|
| Where it lives | This repo | YouSpot only |
| Who runs it | Your agent, when you ask | YouSpot, on a schedule or a trigger |
| Is anyone there | Yes, you're in the conversation | No, it runs unattended |
| Output | A deliverable plus a dated brain note | A report (email or run page) and updates to the graph |
| Changed by | Editing the repo | Editing the agent in YouSpot |

Skills and agents share one data source. Agents keep it current overnight, and skills read it when you ask for something.

## What's in YouSpot

YouSpot is a personal knowledge graph: objects joined by typed links (`works_at`, `same_as`, `about`, `mentions` and others).

| Kind of object | What it holds | Mostly written by |
|---|---|---|
| Contacts and companies | The people and organizations you deal with | You, [Update Linkedin](update-linkedin.md), [CRM updates](crm-updates.md), [Account nurturing](account-nurturing.md) |
| LinkedIn connections, posts, reactions | Your network and engagement, from LinkedIn sync, exports and browser captures | YouSpot's integrations, [Update Linkedin](update-linkedin.md) |
| Web links | Pages saved by the browser extension, including sign-in-only pages such as CRM views | You (extension), [blog watcher](new-blog-posts.md) |
| Groups and tags | Lists that define scope, such as a target account list | You, [CRM updates](crm-updates.md) |
| Notes | Three kinds: **brain notes** that skills publish, **store notes** (`skill-store/…`) that hold skill data, and **run notes and briefings** that agents write | Skills and agents |
| Files | Saved documents, such as a copy of the Microsoft roadmap feed | [Microsoft release updates](microsoft-release-updates.md) |
| Agents and agent traces | The agents themselves, and a trace of every run | YouSpot |

Two rules keep this usable:

- **Store notes are data, not knowledge.** Agents are told to exclude `skill-store/` notes, traces and caches from anything they treat as evidence. Skills read store notes only by exact name ([protocols/STORAGE.md](../protocols/STORAGE.md)).
- **Agent run notes and traces are operational.** A skill can use them as background, but never as a source for a fact it states.

## The agents

Fifteen agents are documented here. The foundation I lead also has agents in YouSpot; they're out of scope for this repo (see [Foundation](../README.md#the-foundation)).

| Agent | When | What it does | Feeds |
|---|---|---|---|
| **Selling** | | | |
| [CRM updates](crm-updates.md) | Mon 9 AM | Reconciles target accounts, opportunities and leads against saved CRM views | Every selling skill |
| [Account nurturing](account-nurturing.md) | Daily 7 AM | Searches recent target-account evidence and briefs up to three verified priorities | Lattice, play researcher |
| [Network updates](network-updates.md) | Tue 7 AM | Reports verified job moves at target accounts | |
| [Weekly warm list](weekly-warm-list.md) | Mon 7 AM | Up to three quiet contacts with a real reason to reconnect, with draft DMs | |
| [Microsoft release updates](microsoft-release-updates.md) | Daily 9 AM | Keeps one copy of Microsoft's roadmap feed and reports Dynamics changes | Lattice (fallback) |
| [LinkedIn topic watch](linkedin-topic-watch.md) | Daily 8 AM | New posts on your selling topics, with suggested comments | |
| [HR partner post alerts](hr-partner-post-alerts.md) | Fri 7 AM | First-party HR-vendor posts that matter to healthcare workforce leaders | |
| **LinkedIn presence** | | | |
| [Update Linkedin](update-linkedin.md) | Daily 7 AM | Keeps your LinkedIn activity in the graph and briefs new people worth knowing | Lattice, play researcher |
| [LinkedIn manager](linkedin-manager.md) | YouSpot built-in | Drafts your planned posts and reports who engaged | |
| **Life** | | | |
| [New blog posts](new-blog-posts.md) | When the blog changes | Saves each new post to the graph with full text | Month in review |
| [Your day](your-day.md) | YouSpot built-in, weekdays | The people who need you today and a note ready to send | |
| **Brain maintenance** (a four-step weekly cycle) | | | |
| [Planner](brain-maintenance-planner.md) | Mon 10 AM | Queues a small, sourced batch of cleanup work | Every skill |
| [Batch enrichment](brain-batch-enrichment.md) | Tue 10 AM | Fills missing fields on up to 20 queued records | Every skill |
| [Connections](brain-connections.md) | Wed 10 AM | Adds missing, evidenced links, including `same_as` for duplicates | Every skill |
| [Review](brain-maintenance-review.md) | Fri 10 AM | Verifies the week's work and sends the one weekly report | |

Times are US Central and come from the December 2026 schedule review ([design/automation-inventory.md](../design/automation-inventory.md)). Schedule types and active status were read from YouSpot on 2026-12-07.

## How the agents feed the skills

```mermaid
flowchart LR
    CRM[CRM updates] --> G[("Graph: accounts,<br/>contacts, briefings")]
    UL[Update Linkedin] --> G
    AN[Account nurturing] --> G
    BM[Brain maintenance] -->|cleaner records| G
    MS[Microsoft release updates] --> F[("Roadmap feed file")]
    BP[New blog posts] --> W[("Blog posts")]
    G --> PR[Play researcher]
    G --> CL[Capability lattice]
    G --> TA[Territory assignment]
    F -.->|fallback| CL
    W --> MR[Month in review]
```

## How they behave

Most of the custom agents follow the same patterns, learned over a few months of runs:

- **Quiet is a valid answer.** When nothing qualifies, the agent sends nothing and records what it checked on the run page.
- **One owner per job.** Each kind of finding (account news, job moves, warm reconnects, LinkedIn capture) belongs to exactly one agent, and the others treat it as background.
- **Memory between runs.** Each agent keeps a memory note of what it already reported, so it doesn't repeat itself. Agents that must never repeat keep a separate ledger note, because memory notes are trimmed.
- **Verify before writing.** Find the existing person or company by exact ID or profile before creating anything. Link duplicates with `same_as`; never merge or delete unattended.
- **Delivery is deliberate.** Some agents email; some write only to their run page, by choice. Each page says which.
- **Bounded cost.** The maintenance agents have hard caps on tool calls and records per run.

## Recovering an interrupted run

Weekly warm list, CRM updates, and Brain maintenance planner [resume eligible unfinished work inside YouSpot](run-recovery.md) on daily schedules. Regular work stays on Mondays; on other days, they only check for unfinished work. No external scheduler is involved.

## Building your own

These agents depend on your data sources (your CRM views, your target list), so they don't copy over the way skills do. Use each page as a spec: ask YouSpot's own chat to "set up an agent that…" with the page's purpose, schedule and rules, then point it at your own lists. The maintenance cycle is the most portable piece and the one to start with.
