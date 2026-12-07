# skills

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
  scripts/, references/, templates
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
