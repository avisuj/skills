# goodreads — contract

## Interface

| | |
|---|---|
| Trigger | Goodreads, Audible, books, reading slots, what to read next, "have I read X" |
| Inputs | Goodreads profile and shelves (browser), Audible library (browser) |
| Produces | Cache updates, confirmed shelf changes, slot recommendations, reading snapshots |
| Live page | [Reading Shelf](https://claude.ai/artifact/AqLJ365mRpVj2hFwSkGhva): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream | month-in-review store (`idp-doc`, `idp-narrative`, read-only) for the reading plan |
| Downstream | month-in-review assembles this skill's `library/` records (with `references/layouts/goodreads.json`) and runs its own digest. The CSV columns and the `library.py` commands are a public interface: never rename or drop them |
| Never | Add DNF or Want to Read books as new brain notes; delete a note; write anything to Audible |

## Storage contract

Layout: `store_layout.json`. Records live at `skill-store/goodreads/<key>`.

| Key | Source | Format | Notes |
|---|---|---|---|
| `profile` | `data/profile.md` | text | Profile URL, user id, slots, reading plan, held categories, style guide |
| `library/<shelf>/<NN>` | `data/library.csv`, grouped by `shelf`, cut into ~9 KB row chunks | csv | Every chunk carries the header. A move touches only the shelves involved |
| `audible/<status>/<NN>` | `data/audible.csv`, grouped by `status` | csv | |
| `state` | `data/library_state.json` | json | Refresh dates, counts, slots, rules |
| `audible-overrides` | `data/audible_overrides.json` | json | Manual ASIN → book_id matches |

| Operation | Reads | May write |
|---|---|---|
| `question` | profile, state, library/ | nothing |
| `refresh` | profile, state, library/ | state, library/ |
| `audible` | profile, state, library/, audible/, audible-overrides | all of those except profile |
| `slots` | profile, state, library/currently-reading, library/to-read, library/read | nothing (shelf moves go through a confirmed write) |

Not stored: `data/audible_batch.json` (staged each run); shelf pages and Audible pages (re-read in the browser).

Invariants: the cache, not the brain, decides what the user has read; shelf changes happen only after the user confirms the exact batch; `brain_synced` is stamped only after a note is confirmed present.

## Brain contract

| | |
|---|---|
| Reads | `Book:` notes, only to avoid duplicates and to find a note to update |
| Publishes | `Book: <Title>` (or `Book: <Title> (<Author>)` on a name clash) for Read and Currently Reading books; shelf updates on existing notes |
| Privacy | Book facts and shelf status only. This skill sets these limits; `brain.py lint` shows them before every publish |
| Report | Its own line ("Added to your brain: …") in place of the protocol's one-liner |
