# Dashboards

Each skill shows its results on a dashboard built from source in this repo. YouSpot is the authoritative data source. Public Claude artifacts read the viewer's authorized YouSpot store on open; private ChatGPT Pages may present authorized YouSpot snapshots refreshed on a schedule. The repository holds no private dashboard data.

This file has three parts: the dashboards that are required, how each one is designed, and how to rebuild and republish them.

## Required dashboards

Seven dashboards cover all eight skills. A skill counts as covered when its results appear on a dashboard. A new skill that keeps history in YouSpot needs a row here, and either its own page or a section on an existing page.

| # | Dashboard | Link | Skills | Reads from YouSpot | Source | Status |
|---|---|---|---|---|---|---|
| 1 | Wealth Ledger | [open](https://claude.ai/artifact/21rTMCJmC965tNQqhL8hVe) | financial-tracking | `skill-store/financial-tracking/*`, all records except `plan-script` | `skills/financial-tracking/dashboard_template.html` (template page) | Live |
| 2 | Fitness Tracker | [open](https://claude.ai/artifact/R1zDGkzvy8iuzcPBiyeqrA) | health-tracker | `tracker-meta`, `tracker-weeks`, `living-plan`, `oura-summary`, `ow-*` | `skills/health-tracker/fitness_tracker.template.jsx` + `live/tracker/` (bundled React) | Live |
| 3 | Labs and Supplements | [open](https://claude.ai/artifact/CSQZwQZQYmompgbKBpxUvT) | health-tracker | `labs`, `supplements` (never `genetics`) | `live/pages/labs-supplements.html` | Live |
| 4 | Month in Review | [open](https://claude.ai/artifact/R8qw1jY2D2gNqbqXdLhyrS) | month-in-review | `skill-store/month-in-review/*`, all records except `profile` | `skills/month-in-review/month_in_review_template.html` (template page) | Live |
| 5 | Reading Shelf | [open](https://claude.ai/artifact/AqLJ365mRpVj2hFwSkGhva) | goodreads | `library/*`, `state` | `live/pages/reading.html` | Live |
| 6 | Examen Journal | [open](https://claude.ai/artifact/7LcF4w31JgRYqdnMivPnou) | weekly-checkin | `Friday Examen YYYY-MM-DD` brain notes | `live/pages/examen-journal.html` | Live |
| 7 | Account Board | [open](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H) | account-play-researcher, capability-lattice, account-territory-assignment-skill | `Account Plays:`, `Capability Lattice:`, `Territory Assignment` brain notes; `skill-store/shared/quisitive-plays` | `live/pages/accounts.html` | Live |

**Coverage by skill**

| Skill | Dashboard |
|---|---|
| financial-tracking | Wealth Ledger |
| health-tracker | Fitness Tracker; Labs and Supplements |
| month-in-review | Month in Review |
| goodreads | Reading Shelf |
| weekly-checkin | Examen Journal |
| account-play-researcher | Account Board |
| capability-lattice | Account Board |
| account-territory-assignment-skill | Account Board |

**Sharing.** All seven Claude artifacts are set to public; their ChatGPT Page counterparts must remain private. That's safe because a page carries no data: each viewer sees only what their own YouSpot connector returns. Someone without access to this YouSpot account sees the page with an empty board or a connection message.

## Shared design

Every dashboard follows these rules. Keep them when rebuilding or adding a page.

**Data path.** The page declares the YouSpot connector with two tools, `query_graph_objects` and `get_graph_object`. `live/lib/youspot.js` (the `YS` object) does the rest:

- `YS.store(skill, {want, onState, onData})` lists `skill-store/<skill>/` with `watchTool` (60-second freshness) and keeps only the keys `want` accepts. It re-fetches any note whose description YouSpot cut short, using `get_graph_object` with a 7-day cache that is checked against the record's `rev`. Then it rebuilds multi-part records the way `tools/store.py assemble` does.
- `YS.notes(prefix, …)` does the same for brain notes such as `Friday Examen`.
- `YS.assemble(layout, recs)` turns records back into the skill's data files, using the skill's `store_layout.json`. Template pages see exactly the files the skill works with.
- Python's `NaN` and `Infinity` are read as `null`.

**Status pill.** A small pill in the bottom-right corner reports the page's state: "Loading N records from YouSpot…", "Live from YouSpot · <time>" with a Refresh button, "Newer data in YouSpot." with a Reload button, or an error with Try again. When the connector needs permission, it shows an Allow button.

| Code | Message the viewer sees |
|---|---|
| `no_mcp` | Open this page in Claude to load your data from YouSpot. |
| `not_connected` | Add YouSpot in claude.ai Settings → Connectors, then reload. |
| `auth` | Reconnect YouSpot in claude.ai Settings → Connectors, then reload. |
| `incomplete` | Part of a stored record is missing. Ask Claude to check the store. |
| `bad_data` | A stored record couldn't be read. |

Once the page has drawn, later updates in the same visit only switch the pill to "Newer data in YouSpot." The page doesn't re-render while someone is reading it.

**Two kinds of page.**

- *Template pages* (Wealth Ledger, Month in Review) reuse the skill's own HTML template. `live/build.py` strips the template's data constants, moves its app code into a `text/plain` script, and runs that code with `YS.boot()` once the data has loaded. When a skill's template changes, its live page has to be rebuilt.
- *Native pages* (Labs and Supplements, Reading Shelf, Examen Journal, Account Board) are written for live loading. Each one inserts the library where it writes `/*__YS_LIB__*/`.
- The Fitness Tracker is a bundled React and Recharts app. `live/tracker/make_app.py` turns the skill's JSX template into `app.jsx`, and esbuild bundles it into the page.

**Layout and accessibility.**

- Every page has to fit a 390px-wide phone with no sideways scroll. Wide tables turn into labelled stacks below 600px.
- Light and dark modes both work.
- Motion stops when the viewer asks for reduced motion.
- Focus rings are visible.

**Privacy and data ownership.** YouSpot is the authoritative data source and contains private information that the dashboards are intended to present to authorized viewers. Git contains only dashboard source, templates, schemas, build instructions and synthetic examples. Never commit real personal, financial, health, contact, account or other private data, credentials, populated exports or rendered snapshots to Git. Public Claude artifacts must remain data-free at publication and retrieve the authorized viewer's data on open. Private ChatGPT Pages may embed authorized YouSpot data in their rendered dashboard snapshots; they must remain private and must never publish those snapshots to Git or public artifacts. A page that needs a name reads it from the relevant YouSpot record, not from hardcoded source.

**Private ChatGPT deployment.** Maintain exactly the seven dashboards in the inventory above, with a shared Command Center and navigation links. Reuse the original source and preserve the documented design, tabs, filters and behavior. Adapt only the connector integration: retrieve authorized data from YouSpot, assemble records according to the store layouts, and inject the resulting snapshot into the private Page visualization. Refresh weekly on Saturday at 7 p.m. America/Chicago, or on demand. Show the snapshot's actual as-of time; do not label a snapshot live. On retrieval or validation failure preserve the last successful snapshot and mark it stale. Refresh is read-only and must not run the underlying skills, write to YouSpot, or commit private data to Git. Validate rendering and functionality before replacing a working visualization. Do not create additional dashboards unless the inventory is explicitly updated.

## Dashboard designs

Each entry gives what a rebuild has to reproduce: the purpose, the data, the structure and the look.

### 1. Wealth Ledger

- **Purpose:** the household balance sheet and the progress toward financial goals.
- **Data:** the assembled `data/financial_data.json`. The household name comes from `data/profile.md`. The note about the deliberate allocation deviation comes from `rollover.standing_note`, never from text in the template.
- **Structure:** four tabs.
  - *Overview:* stat cards, net worth over time, asset mix, composition over time, year-over-year growth, and a time-horizon filter.
  - *Allocation:* the allocation chart and the rebalancing table.
  - *Budget:* recurring monthly obligations, the semi-monthly paycheck split, year-to-date spend by category, monthly spend total, the top-5 category trend, and the largest transactions.
  - *Goals:* goal cards.
- **Look:** a ledger on paper.
  - Paper `#f6f3ea` with cards `#fffdf7`.
  - Navy ink `#12213a` and brass `#a9762f`. Green `#2f5d4f` for gains and red `#8c3a2b` for losses.
  - Iowan Old Style or Georgia for headings, with Courier New for figures.
  - Charts use Chart.js.

### 2. Fitness Tracker

- **Purpose:** the five fitness goals, the training routine, and the recovery and body data from Oura and Withings.
- **Data:**
  - From `tracker-meta`: `GOALS`, `ROUTINE`, `MONTHLY`, `OURA_MONTHLY` and the version.
  - From `tracker-weeks`: `WEEKS`.
  - From the `ow-*` records: the connector data.
  - The plan text comes from `living-plan`.
  - Before every save the skill runs `scripts/check_tracker.py`, so these records agree with `fitness`.
- **Structure:** eight tabs. Dashboard (goal cards against their targets), A/B Routine, Monthly Trend, Weekly Log, Recovery, Activity, Body & Vitals and Narrative.
- **Look:** a dark instrument panel.
  - Background `#09090b`, cards `#18181b`, borders `#27272a`.
  - Signal colours: green `#22c55e`, amber `#f59e0b`, red `#ef4444`, blue `#60a5fa`, violet `#a78bfa` and teal `#2dd4bf`.
  - Georgia for big numbers, system UI for labels, monospace for data.
  - Charts use Recharts.

### 3. Labs and Supplements

- **Purpose:** blood work you can actually read, plus the morning and evening supplement stacks.
- **Data:** `labs` (the draws and their values) and `supplements` (the stack in markdown). It never reads `genetics`.
- **Structure:**
  1. *On the watchlist:* markers outside their range, each drawn as a trend line across draws.
  2. *Every panel, every draw:* the full results grid.
  3. The supplement stack, with the items for the doctor's agenda marked.
- **Look:** a clinical report printout.
  - White page, ink text and report blue. Red for high values and amber for low ones.
  - IBM Plex Sans throughout.

### 4. Month in Review

- **Purpose:** the monthly retrospective archive, set against the development plan, with year and decade roll-ups.
- **Data:** every month-in-review record except `profile`. That covers the reviews, the plan, the goals audit, the obituary and the threads.
- **Structure:** a tab bar. Timeline, Month (an archived review), Goals (status over time and the Goals Audit questions), Plan, Obituary, Threads, Year and Decade. The Year view has a "Copy year digest" button.
- **Look:** a dark journal.
  - Background `#09090b` with cards `#18181b`.
  - Status colours: green, amber, red and blue, with yellow for flags.
  - Georgia for reflective text, system UI for the interface, monospace for figures.

### 5. Reading Shelf

- **Purpose:** the five Currently Reading slots, the pace of finishing, ratings and the to-read pile.
- **Data:** the `library/*` CSV records (the full library) and `state` (the slots and the last refresh).
- **Structure:**
  1. *Five books, five slots:* five spines on a shelf board, each spine's height set by its page count.
  2. *Finished, by month:* counts over time.
  3. *How you rated the Read shelf:* the spread of ratings.
  4. *The to-read pile.*
- **Look:** a reader's own shelf.
  - White page and ink text, with five binding colours, one per slot.
  - Literata for titles and Inter for everything else.

### 6. Examen Journal

- **Purpose:** the weekly Friday Examen as a bound journal.
- **Data:** the `Friday Examen YYYY-MM-DD` brain notes, newest first.
- **Structure:** the latest Examen set as a page on the left, with the carried questions on the right. Below them comes *Readings and the word that stayed*, then a "Week of …" entry for each Examen.
- **Look:** a prayer journal, tender and plain.
  - White page and ink text, with one liturgical violet accent.
  - Newsreader for the page and Inter for the side column.

### 7. Account Board

- **Purpose:** the account wall, one row per company across territory, plays and lattice, with the FY27 playbook underneath.
- **Data:** the latest `Account Plays: <Company>` and `Capability Lattice: <Company>` note for each company, the latest `Territory Assignment` note, and `skill-store/shared/quisitive-plays`.
- **Structure:**
  1. A hero band with counts.
  2. *Every account the skills have touched:* one row per company, with its latest note from each skill.
  3. *Latest territory split:* a summary tile for each part of the split.
  4. *FY27 playbook:* a collapsible section rendered from the shared plays record.
- **Look:** a deal desk's board, direct.
  - White page with a signal-green `#00a862` hero band, ink `#0b0b10` and mist `#eafaf2`. Night mode uses `#07130d`.
  - Space Grotesk for headings and Inter for body text.

## Rebuild and republish

1. `python3 live/build.py` writes `live/dist/<page>.html` for all seven pages. The Fitness Tracker step needs Node: run `npm install` in `live/tracker/` once first.
2. Republish each changed page to its existing artifact, not as a new one, so the links above keep working. Publish with the YouSpot connector declared and the tools `query_graph_objects` and `get_graph_object` allowed. The artifacts are public, so a republish has to keep that setting.
3. Open the page in Claude. Check that the pill shows "Live from YouSpot" and that the page fits a 390px-wide screen.
4. A new dashboard gets a row in the inventory above, a design entry, a "Live page" row in its skill's `CONTRACT.md`, and a row in `BRAIN.md`'s live-page table. The skill should hand out the link when asked.
