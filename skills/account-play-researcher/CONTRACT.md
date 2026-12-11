# account-play-researcher — contract

## Interface

| | |
|---|---|
| Trigger | Two or more companies to research, score, classify or prioritize |
| Inputs | Company names or homepages |
| Produces | Classification summary, Pass 1 and Pass 2 heat maps, Excel |
| Live page | [Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream | `skill-store/shared/quisitive-plays` (required); account-territory-assignment-skill: the company's `Region:` tag, or the `Territory Assignment` note as fallback; capability-lattice (`Capability Lattice` notes); the YouSpot agents `crm-updates`, `account-nurturing` and `update-linkedin` (target accounts, company context, contacts, briefings: background, never a cited source; see `youspot/agents/` in the repo) |
| Downstream | capability-lattice seeds its Pass 1 from `Account Plays` notes. After the heat map, offer a lattice for the strongest 💎 account |
| Never | Internal-note content in a customer-facing file; emails or phone numbers in a note; scoring without the plays record |

## Storage contract

| Key | Source | Format |
|---|---|---|
| `profile` | `data/profile.md` | text: anything specific to the user's territory or team (optional) |
| `shared/quisitive-plays` | maintained by hand (see the repo README) | text: both play views; this skill uses the scoring view, with pricing |

| Operation | Reads | May write |
|---|---|---|
| `run` | profile, shared/quisitive-plays | nothing in the store |

## Brain contract

| | |
|---|---|
| Reads | Per account: company object and its connected notes; the newest `Account Plays`, `Capability Lattice` and matching `Territory Assignment` notes |
| Authorization | Running the skill authorizes these note writes unless the user restricts writes; a read-only request does not |
| Publishes | One `Account Plays: <Company> YYYY-MM-DD` per scored account (Other-vertical accounts skipped), connected to the company object with `connect_graph_objects(from_object_id=<note>, to_object_id=<company>, connection_type="about")`. Find the company first; create it with `domain` only if it's missing |
| Body | 100–200 words: vertical and region; revenue, CRM and ERP; problem statement; every play's score on one line (`Denial 🟩💎 · Care Supply 🟨 · …`); the top play and why; the Pass 1 → Pass 2 delta; source count and run date |
| Privacy | Public research only: no internal-note content, emails or phone numbers. Contacts, if any, by name and title. This skill sets these limits; `brain.py lint` shows them before every publish |
