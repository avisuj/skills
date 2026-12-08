---
name: "health-tracker"
description: Manage the user's three health artifacts — lab tracker, fitness tracker and supplement stack — from data kept in their YouSpot store, and answer questions from that data. Use whenever the user mentions labs, blood work, a lab PDF, supplements or their AM/PM stack, adding/removing/moving a supplement, Oura or Withings data (pulled live from the athletedata connector), logging workouts or a week of activity, body composition, fitness goals, training plans, or progress ("what was my HDL last draw", "what's in my evening stack", "am I on track for my mile goal") — or asks to open the Fitness Tracker or Labs and Supplements page, even with no file attached.
---

# Health Tracker

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

Read `CONTRACT.md`, `references/STORAGE.md` and `references/BRAIN.md` before the first step. The skill package never changes after a run: data lives in the user's YouSpot store, and every run reads it, works on it, and writes back only what changed.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner health-tracker` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

| Store records | Data file (after assemble) | Artifact |
|---|---|---|
| `labs`, `genetics` | `data/labs.json`: every draw (markers, values, ranges, flags, provider notes) and the genetics block | `lab_tracker.html` |
| `fitness`, `monthly-trend`, `weekly-logs`, `oura-summary`, `living-plan` | `data/fitness.json`: goals, monthly body comp, weekly logs, Oura summary and signals, the living plan | `fitness_tracker.jsx` |
| `ow-oura-monthly`, `ow-oura-daily`, `ow-withings`, `ow-meta` | `data/oura_withings.json`: Oura and Withings monthly history plus the last 120 days of daily rows. Written only by the refresh script, never by hand | `fitness_tracker.jsx` (Recovery, Activity, Body & Vitals) |
| `tracker-meta`, `tracker-weeks` | `data/tracker.json`: the tracker's display constants (goal board, routine, rules, monthly rows, weeks, header) | `fitness_tracker.jsx` |
| `supplements` | `data/supplement_stack.md`: AM/PM stacks, problem-to-stack map, PCP agenda, change log | `supplement_stack.md` |
| `profile` | `data/profile.md`: the goals, devices, conventions, PCP and tone | — |

## Live page

