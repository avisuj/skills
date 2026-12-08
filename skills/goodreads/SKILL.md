---
name: "goodreads"
description: Manage the user's Goodreads library from a copy kept in their YouSpot store — incremental refreshes, Audible-to-Goodreads sync, Want to Read additions, keeping exactly five books in Currently Reading, and syncing Read/Currently Reading books into their YouSpot brain as book notes. The stored Read shelf is also the source for "books the user has read" in any conversation. Use whenever the user mentions Goodreads, Audible, their books, reading list, to-read pile, what the user is reading or last read, how many books the user has finished, adding a book, what to read next, or their five currently-reading slots, or asks to see their Reading Shelf page. Shelf changes happen only after the user confirms the exact batch.
---

# Goodreads

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

Read `CONTRACT.md`, `references/STORAGE.md` and `references/BRAIN.md` before the first step. The skill package never changes after a run: the library cache lives in the user's YouSpot store, and every run reads it, works on it, and writes back only what changed.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner goodreads` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

The `profile` record holds their Goodreads profile URL and user id, the slot definitions, the reading plan and the writing-style reference. Read it on every run.

Goodreads has no API and blocks automated tools from shelf pages, so there are two routes:
- **Profile (read-only):** `web_fetch` of the profile URL, the only page tools may read. It gives shelf counts, the current book and the ratings average; no dates.
- **Browser:** their signed-in Chrome through the connected Chrome tools, for shelf contents with dates and for confirmed writes. The mechanics are in `references/browser-procedures.md` (put the profile's user id where it says `<user_id>`); read it before any browser step.

`bash` cannot reach goodreads.com. Don't try the RSS feed, Year in Books, or any way around the robots block. If a page shows a sign-in screen, stop and ask them to sign in; never type credentials, use social sign-in buttons, or solve a CAPTCHA.

## Live page

| Page | Shows |
|---|---|
| [Reading Shelf](https://claude.ai/artifact/AqLJ365mRpVj2hFwSkGhva) | The five slots as spines, shelf counts, finishes by month, ratings, searchable to-read pile |

When the user asks to see, open, pull up or share the reading shelf, library or slots, or asks where it is, give the link and one line on what it shows; don't rebuild it. The page reads the store and brain notes live, so once a run's writes are confirmed it already shows them. Build a file version only when the user asks for a file, an offline copy or something to attach.

## Every run

1. `store.py plan store_layout.json <question|refresh|audible|slots>` and read those records (STORAGE.md). Always read `profile` and `state`.
2. A question that needs only a few rows can be answered from the `library/` records you read. Anything that runs `library.py` or `audible_sync.py`: `cp -r` this skill to `/tmp/goodreads`, `store.py assemble` into it, and run the scripts there.
3. Changes end with `store.py split --base`, the writes, and the confirm step. The Reading Shelf page shows them on its next open.

## The cache

After `store.py assemble`, `/tmp/goodreads/data/library.csv` holds one row per book (columns include book_id, title, author, shelf, rating, dates, slot, Audible fields, `brain_synced`, `brain_shelf`). Shelf is read, to-read, currently-reading, did-not-finish, `check` (needs confirming), or `pending-add` (an Audible title not yet on Goodreads, placeholder id `a:<ASIN>`). Never edit the CSV by hand; use `python3 scripts/library.py` in `/tmp/goodreads` (`status`, `compare`, `upsert`, `set-shelf`, `rekey`, `currently`, `last-read`, `finished`, `find`, `mark-refresh`, `brain-pending`, `brain-stale`, `brain-mark`; see `--help`).

The other files: `data/library_state.json` (refresh dates, last profile counts, `needs_full_refresh`, slot definitions, rules), `data/audible.csv`, `data/audible_overrides.json`. `data/audible_batch.json` is staged per run and never stored.

Only about 45 of the read books have a date read, so "last book read" is reliable, but per-month and per-year counts cover dated books only. Say so whenever you give them, and note that unlogged Kindle, audio or library reading won't appear.

**Every run that changes the cache** ends with `store.py split --base`, writing the changed records and confirming them (STORAGE.md). Library records are grouped by shelf, so a move touches only the shelves involved. Skip all of this when nothing changed.

## Refresh (incremental only)

Never do a full refresh unless the user asks for one in so many words. If the counts can't be reconciled, report the drift and offer one.

1. `library.py status`. If `needs_full_refresh` is true, ask; don't start one.
2. Fetch the profile; run `library.py compare --read N --to-read N --currently-reading N --dnf N --total N`.
3. **In sync:** `mark-refresh --incremental` with the counts, run Brain sync only if `brain_pending` or `brain_stale` is above 0, save the store, and say "no changes since [date]".
4. **Drift:** read only the drifted shelves in the browser.
   - currently-reading: the whole shelf, `sort=date_added`, upsert with `--complete currently-reading`.
   - read: `sort=date_read`, newest first; read the next page only if every row on the current one was new or changed.
   - to-read, did-not-finish: `sort=date_added`, same stop rule. If a count went down, read the whole shelf with `--complete <shelf>`; missing books become `check`.
5. `compare` again. If it still drifts, say which shelf and by how much, offer a full refresh, and stop.
6. `mark-refresh --incremental` with the matched counts, run Brain sync, then save the store.

**Full refresh** (only on request): all four shelves, `per_page=100`, `sort=date_added`, every page, each upserted with `--complete`, then `mark-refresh --full`, then save the store.

## Audible sync (part of every "refresh the library")

Audible is read-only: never rate, mark finished, or change anything there.

1. **Read incrementally:** page 1 of their Audible library, then `python3 scripts/audible_sync.py compare lines.txt`. Continue to the next page only while `read_next_page` is true. Read all pages only on request. Rating changes on older titles show up only when the user asks to recheck Audible.
2. **Ingest:** `audible_sync.py ingest lines.txt --partial` (without `--partial` it replaces the list; that's for a full read). It matches titles to Goodreads rows, records the ASIN, status and their own rating, and adds unmatched titles as `pending-add`.
3. **Stage:** `audible_sync.py diff` writes `data/audible_batch.json`:
   - **add:** Finished → read; Unfinished (including part-listened) → to-read; no read date.
   - **rate:** their own Audible stars map 1–5 to Goodreads stars (Audible wins where they differ; shown `from -> to`). Never use Audible's average or invent a rating.
   - **held:** titles in the held categories listed in `profile`, and children's titles. Their profile is public, so list these separately and add them only if the user says so.
   - **conflicts** (for example, finished on Audible but DNF on Goodreads): ask, never decide. **info** (unfinished on Audible, read on Goodreads): leave alone.
4. **Confirm once per refresh**, in chat, for the exact batch: the counts plus the full lists of adds, rating changes, held titles and conflicts. A standing instruction to sync does not replace this. Work in chunks the user can follow.
5. **Write** in the browser per the procedures file, then `library.py rekey --old a:<ASIN> --new <id> --shelf <shelf>` and `set-shelf --id <id> --shelf <shelf> --rating N`. If a click doesn't take, say so; don't loop.
6. `mark-refresh --incremental`, Brain sync, save the store.

A title part-listened on Audible is a candidate for a reading slot.

## Brain sync (YouSpot)

Every book newly on **Read** or **Currently Reading** gets one note in their YouSpot brain, and an existing note whose shelf moved among Currently Reading, Read and Did Not Finish is updated. The brain is private, so no per-batch confirmation: do it, then report. **Never add a book the brain already has.** If YouSpot is unreachable, leave the rows unstamped for the next run and say so in one line.

**Adds.**
1. `library.py brain-pending` lists unstamped read and currently-reading rows with ready-made `name`, `description` and `url`. Placeholder `a:` rows wait for a real id. If the count is 0, say nothing; if it is above 25, show the count and a few titles and ask first.
2. For each, `query_graph_objects(type="note", name_contains=<first 2–3 title words, no punctuation>, limit=50)`. Match on the url `/book/show/<book_id>`, not the title. The same title and author ("Book by <author>." in the description) under another id is a second listing the user already has: treat it as present and mention it. The same title by a different author is a different book.
3. Create new ones with `create_graph_object(type="note", name, description, url)` exactly as printed. `create_graph_object` returns an existing object when the name matches, so if another author's note has the same name, use `Book: <Title> (<Author>)`, and confirm each result is new.
4. `library.py brain-mark --ids ...` for every book confirmed present (created or already there). Leave failures unstamped and name them; don't loop.

**Shelf updates.** `library.py brain-stale` lists moved books with `from_shelf`, `to_shelf` and `new_description`. Find each note by url, then `set_graph_object_fields(object_id, fields={"description": new_description + the old description from "Concept clusters:" onward, if present})`. Change nothing else. If no matching note exists, it was never added: treat it as pending. Then `brain-mark`. DNF books are never added new, only flagged if already present; books going back to Want to Read keep their note as is. Never delete a note or invent concept clusters, tags or links.

Brain sync stamps rows in the cache, so save the store afterwards. Report only when something happened: "Added to your brain: A, B. Already there: C. Updated: D (now Read)."

## Five books at all times

Currently Reading holds five books, one per slot. The slots and their themes are in `profile` (and `library_state.json`). `library.py currently` shows the count, free slots, ages and stale books.

- **Under five:** for each free slot, give two candidates and a pick, preferring Want to Read, with why it fits and its length. Rules: at most one heavy grief or trauma book at a time; at least one under 250 pages; no two from the same slot.
- **Stale** (over 90 days): ask whether to finish it, pause it back to Want to Read, or mark it DNF. Never move a book without their answer.
- **Finished book:** propose a refill next run. "What to read next" means filling open slots, not a list of ten.
- Choose from what the user rated 4–5, their to-read shelf, their goals and context. Use month-in-review's IDP (store records `idp-doc` and `idp-narrative`, read-only) and the reading plan in `profile` for the faith reading plan and the month's themes. The `profile` records the purpose the user gave for reading in a hard season; honour it.

## Shelf changes (writes)

Allowed: add to Want to Read; move to Currently Reading; mark Read with a date and a rating the user gave; move to Did Not Finish. Never: reviews, status updates, comments, friend or follow actions, deleting books, account settings.

Every change is public, so the user confirms first, in chat, for the exact batch (book, author, from → to, why); one yes covers that list in that session. Make each change per the procedures file and re-read the page to confirm. Then `set-shelf` (or `upsert`), `mark-refresh --incremental`, Brain sync, save the store. Propose Want to Read additions when a book fits a goal, a slot gap or something the user mentioned; never add one silently.

## Answers

- Last book read: `library.py last-read`. Since a date: `library.py finished --since YYYY-MM-DD`. Snapshot: profile counts, current books and their ages, one sentence of meaning.
- "Has the user read X" / weaving in books the user has read: use the stored read rows (`library.py find`), not brain notes or memory.
- Numbers first; no flattery about volume, no guilt about the to-read pile.
- Writing in their voice follows the style guide named in `profile`.
- For month-in-review, provide the snapshot: read count, books finished since the last snapshot, current books and ages, slot status, what changed.
