# skills
AI Skills that I use

## YouSpot Brain documents

- [YouSpot storage contract](youspot-storage-contract.md): how skills and agents check in, store state, publish and read from the Brain.
- [YouSpot Brain audit, 2026-12-06](youspot-brain-audit-2026-12-06.md): network, retrieval, relevancy and latency findings behind the contract.
- [YouSpot graph: in-system retrieval and maintenance standard](youspot-knowledge-graph-retrieval-standard.md): current-tool routing, safe repair rules, and agent-level evaluation targets; it does not request platform changes.
- [Automation inventory](youspot-automation-inventory.md): scheduled agents and the maintenance queue.

Definitions, contracts and code for Avi's custom Claude skills. A skill can be rebuilt and reinstalled from this repo at any time. Its data never lives here: it lives in his YouSpot brain as store notes, which the skill reads and writes on every run. Because of that, a skill never needs repackaging after a run.

## Layout

```
STORAGE.md        how skills keep data in YouSpot (records, envelopes, the run procedure)
BRAIN.md          how skills read and publish brain notes, the note registry, how the skills feed each other
tools/store.py    the store tool, copied into every package as scripts/store.py
build.py          builds dist/<skill>.skill packages
skills/<skill>/
  SKILL.md          what the skill does (no personal details)
  CONTRACT.md       interface, storage contract, brain contract
  store_layout.json which data file maps to which store record, and what each operation reads and writes
  scripts/, references/, templates/   (templates/ ships inside the .skill package; build.py zips the whole skill folder)
```

## Skills

| Skill | Keeps data in the store | Publishes to the brain |
|---|---|---|
| financial-tracking | yes | `Wealth Ledger Update: YYYY-MM-DD` |
| health-tracker | yes | `Fitness Dashboard YYYY-MM-DD` |
| goodreads | yes | `Book: <Title>` |
| month-in-review | yes | `Month in Review: <Month YYYY>` |
| weekly-checkin | profile only | `Friday Examen YYYY-MM-DD` |
| account-play-researcher | profile only (+ shared plays) | `Account Plays: <Company> YYYY-MM-DD` |
| capability-lattice | profile only (+ shared plays) | `Capability Lattice: <Company> YYYY-MM-DD` |
| account-territory-assignment-skill | profile only | `Territory Assignment YYYY-MM-DD` |

## Live pages

Each skill has a page that reads its data from YouSpot every time it opens, using the viewer's own YouSpot connector. The pages hold no data themselves. Sources live in `live/`: `lib/youspot.js` (the loader, a JavaScript mirror of `store.py assemble`), `pages/` (the new pages), and `build.py`, which also turns the skills' own templates into live pages. `python3 live/build.py` writes `live/dist/`.

| Page | Skill | Reads |
|---|---|---|
| [Wealth Ledger](https://claude.ai/artifact/21rTMCJmC965tNQqhL8hVe) | financial-tracking | store |
| [Fitness Tracker](https://claude.ai/artifact/R1zDGkzvy8iuzcPBiyeqrA) | health-tracker | store (tracker, Oura/Withings) |
| [Labs and Supplements](https://claude.ai/artifact/CSQZwQZQYmompgbKBpxUvT) | health-tracker | store (labs, supplements) |
| [Month in Review](https://claude.ai/artifact/R8qw1jY2D2gNqbqXdLhyrS) | month-in-review | store |
| [Reading Shelf](https://claude.ai/artifact/AqLJ365mRpVj2hFwSkGhva) | goodreads | store |
| [Examen Journal](https://claude.ai/artifact/7LcF4w31JgRYqdnMivPnou) | weekly-checkin | `Friday Examen` brain notes |
| [Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H) | account-play-researcher, capability-lattice, territory-assignment | `Account Plays`, `Capability Lattice`, `Territory Assignment` notes; `shared/quisitive-plays` |

[DASHBOARDS.md](DASHBOARDS.md) lists the required dashboards and gives each one's design, so any of them can be rebuilt.

A skill no longer builds its own artifact after a run: once its store is saved, its page shows the new data the next time it opens. When a template changes, rebuild and republish its page.

## Templates

| Template | Skill | What it is |
|---|---|---|
| `skills/capability-lattice/templates/capability-lattice-template.xlsx` | capability-lattice | Blank, branded workbook with the five tabs the skill produces (Lattice, Scenarios, Company Profile, Source Log, Legend). Structure only; no company data, contacts or pricing. |

Templates are synthetic and blank. Populated workbooks are never committed (see the privacy rule below).

## Rebuild and install

```
python3 build.py                 # every skill
python3 build.py goodreads       # one skill
```

Upload `dist/<skill>.skill` in Claude's skill settings. The skill picks up its data from the store the next time it runs.

## Privacy rule for this repo

The repo is public. Nothing personal goes in it: no names, family, faith, health or financial details, no company pricing or rates, no account numbers. Anything a skill needs that is specific to the user lives in its `profile` store record (`skill-store/<skill>/profile`). Data files under a skill's `data/` folder are never committed (see `.gitignore`).

## Shared store records

| Record | Read by | Maintained by |
|---|---|---|
| `skill-store/shared/quisitive-plays` | account-play-researcher (scoring view), capability-lattice (overlay view) | Ask Claude to update it when the playbook changes; both views change together |

## Rebuilding the store from scratch

Each skill's `store_layout.json` and `tools/store.py split --all` turn a skill's data files into records. Write those records with `create_graph_object`, then confirm them per STORAGE.md.
