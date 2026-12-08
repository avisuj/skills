# capability-lattice — contract

## Interface

| | |
|---|---|
| Trigger | One named company |
| Inputs | Company name or domain |
| Produces | HTML lattice, HTML scenarios table, a four-tab Excel workbook |
| Live page | [Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream | Microsoft's live roadmap (connector or RSS); the `@microsoft-release-updates` YouSpot agent's daily snapshot as a fallback only (see `youspot/agents/microsoft-release-updates.md` in the repo); `skill-store/shared/quisitive-plays` (overlay view; required); account-play-researcher (`Account Plays` notes) — a 💎 account from a heat map is the usual reason to build a lattice; account-play-researcher (`Account Plays` notes); the YouSpot agents `crm-updates`, `account-nurturing` and `update-linkedin` (target accounts, company context, contacts, briefings: background, never a cited source; see `youspot/agents/` in the repo) |
| Template | `templates/capability-lattice-template.xlsx`: blank five-tab workbook (Lattice, Scenarios, Company Profile, Source Log, Legend) in the ORG.md brand (default: Quisitive 2026). Start a run's Excel from it, or rebuild its layout in code. Never commit a populated copy |
| Downstream | The next lattice for the same company diffs against this one. Sales skills (call-prep, account-plan) can read the note |
| Never | Warm paths or internal-note content in customer-facing deliverables; emails or phone numbers in a note; prices from the plays record in a lattice |

## Storage contract

| Key | Source | Format |
|---|---|---|
| `profile` | `data/profile.md` | text: the loaded-rates reference table (its name, and the rate per role level) and any team-specific rules |
| `shared/quisitive-plays` | maintained by hand (see the repo README) | text: this skill uses the overlay view |

| Operation | Reads | May write |
|---|---|---|
| `run` | profile, shared/quisitive-plays | nothing in the store |

## Brain contract

| | |
|---|---|
| Reads (Step 0) | The newest `Account Plays: <Company>` note; the newest `Capability Lattice: <Company>` note; the company object with its connected notes and contacts |
| Publishes | `Capability Lattice: <Company> YYYY-MM-DD`, connected to the company object (`connection_type="about"`; create the company with `domain` only if missing) |
| Body | 150–250 words: two lines of context; the top 3 company priorities, with sources; the top 5 scenarios as `LABEL — play — $ (Est.) — Roadmap ID`; contacts by name and title only; warm paths found; source count and run date; the delta since the last lattice |
| Privacy | Public research plus contacts by name and title. No emails, phone numbers, playbook prices or internal-note content. This skill sets these limits; `brain.py lint` shows them before every publish |