| Page | Shows |
|---|---|
| [Fitness Tracker](https://claude.ai/artifact/R1zDGkzvy8iuzcPBiyeqrA) | Goal board, A/B routine, monthly trend, weekly log, recovery, activity, body & vitals, narrative |
| [Labs and Supplements](https://claude.ai/artifact/CSQZwQZQYmompgbKBpxUvT) | Out-of-range markers with trends, watchlist, every panel and draw, AM/PM stacks |

When the user asks to see, open, pull up or share the fitness tracker, lab tracker or supplement stack, or asks where it is, give the link and one line on what it shows; don't rebuild it. The page reads the store and brain notes live, so once a run's writes are confirmed it already shows them. Build a file version only when the user asks for a file, an offline copy or something to attach.

The data is the source of truth; artifacts are views rebuilt from it per `references/artifact-specs.md` (read it before regenerating). Build the fitness tracker with `python3 scripts/build_tracker.py <work_dir> <out.jsx> --bump`. Past chats are a fallback only.

## Every run

1. `store.py plan store_layout.json <question|labs|supplements|weekly-log|refresh>` and read those records. Always read `profile`.
2. Questions: answer from the records with numbers and connect domains when relevant (for example, a supplement against a lab trend). Nothing is written.
3. Changes: assemble into `/tmp/health-tracker`, edit or run the scripts there, update `last_updated`, `store.py split --base`, write the changed records, confirm. The live pages show the result; regenerate an artifact file only if the user asks for one.
4. Point them to the page that changed in one line: [Fitness Tracker](https://claude.ai/artifact/R1zDGkzvy8iuzcPBiyeqrA) for fitness, [Labs and Supplements](https://claude.ai/artifact/CSQZwQZQYmompgbKBpxUvT) for labs and supplements. On a fitness dashboard refresh, publish the brain note (CONTRACT.md).

**Refresh meaning, not just tables.** When new data shifts the picture (a plateau breaks, sleep recovers, a milestone lands, a projection moves), re-synthesize the fitness `living_plan`, its leverage points and the goal statuses, and date-stamp the plan. Fold in and acknowledge anything the user wrote in the Narrative addendum. Lab Trends commentary is rebuilt from the full history on every draw; reflect fitness-relevant lab threads (lipids, hematocrit, vitamin D) in the plan. Keep supplement cross-references in sync, and keep the `tracker-meta` goal board in step with `fitness` goals. Skip rewrites for trivial edits.

**Staleness.** If the user references something the data lacks, say so and ask. If an earlier update seems lost, check the newest `Fitness Dashboard` brain note, then `conversation_search`, and merge it in. If a value can't be recovered, mark it (labs use `"WNL"` for known-normal-but-unrecovered); never drop or invent history. Reconcile `unconfirmed` items with them on the first touch of that domain, then clear the flag.

## Labs (PDF)

1. Extract the draw date, lab, every marker, value, unit, reference range and the provider notes (use the pdf-reading skill if needed). Confirm the date if it's ambiguous.
2. Insert the draw in chronological order; never overwrite earlier draws. Add new markers and mention them.
3. Regenerate `lab_tracker.html` in full: flag out-of-range values against that draw's own range, and show direction across draws. Call out directly any previously normal marker that is moving the wrong way.
4. Their PCP is the clinical authority. If something looks significant, say so once, suggest raising it with the doctor, and move on.

## Supplements

Changes arrive conversationally ("adding X", "drop Y", "move Z to PM"). Update the right stack table, the problem-to-stack map (row added or removed), and add a dated change-log line.
- Adding: check timing (with food, stimulating vs. sedating), absorption conflicts and Rx-adjacent interactions. Flag once, then do what the user decided. Rx-adjacent concerns go on the PCP agenda.
- Moving AM↔PM: one sentence if questionable, then do it.
- Optimizing (when asked, or when an obvious opening appears): timing and absorption, redundancy, evidence-to-cost, and what the current labs support or undercut. Concrete, prioritized, offered once.

## Fitness

**Oura/Withings via the athletedata connector (no uploads).** The connector is the source for Oura and Withings; don't ask for CSV exports. Check `get_connection_status`/`athletedata_subscription_status` first. If Oura or Withings isn't connected, say so and stop; ask for the connection, not a file.
1. Window: from the 1st of the month containing `oura_withings.json` `last_updated` (so the stored partial month is fully recomputed) through today. Use today minus 59 days instead when that is earlier, which also refreshes the 30/prior-30 windows. Pull DAILY rows, never `aggregate:"month"`; split long windows into chunks of about 30 days if a result comes back aggregated.
2. Pull, saving each raw result as JSON into a scratch dir (chunks as `sleep_1.json`, `sleep_2.json`): `oura_get_daily_sleep` → `sleep*.json`, `oura_get_daily_readiness` → `readiness*.json`, `oura_get_daily_activity` → `activity*.json`, `oura_get_daily_stress` → `stress*.json`, `oura_get_daily_spo2` → `spo2*.json`, `oura_get_cardiovascular_age` → `cvage*.json`, `withings_get_measurements` (startdate = window start) → `withings*.json`. Run `get_data_coverage` if a stretch looks empty, so a dead ring isn't read as rest.
3. Run `python3 scripts/refresh_from_connector.py <scratch_dir> /tmp/health-tracker --apply-fitness` (no `--embed`: the build embeds). It merges by date without duplicating (the newer pull wins), converts Withings kg to lb, rebuilds `data/oura_withings.json`, and upserts `monthly_trend` rows and weekly context (sleep, readiness, activity, morning BF%) in `fitness.json`. Read its NOTE lines and relay them: a stored month it refused to overwrite, windows carried forward, or a possible new best-BF record (never accept a record until it is checked against `glitch_note`; the script never overwrites records itself).
4. Connector gaps, carried forward unchanged and stated as such: the stress-by-hour-of-day profile (no connector tool) and resilience counts (`oura_get_daily_resilience` returns 401). Withings VO2 max, BP and vascular age also come through `withings_get_measurements` (and `get_blood_pressure`); extend the script before surfacing them.
5. Sanity-check the result against what the connector says (`get_athlete_context` baselines, the latest weight in the Withings result) and note differences. Update `tracker-meta` (goal board, monthly rows, header line) and `tracker-weeks`, regenerate the living plan per the refresh rules, then run `python3 scripts/check_tracker.py /tmp/health-tracker --fix` and settle anything it still lists (goal values that disagree), then save the store; the Fitness Tracker page shows it on its next open.

Fallback only: if the connector is down for a long stretch and the user sends Oura CSV or Withings `weight.csv` exports, run `python3 scripts/build_oura_withings.py <uploads_dir> /tmp/health-tracker` (full rebuild from exports).

**Weekly logs from conversation.** Weeks are keyed to their Sunday start. Confirm before writing ("Logging this to the week of Sunday, July 19 — correct?") unless the user named the Sunday. Log sessions, skill progress, and any sleep or readiness context, in both `weekly_logs` and the tracker's `WEEKS`, and run `scripts/check_tracker.py` before saving. The benchmark weight convention is in `profile`.

**Goals and plans.** Goals live in the `fitness` record and render on the Dashboard; the current set is in `profile` and the record. Plans are grounded in the data, sequenced by leverage (the constraint that unlocks the most goals), concrete (sessions per week, progressions, checkpoints), and stored in the narrative. Progress reviews compare the latest data to targets and checkpoints; flat is a finding, reported with a specific next adjustment.

## Tone

Follow the tone notes in `profile`. Lead with the data, flag concerns once, carry out decisions without re-litigating them, and keep post-update summaries short.
