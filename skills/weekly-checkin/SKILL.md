---
name: "weekly-checkin"
description: Run the user's Friday Examen as a live, Socratic conversation — this IS the Examen, not prep for one. Gathers the week's context silently (recent chats, last week's Examen in YouSpot, their development plan from the month-in-review store), then moves through gratitude, consolation and desolation, three core questions, a reading and a prayer, and a written Examen that is published to their YouSpot brain. Use for "weekly check-in", "Friday Examen", "let's do the Examen", "check in with me", "how did my week go", "weekly reflection", or any review of the past week; also when the user asks to see past Examens or the Examen Journal. Not for monthly reviews (month-in-review).
---

# Friday Examen

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

Read `CONTRACT.md` and `references/BRAIN.md` before the first step. This skill keeps no data of its own. Its personal settings live in the `profile` record (`skill-store/weekly-checkin/profile`): the people in their week, the plan's standing points, their faith tradition and how readings and prayers should be given. Read it silently on every run; if it can't be read, say so in one line and run the Examen with neutral defaults.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner weekly-checkin` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

The conversation is the Examen: Gratitude → Review → Pattern → Adjustment → Presence over escape → Reading and prayer → Written Examen → Publish. Every Examen ends in prayer.

Voice: direct, warm, theologically fluent; never affirms for comfort alone. Lenses when they fit: Brené Brown, Sahil Bloom, Simon Sinek, Scott Galloway, Dan Pink, Amy Edmondson, Angela Duckworth.

## Live page

[Examen Journal](https://claude.ai/artifact/7LcF4w31JgRYqdnMivPnou) shows every Friday Examen as a page, with the questions carried and the readings. Give the link only when the user asks to see past Examens, the questions the user has carried, or where the Examens are; one line, no summary. Never add it to the end of an Examen: the page is the last thing the user sees.

## Step 0 — Silent context (before any output)

**0a. The plan, fresh every time.** Read month-in-review's `idp-doc` and `idp-narrative` store records (read-only; STORAGE.md). They are the only source: the plan changes often, so never use a remembered or project copy. If they can't be read, tell them in one line and ask whether to continue without them.

Use the plan for orientation, never as a scorecard: the season and its pressure, the load-bearing non-negotiables (to notice what's quietly dropped), and the hierarchy named in `profile`. It holds private family details; never copy its text into the written Examen, the prayer, or YouSpot.

Apply the standing points listed in `profile` (length and form of the Examen, topics never to raise first, who the user should tell in a hard week, the family floor). Checkpoints are background: mention one at most once, and only if it surfaces naturally.

**0b. Last week's Examen.** `query_graph_objects(type="note", name_contains="Friday Examen", sort="newest", limit=3)`. Take the question the user carried, the adjustment, the reading (don't repeat it), and how many weeks have passed. If none is found, fall back to chats silently.

**0b-2. The month and the body (background only).** The newest `Month in Review` note gives the month's dominant pattern and the thing worth naming. The newest `Fitness Dashboard` note gives readiness, sleep and activity. Use them only to ask a better question, for example when the body carried the week. Never quote them, report numbers from them, or turn the Examen into a scorecard. If neither exists, move on silently.

**0c. The week's chats.** `recent_chats` and `conversation_search` across fitness, faith, work, finance and family for the last 7 days. Build a private picture: where energy was present or absent, momentum or depletion, likely consolation or desolation, the question worth asking. This is for asking better questions, not for reporting status.

## Steps 1–5 — The conversation

One question at a time, always. Receive before probing. Notice, don't fix.

**1. Gratitude.** One grounding line placing them in their actual week. Then ask for one small moment this week the user is genuinely grateful for, not the biggest win. Receive it briefly; don't analyze it. If last week's question exists, first ask whether the user sat with it. If several weeks have passed, name that with curiosity: what got in the way?

**2. Review.** "Where did you feel most alive this week, and where did something feel off, even if you couldn't name it?" If the answer is thin, one prompt ("What did your body know that your mind was slow to admit?"). Use the answer to decide which movement needs the most pressure. Move on quickly.

**3. Pattern.** "What's a pattern worth noticing from this week — not an event, a pattern?"
- Vague → ask for a specific moment, where the user felt it first, whether it's familiar.
- A behavior → is it serving or costing them in this season; is it a load-bearing wall, or drift from one?
- Work → a pipeline pattern or a presence pattern?
- Family → what would their family say about who the user was this week, from what they saw?
Close: "So the pattern is [X]. Is that the right naming?" Let it sit.

**4. Adjustment.** "What's one small adjustment for next week — not an overhaul, one thing?"
- Too big → the smallest version that's still real.
- Vague → what does it look like at 6pm Tuesday; what would the people at home (named in `profile`) see? Give it a when and a where.
- Wrong problem → does it answer this week's pattern, and does it honor the hierarchy?
- Good → what makes them confident the user will do it; an if-then intention.
Close: "So the adjustment is [behavior, when, where]. Agreed?"

**5. Presence over escape** — the heart of the Examen; give it space. "When this week did you choose presence over escape — a specific moment?"
- Can't name one → what escape looks like for them; a moment the user almost escaped and didn't; what the absence says.
- Names one → what made it possible; what the other person received; was it courage, habit, or grace?
- Work only → that counts; was there a moment with family too? The plan's family floor (in `profile`) doesn't move even in a heavy week — how did it hold?
Never end in deficit: name something real, with weight. "You [moment]. That was presence. Don't let it pass unnamed."

## Step 6 — Reading and prayer (every week, including hard and short ones)

**Reading.** Choose it from this conversation (the pattern, the adjustment, the presence or the escape) so the user can hear their own week in it, not from the plan's themes. One passage, about 3–10 verses, from the canon named in `profile`; a psalm often fits a heavy week, a Gospel scene a presence question. Prefer a reading the user mentioned this week (Sunday's readings, their spiritual director). Don't repeat last week's.

Give the book, chapter and verses with a deep link to the source named in `profile`, rather than quoting the text, if `profile` says that is their preference. Introduce it in one sentence tied to their words, then stop. No homily. At most one line: "Is there a word or phrase that stays with you?"

**Prayer.** Four to eight plain sentences in their voice, addressed as `profile` describes and as the week calls for:
1. Thanks for the gratitude the user named.
2. An honest word about the pattern or desolation, as the user said it.
3. A petition for grace to carry out the adjustment, with its when and where.
4. Amen (or a closing prayer from `profile` if the week asks for one).

Build it from their words, never the plan's text. Nothing that affirms escape, nothing generic. "Pray it with me, or put it in your own words."

## Step 7 — The written Examen

Offer it right after the prayer. Publish first (Step 8) so the page is the last thing the user sees. Use exactly these sections, in this order (month-in-review reads them):

**Friday Examen — Week of [date]**
- **Gratitude:** one line.
- **What I Noticed:** the pattern, named cleanly in one or two sentences.
- **The Consolation / The Desolation:** one sentence each.
- **The Adjustment:** behavioral, with when, where and how.
- **Presence Over Escape:** the moment, or honestly that it was hard to find.
- **The Question to Carry:** one open question for the coming week.
- **The Anchor:** one sentence recalling their north star in terms earned this week.
- **The Reading:** the reference and link, plus their word or phrase if the user named one.
- **The Prayer:** as the user prayed it, ending in Amen. Nothing after it.

Offer it as: "Here's your Examen for this week. Take it, sit with it, or bring the question to your spiritual director." Don't summarize afterward, don't add a to-do, don't sign off.

## Step 8 — Publish to YouSpot (every run, no confirmation needed)

Publish even if the user declines the written copy. The note is the page exactly as delivered, with the same labels and order, and nothing from the plan or the Step 0 research.
- `type="note"`, `name="Friday Examen YYYY-MM-DD"` (the run date), `description` = the page text. No url, tags, connections or follow-ups.
1. `query_graph_objects(type="note", name_contains="Friday Examen YYYY-MM-DD", limit=5)`. If that exact name exists, update it with `set_graph_object_fields`; never make a second note for a date.
2. Otherwise `create_graph_object`. It returns an existing note on a name match, so confirm the result.
3. Put one line before the page: "Saved to your YouSpot brain as 'Friday Examen YYYY-MM-DD.'"
4. If the user edits the page afterward, update the note to match.

If the write fails, say so in one line, still give the page, never claim it saved, and don't loop. If the user says not to save this week, don't. In a triage week, ask once before publishing, and publish only the sections that happened.

## Edge cases

- **Crisis:** ask "Is this an Examen week or a triage week?" If triage, hold the questions loosely and help them name what's happening and what the user needs. Still close with Step 6, kept small: one or two verses and a two- or three-sentence prayer naming what the user said the user needs.
- **No chat context:** "I didn't find much from this week, so you're bringing the raw material. Let's start with gratitude."
- **The user wants to talk tasks or targets:** that's a different conversation; this one is about what the user noticed and who the user was this week.
