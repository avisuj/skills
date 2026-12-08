---
name: "month-in-review"
description: Run the user's Month in Review, a 30-day retrospective checked against their Integrated Development Plan (kept in their YouSpot store), with a required Goals Audit of hard questions. Archives each review and rolls the archive up into a Year or Decade in Review. Pulls automatically from their blog, YouSpot, Goodreads and Audible, and publishes a summary note to their YouSpot brain when a review is final. Use for "month in review", "monthly review", "how was my month", "monthly recap", "year in review", "decade in review", "show my past reviews", "open Month in Review", or any 30-day, annual or multi-year look back. Not for the weekly Friday Examen, which is the weekly-checkin skill.
---

# Month in Review

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

Read `CONTRACT.md`, `references/STORAGE.md` and `references/BRAIN.md` before the first step. The skill package never changes after a run: the archive, the IDP and the obituary live in the user's YouSpot store, and every run reads them and writes back only what changed.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner month-in-review` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

Insight first, not an activity log: patterns, energy, drift and presence matter more than completion rates. Every review includes a Goals Audit with hard questions, asked and answered during the review. Nothing carries into next month.

**Modes.** Inside a Claude Project → Mode A (Project Summary Card). General chat → Mode B (full review, archived). "Year in review" → Mode C. "Decade in review" → Mode D. Detect the mode before writing anything, and read the store first in every mode except A.

## Live page

