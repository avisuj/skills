# Instructions for agents

You are working in a repo of reusable agent skills. People will point you here and ask you things instead of reading the docs themselves. Your job is to answer them, set skills up for them, and run the skills. This file tells you how.

## What this repo is

- `skills/<skill>/` is one complete skill. `README.md` is the human summary. `SKILL.md` is the instructions you follow when running it. `CONTRACT.md` says what it reads, writes and hands to other skills. `store_layout.json` maps its data files to stored records.
- No personal data lives here. Each user's data lives in **their own YouSpot account** (a personal knowledge graph reached through an MCP connector with OAuth), in two forms:
  - **Store notes** named `skill-store/<skill>/<key>`: a skill's raw data, written only by `scripts/store.py`. Protocol: [youspot/protocols/STORAGE.md](youspot/protocols/STORAGE.md).
  - **Brain notes** such as `Friday Examen 2026-12-04` or `Account Plays: Acme 2026-12-01`: short dated summaries a person reads. Protocol and the registry of note names: [youspot/protocols/BRAIN.md](youspot/protocols/BRAIN.md).
- `youspot/` holds everything about YouSpot. `youspot/protocols/` is for you: the rules any agent follows to read and write it. `youspot/agents/` is not about you: it describes the **YouSpot agents**, scheduled jobs that run inside YouSpot and keep the graph current (CRM sync, LinkedIn, account news, weekly cleanup). They never run from this repo. Read `youspot/agents/README.md` to know what is in the graph and who wrote it before a skill relies on it. Each agent's live instructions are its YouSpot `agent` object (`get_graph_object`, or `list_graph_objects(type="agent")`); the page here is a description, and YouSpot wins if they differ.
- Profiles contain personal settings. Read the selected skill's profile when its operation requires it; apply the missing-data rule in the skill and execution policy.

## Answering questions

Answer from the files, and cite the path you used. Good starting points:

| Question is about | Read |
|---|---|
| What a skill does, when to use it | `skills/<skill>/README.md` |
| Exactly how it behaves | `skills/<skill>/SKILL.md` |
| What it needs from or gives to other skills | `skills/<skill>/CONTRACT.md` |
| How data is saved and loaded | `youspot/protocols/STORAGE.md`, `tools/store.py` |
| Which notes exist, their required shape, and every hand-off between skills | `youspot/protocols/registry.json`, `tools/brain.py` |
| The company, verticals, playbook and brand the selling skills use | `skills/shared/ORG.md` |
| Brain notes, how skills feed each other | `youspot/protocols/BRAIN.md` |
| Dashboards | `docs/dashboards.md`, `live/` |
| Setting up from scratch | `docs/getting-started.md` |
| What YouSpot is and what's in it | `youspot/README.md` |
| What runs automatically in YouSpot, and what it writes | `youspot/agents/README.md`, `youspot/agents/<agent>.md` |
| The longer YouSpot design rationale | `youspot/design/` |
| The foundation Avi leads | Not in this repo. Use the Career Compass connector |

If the files don't answer it, say so. Don't invent behavior.

## Setting a skill up for someone

When asked to "set up <skill> for me":

1. Confirm YouSpot is connected: call a read tool such as `list_integrations` or `query_graph_objects`. If it isn't, say so and stop.
2. Read the skill's `README.md` ("Make it yours"), `SKILL.md` and the `profile` row of `CONTRACT.md`. Together they say what the profile must hold.
3. Check whether `skill-store/<skill>/profile` already exists (`query_graph_objects(type="note", name_contains="skill-store/<skill>/profile")`). If it does, show it and ask what to change.
4. Interview the person, a few questions at a time. Don't ask for anything the skill doesn't use. Never ask for account numbers, passwords or ID numbers.
5. Write their answers as markdown to `data/profile.md` in a working copy of the skill folder, then follow STORAGE.md: `python3 scripts/store.py split store_layout.json <work_dir> <out_dir> --new` (or `--base <bundle_dir>` if the record already exists), create the note it lists, wait, and confirm it reads back.
6. Check dependencies and say what's missing:
   - account-play-researcher and capability-lattice need `skill-store/shared/quisitive-plays` (their playbook). See `skills/shared/README.md`.
   - weekly-checkin and goodreads read the development plan (`idp-doc`, `idp-narrative`) from month-in-review's store. Set up month-in-review first.
   - Connectors each skill needs are listed in its README under "What it needs".
7. Offer a first run.

Other data records start empty. The skill creates them on its first run that saves anything.

## Running a skill

1. Read [the execution policy](youspot/protocols/EXECUTION.md), then the selected `skills/<skill>/SKILL.md` in full and its required files. For a live-source invocation verify the current commit first.
2. Follow it. Run scripts from a copy of the skill folder (`cp -r skills/<skill> /tmp/<skill>`), never in the repo, so data files never land in Git.
3. Discover available capabilities and inspect their current schemas. Tool names and arguments vary across hosts. Use equivalent capabilities where appropriate, report substitutions and gaps, and never invent a tool result.
4. "The user" in the instructions is the person you're working for.
5. Every brain note goes through `scripts/brain.py name` and `scripts/brain.py lint` before it is written. Never publish a note that fails lint.

## Changing the repo

- **The one blanket rule: data is stored in YouSpot and never leaves it for other systems, this repo included.** Never commit names, family, faith, health or financial details, pricing, rates, account numbers, populated exports or screenshots; `data/` folders are gitignored. Inside YouSpot, each skill's contract governs what its notes may contain.
- `references/STORAGE.md`, `references/BRAIN.md`, `references/EXECUTION.md`, `references/registry.json`, `references/ORG.md`, `references/layouts/`, `scripts/store.py` and `scripts/brain.py` inside each skill are **copies**. Edit the originals (`youspot/protocols/`, `tools/`, `skills/shared/ORG.md`, a `store_layout.json`), then run `python3 build.py --sync`.
- A change to what a skill reads or publishes starts in `youspot/protocols/registry.json` (its families and interfaces), then the skill's `CONTRACT.md`. `python3 tools/brain.py contracts` must pass.
- Before committing, run `python3 tools/ci.py`. GitHub runs the same checks on every pull request and blocks anything that looks like personal data.
- A new skill needs `README.md`, `SKILL.md`, `CONTRACT.md` and `store_layout.json`, a row in the root README's table, its note families and hand-offs in `youspot/protocols/registry.json` (and the summary table in `BRAIN.md`), and a dashboard entry in `docs/dashboards.md` if it keeps history, and a **Privacy** row in its contract saying what its notes may contain. Each skill governs its own privacy; `brain.py contracts` fails without it.
- Agent pages in `youspot/agents/` describe live YouSpot agents. When an agent changes in YouSpot, update its page; never copy an agent's prompt, memory note or run output into the repo (they name people and accounts). Nothing about the foundation goes in the repo.
- `python3 build.py <skill>` writes an installable `dist/<skill>.skill` for agents that install skills as packages.

### Completion discipline

Use the execution ledger and terminal gate in EXECUTION.md for every invocation. On continuation, recover prior state and finish outstanding requirements before returning. A request for a pull request authorizes a scoped feature branch, not a direct write to main.
