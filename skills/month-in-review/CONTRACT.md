# month-in-review — contract

## Interface

| | |
|---|---|
| Trigger | Month, year or decade review; a Project Summary Card inside a Project |
| Inputs | The store, pasted Project Summary Cards, chats, blog, YouSpot integrations |
| Produces | The review, the archived record, `month_in_review.html` |
| Live page | [Month in Review](https://claude.ai/artifact/R8qw1jY2D2gNqbqXdLhyrS): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream (read-only) | weekly-checkin (`Friday Examen` notes); health-tracker (`Fitness Dashboard` notes, store `fitness`); financial-tracking (`Wealth Ledger Update` notes, store `goals`); goodreads (store `library/`, `Book:` notes); the YouSpot agent `new-blog-posts` (blog posts saved with full text, as an enrichment source) |
| Downstream | weekly-checkin and goodreads read `idp-doc` and `idp-narrative`. Those two keys are a public interface: never rename them |
| Never | Change Goodreads or Audible; write a brain key or store record it doesn't own; copy Examen or IDP text into a record or note |

## Storage contract

Layout: `store_layout.json`. Records live at `skill-store/month-in-review/<key>`.

| Key | Source | Format | Size |
|---|---|---|---|
| `profile` | `data/profile.md` | text | 3 KB |
| `archive` | `reviews.json` minus the keys below | json | 6 KB |
| `month/YYYY-MM` | `reviews.json` → `months[]`, one record per month (list order kept in `i`) | json | 1–15 KB; big months take 2 parts |
| `goals/<id>` | `reviews.json` → `goals[]`, one record per goal | json | 1–3 KB each |
| `idp-narrative` | `reviews.json` → `idp` | json | 10 KB |
| `metric-defs` | `reviews.json` → `metric_defs` | json | 6 KB |
| `year-reviews` | `reviews.json` → `year_reviews` | json | 3 KB |
| `idp-doc` | `data/idp.md` | text | 27 KB, 3 parts |
| `obituary-doc` | `data/obituary.md` | text | 1 KB |

| Operation | Reads | May write |
|---|---|---|
| `review` (Mode B) | profile, archive, metric-defs, goals/, idp-narrative, idp-doc, the three latest month/ | archive, month/<this month>, goals/, idp-narrative |
| `year` (Mode C/D) | profile, archive, metric-defs, goals/, idp-narrative, year-reviews, month/<YYYY> | year-reviews, archive |
| `amend-idp` | idp-narrative, idp-doc | idp-narrative, idp-doc |
| `obituary` | archive, obituary-doc | archive, obituary-doc |
| `artifact` | everything | nothing |

Not stored: the built artifact; blog clones; the reading digest (recomputed from the goodreads store).

Invariants: never replace a `full` month with a thinner one; one method per metric; the IDP and obituary change only on their yes; a dropped goal becomes a tombstone, never a silent gap.

## Brain contract

| | |
|---|---|
| Reads (E0) | `Friday Examen`, `Fitness Dashboard`, `Wealth Ledger Update` notes in the window; `Book:` notes created in the window; the prior `Month in Review` note |
| Publishes | `Month in Review: <Month YYYY>` when a Mode B review is final (B4). `Year in Review: YYYY` only when the user asks |
| Body | 150–250 words; see B4. Never the answers to the hard questions, IDP text, or family specifics |
| Privacy | The summary only. Never the answers to the hard questions, IDP text, Examen text or family specifics. This skill sets these limits; `brain.py lint` shows them before every publish |