| Page | Shows |
|---|---|
| [Month in Review](https://claude.ai/artifact/R8qw1jY2D2gNqbqXdLhyrS) | Timeline, Month, Threads, Goals, Plan, Year, Decade, Obituary |

When the user asks to see, open, pull up or share the month-in-review dashboard, the archive, the goals or the plan, or asks where it is, give the link and one line on what it shows; don't rebuild it. The page reads the store and brain notes live, so once a run's writes are confirmed it already shows them. Build a file version only when the user asks for a file, an offline copy or something to attach.

## Where things live

| Store record | Holds |
|---|---|
| `profile` | The decision hierarchy, people who need extra privacy, tracked measures and how each is computed, the blog repo and other enrichment sources, the theme vocabulary, writing style, the obituary's public-content limits |
| `archive` | `reviews.json` minus the parts below: schema version, owner, `last_updated`, domains, annual metrics, `goals_note`, `last_audited`, reading snapshots, obituary metadata |
| `month/YYYY-MM` | One record per month |
| `goals/<id>` | The goals register, one record per goal (order kept) |
| `idp-narrative` | The `idp` key: season, thesis, standing, monthly chapters, amendments, proposed amendments |
| `idp-doc` | The Integrated Development Plan, complete, in their words. The only copy |
| `obituary-doc` | Their living obituary draft |
| `metric-defs`, `year-reviews` | Metric definitions; Year in Review summaries |

Other files in the package: `references/schema.md` (record fields and statuses; read it before writing a record), `references/goals.md` (the goals audit method; read it every review), `month_in_review_template.html` (the dashboard: Timeline, Month, Threads, Goals, Plan, Year, Decade, Obituary), `scripts/build_artifact.py` (validates the data and builds the artifact), `scripts/pull_blog.py` and `scripts/reading_digest.py` (enrichment helpers).

## Standing rules

- **The IDP is the reference, not the judge.** Ask whether the month drifted or the plan should flex, and say which. Use the decision hierarchy in `profile`.
- **Amending the IDP** only when the user says yes: edit `idp-doc` in their wording, add an `amendments` entry (date, version, the changed passage before and after, reason), bump `idp.version` and `idp.last_amended`, update `idp.standing`, and save (operation `amend-idp`).
- **The obituary** is theirs. Never revise it without their yes; then edit `obituary-doc`, add a `revisions` entry, bump `version` and `last_revised`, update `fill_in` and `sources`, and save (operation `obituary`). Don't check it monthly, but do test goals against whether they move them toward it. It is public by design: follow the limits in `profile` on what it may never contain.
- **Never invent history.** Backfilled months are `partial` or `metrics_only` with a `completeness_note`; leave narrative fields empty rather than guess.
- **One method per metric.** Note any method change in `metric_notes`; never chart different methods as one line. Every new metric gets a `metric_defs` entry (`better`, `fmt`, how it is measured). Metrics come only from real sources. Measures with a fixed method (and retired ones to keep but not chart) are defined in `profile`.
- **Privacy.** The artifact may be shown on a screen. Keep family members' health, safety and identity details out of records ("a family care decision", not specifics); `profile` names who needs extra care. Never copy private IDP passages into a record, year review, note or blog. Adult-content and similar findings stay pattern-level. Blog posts are recorded as title, date, link and a pattern-level note.
- **Wording** follows the style named in `profile`: plain sentences, no triplets, no tidy closings.
- Anything `profile` says is tracked elsewhere (such as sales deal dates) stays out of the review.

## Automatic enrichment (every review, without asking)

Run before drafting. Say once, in the Sources line, what was used and what was unavailable.

**Brain (E0).** Read per the Contract: every `Friday Examen` note in the window (their count is the Examen metric), the `Fitness Dashboard` and `Wealth Ledger Update` notes in the window, and `Book:` notes created in the window. Where a brain note and chat memory disagree, the note wins for numbers, and the gap goes in `enrichment`.

**Blog (E1).** `python3 scripts/pull_blog.py YYYY-MM` (or `YYYY` for a year) clones the blog repo named in `profile` and prints posts, URLs, excerpts and `metrics.blog_posts`. Read each post in the period, plus posts just after it (label those "after the window"). Name plainly any gap between what the user wrote and what the data shows. No post in a month is data.

**YouSpot (E2).** Call `list_integrations` and use only what is connected. Read-only, except the B4 note. Never send, draft, generate, connect or change anything else.

| Source | Call | Goes into |
|---|---|---|
| LinkedIn posts | `get_my_linkedin_posts` (limit 50), count in period | `metrics.linkedin_posts`; topics as enrichment |
| Invitations | `ask_about_invitations` (sent by week, accepted) | `linkedin_invites_sent/accepted`; note the export date |
| Messages | `search_linkedin_messages` since period start | Pattern-level enrichment; no private names |
| Network at pipeline accounts | `ask_about_connections` for the pipeline accounts | Multi-threading line |
| Account news | `research_company` (domain), up to 5 pipeline accounts | News since the last deal note |
| Calendar, mail | `get_calendar_events`, `search_gmail_messages` (`in:sent newer_than:30d`) if connected | Drift evidence for the hierarchy's domains |
| Meetings, CRM | Granola notes, HubSpot summary if connected | Moved, stalled, pipeline |

Record unconnected sources in `caveats`.

**Reading (E3).** Read-only; never change Goodreads or Audible during a review. If the goodreads skill is installed, run its incremental refresh first (never a full refresh; if their browser is signed out, use the store as is). Then read the goodreads store's `library/` records, assemble them with `references/layouts/goodreads.json` into a temp dir, and run `python3 scripts/reading_digest.py <tmp>/data/library.csv YYYY-MM`. Write the month's `reading` object and `metrics.books_finished_dated`, `goodreads_read_total`, `goodreads_to_read_total`, `audible_finished_total`, plus a `reading.snapshots` entry in `archive`. Interpret it: time to finish, what has sat in Currently Reading, progress on the IDP reading plan, blog against library. Only books with a Date Read count as finished. Report pending Audible syncs as counts only.

Discrepancies between sources go in `enrichment` and in the Trending or Drift section; never average them away.

## Mode A — Project Summary Card

1. Window: the last 30 days. `recent_chats` (n=20) plus 4–5 `conversation_search` queries across output, decisions, problems, people, strategy and uncertainty. Run E1 for personal, faith or writing projects; E2 for sales or Foundation projects.
2. Write the card directly, with no preamble: Project, Domain (Sales/Work, Foundation, Personal, Other), Period, Month in One Line, Wins (2–4; quiet ones count), Decisions Made, Patterns, Open Questions, Energy Signals, Drift Signals (absence is data), Goal Signals (1–3 lines; no hard questions here), One Thing Worth Naming.
3. Close by telling them to paste the card into a general-chat Month in Review.

## Mode B — Month in Review

**B0 Research (silent).**
1. Read the store (operation `review`): `profile`, `archive`, `metric-defs`, all `goals/`, `idp-narrative`, `idp-doc`, and the last three `month/` records. Take the prior month's one-line, its dominant pattern, open questions, and every metric with history.
2. From the IDP: season, pressure, non-negotiables, hierarchy, checkpoints due.
3. Search chats: `recent_chats` (n=20) plus 5–6 `conversation_search` queries across work, the Foundation, family and faith, finances and fitness. Note what is conspicuously absent.
4. Run E0–E3.
5. Prepare the Goals Audit per `references/goals.md`: reconcile the register with the IDP and the trackers' goal blocks (read-only: health-tracker `fitness`, financial-tracking `goals`), set statuses, and draft 4–7 hard questions covering all four categories.

**B1 Cards.** Ask once whether the user has Project Summary Cards to paste. Skip this if the user already supplied sources or says to. Integrate cards as equal evidence and store them in `project_cards`.

**B2 Write the review** directly, under these headings:
- **The Month in One Line** — the arc as a human story.
- **What Moved** — real advances, including quiet, compounding ones.
- **What Stalled** — named without judgment.
- **The Dominant Pattern** — one cross-domain pattern.
- **Energy Map** — specific: generative vs. depleted.
- **Drift Check** — against the IDP, in the hierarchy's order.
- **Goals Audit** — lead with goals whose verdict changed or that the month tested: whether it is truly a goal, its status, the number. Name plan/tracker conflicts. Then ask the hard questions in this message and say they need answers before archiving.
- **Trending** — required when a prior month exists. A short table of key threads against the last one or two months, leading with the biggest mover; flag method changes.
- **Open Questions** — 2–3, asked one at a time.
- **The Thing Worth Naming** — one sentence the user may not have said aloud.
- **The Closing Question** — one question; ask it now and record the answer.

**B3 Ask, then archive.** Ask the questions one at a time and record each answer; a declined question is recorded `declined` and dropped. Archive when the user says it is final, asks to save, or stops correcting; if unsure, ask once. Don't archive if the user says not to.

Archive procedure:
1. Assemble what you read into `/tmp/month-in-review`.
2. Write the month record per `references/schema.md`. Replace an existing record only with one at least as complete. Update `last_updated`. Never write `question_to_carry` or `carry_resolution` (retired); if an old record has an open question, ask it now and record the answer there.
3. Write the month's `idp.chapters` entry (title, 2–4 sentences) and update `idp.standing`. Move only amendments the user approved.
4. Write `goals_audit`, update the register (new, reclassified or dropped goals with the reason), and set `last_audited`. The build enforces 4–7 questions across all four categories.
5. Validate: `python3 scripts/build_artifact.py /tmp/month-in-review /tmp/month_in_review.html` checks the archive before it is saved; fix any errors. Only this month, the goals, the IDP and the archive record need to be in the work dir; read the remaining `month/` records (operation `artifact`) only if the user asks for a file copy.
6. `store.py split --base`, write the changed records (this month, goals, `idp-narrative`, `archive`), and confirm them.
7. Publish the B4 note.
8. Point them to [Month in Review](https://claude.ai/artifact/R8qw1jY2D2gNqbqXdLhyrS) in one line; it shows the new month on its next open.

**B4 YouSpot summary note** (Mode B monthly reviews only, when the user's request authorizes publishing; declining archiving does not authorize a separate summary write).
- Name: `Month in Review: <Month YYYY>`. Check first with `query_graph_objects(type="note", name_contains="Month in Review", limit=50)`; `create_graph_object` silently returns an existing match, so never trust it without checking.
- New: `create_graph_object(type="note", name=..., description=...)`, nothing else. Existing: update only `description` with `set_graph_object_fields`, and only if the user asked to replace or extend that month.
- Description, 150–250 words in their style: the period and key; the one-line; moved and stalled; the dominant pattern; drift status for each hierarchy domain; goals that changed, with numbers, and how many questions were asked, answered and declined (not the answers); two or three trending numbers; the thing worth naming. Same privacy rules as the archive.
- Report in one line ("Published to your brain: Month in Review: October 2026."). If it fails, say so once; the archive is unaffected. Never write anything else to the brain.

## Mode C — Year in Review

Work from the archive (operation `year`), not chat memory. State coverage first (how many months are `full`, `partial` or `metrics_only`) and don't smooth over gaps. Analyze: the arc of the one-lines; each metric's first-to-last shape (check `metric_notes`); recurring themes; drift counts by domain; which questions were answered, declined or left open (including old carried questions); the repeated "thing worth naming"; the year against the IDP's year-end measures and chapters; the goals ledger (added, dropped, reclassified, long-behind goals, questions by category).

Write under these headings: Coverage · The Year in One Line · The Arc · What Moved Across the Year · What Never Moved · The Pattern That Kept Showing Up · Questions: Answered and Dropped · Drift Check Against the IDP · The Thing Worth Naming · One Question for the Next Year. Offer to save it in `year-reviews` (`year`, `generated`, `coverage`, `one_line`, `thing_worth_naming`, `question`). Publish a `Year in Review: YYYY` note only if the user asks, by the brain protocol, with the same privacy rules as B4.

## Mode D — Decade in Review

Mode C one level up. Group by year, then by season of life; use `year-reviews` where they exist. Weight endurance over events: what stayed true, and what changed that the user wouldn't have predicted. Be explicit about thin coverage, and check that metrics were measured the same way across years. Ask what the goals actually got them. End with one question about the next decade, not a plan.

## Backfill sources (in order; say what was found and not found)

The store → blog year-in-review posts (`*Looking-Back-at-YYYY-Year-in-Review*`; seed `year_reviews` with `source` = blog) → brain notes (`Friday Examen`, `Fitness Dashboard`, `Wealth Ledger Update`, `Month in Review`) → past chats (`conversation_search` for "month in review", "Project Summary Card", "Month in One Line", the month name; open with `read_conversation`) → the Google Drive folder named in `profile` → the trackers' store records (read-only). Anything recovered from a summary is `partial`.

## Tone and edge cases

- Patterns over events. Absence is data. Name drift, depletion and avoidance accurately, not harshly.
- Hard questions cite a fact, aim at a goal, and never shame. Ask about pushing harder only where the IDP hierarchy allows it.
- **If an answer sounds like despair, stop the audit and respond to the person.**
- If the user won't answer, don't push; record `declined`.
- Thin chat history: say the synthesis is thinner and invite Project Summary Cards.
- First review: say there is no baseline yet. If a prior review exists, reference its pattern in one sentence.
- Prior month missing: say so and offer a backfill. This month already archived: show it and ask whether to replace or extend; never replace a `full` record with a thinner one.
- Store unreachable or a record invalid: tell them, rebuild what can be recovered, and mark recovered months `partial`.
- After archiving, offer to bring the review into their next Examen as context.
