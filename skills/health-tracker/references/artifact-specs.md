# Artifact Specifications

These define the structure each artifact must keep when regenerated. Data comes from the skill's YouSpot store (assembled into `data/` files for a run); structure comes from here. The live pages render these views from the store; a file is built only on request. If the user asks for structural changes, apply them, update this spec in the same repackage, and follow the new structure going forward.

---

## lab_tracker.html

Self-contained tabbed HTML (inline CSS/JS, no external dependencies). Tabs:

1. **Results** — the core table.
   - Rows: one per lab marker, grouped by panel (e.g., Lipids, Metabolic, CBC, Liver, Kidney, Hormones).
   - Columns: Marker | Unit | Reference Range | one column per draw date (oldest → newest, left → right).
   - Out-of-range values visually flagged (high/low, distinct styling). Keep flags computed against the lab's own reference range for that draw.
2. **Trends** — short written commentary per marker-of-interest: direction across draws (improving / worsening / flat), notable reversals, and items worth raising with the PCP. Regenerate this commentary from the full history each time — it should reflect all draws, not just the newest.
3. **Genetics** — table of gene | genotype/call | clinical relevance | interpretive note, sourced from `data/labs.json`'s `genetics` block (raw consumer genotype data, e.g. 23andMe). Leads with a caveat callout (source + limitations: not a clinical test, modest effect sizes, PCP is decision-maker). Rows with `flag_pcp: true` get a visible "Flag for PCP" badge. Cross-reference lab findings where genotype plausibly explains or contextualizes a trend (e.g., APOE genotype next to a triglyceride pattern, SLCO1B1 next to a statin conversation) — the value of this tab is connecting genotype to the person's actual lab history, not a generic report.
4. **How to Use** — brief instructions for reading the tracker (what flags mean, how draws are dated, that the PCP is the decision-maker, and that Genetics is informational only).

Regeneration notes:
- A new lab PDF = one new dated column. Markers absent from a given draw simply have an empty cell for that date.
- New markers = new rows in the right panel group.
- Never drop a historical column.
- Genetics data is added once from a raw genotype file upload and rarely changes; re-touch it only if a new genotype file is uploaded or a new lab draw creates a fresh cross-reference worth noting (e.g., a ferritin panel resolving the HFE carrier flag).

---

## fitness_tracker.jsx

Single-file React component, default export. **Canonical structure = the user's original "18-Year-Old Standard" tracker** (zinc-950 background, amber accents, Georgia display font, uppercase-tracking eyebrows) with skill-merged Oura sections. Header shows a visible data stamp (date + DATA_VERSION) so staleness is checkable at a glance. Readability preference (user, Jul 22 2026): light text palette — body text zinc-200/300, secondary zinc-400, dimmest zinc-500; never darker than zinc-500 for readable text on the zinc-950 background. Uses window.storage (tracker:months, tracker:weeks, tracker:current-stats, tracker:narrative) for in-session edits, but all seeds come from data/fitness.json on every regeneration.

Eight tabs (the first five below, then Recovery, Activity and Body & Vitals; Narrative is last):

1. **Dashboard** — Goal Board ONLY (current vs target for the five goals, editable), per user direction Jul 22 2026. No leverage points, no charts, no header BF stat — leverage analysis lives in the Narrative living plan; body-comp trends live in Monthly Trend. Goal currents/statuses regenerate from the latest data on every meaningful update.
2. **A/B Routine** — A / B / Rest split cards (days, morning, afternoon lists) from the `ROUTINE` and `RULES` constants (store record `tracker-meta`), plus the Permanent Rules callout. Update this tab (and the data) whenever the program changes.
3. **Monthly Trend** — editable Withings month-to-month body-comp table with computed BF%, the year-over-year mid-summer BF% bars, and the Oura monthly-averages chart (sleep/readiness/activity, lifetime-sleep reference line).
4. **Weekly Log** — Oura + Withings context table (Sunday-keyed weeks: sleep, readiness, activity, morning-avg BF%; sub-65 sleep highlighted), then the Weekly Threads log (paste-as-is summary, intensity 1-10, best pull-ups/chin-ups with overload badges vs prior week, readiness/sleep).
5. **Recovery** — driven by `OW.oura` (data/oura_withings.json). Last-30-day stat row (sleep, readiness, stressful days, resilience counts, temperature deviation); daily sleep and readiness (90 days); sleep contributors and readiness contributors as last-30 / prior-30 / lifetime comparison tables (red/green when more than 8% off lifetime); monthly sleep contributors (timing, deep, total, efficiency); stress vs recovery hours (60 days); stress and recovery by hour of day (90 days); temperature deviation (90 days).
6. **Activity** — driven by `OW.oura`. Stat row (steps, active calories, sedentary hours, days under 2,000 steps); daily steps (90 days, 2,000 reference line); last-30 / prior-30 / lifetime activity detail table (steps, calories, intensity minutes, sedentary hours, distance, inactivity alerts, score); monthly steps (36 months); monthly minutes by intensity, stacked (24 months); activity contributors table; monthly activity score and sedentary hours.
7. **Body & Vitals** — driven by `OW.withings` and `OW.oura`. Latest Withings read, best morning read this year, best month; full-history monthly BF% (15% goal line), weight/fat/muscle, hydration; every weigh-in for the last 120 days; yearly averages; Oura vascular age and PWV, SpO2 and breathing index (monthly); a PCP-signals card (blood-pressure signal days, vascular age history, SpO2 note, metabolic score). Records exclude single-read scale glitches by design (see `glitch_note`).
8. **Narrative** — the LIVING FITNESS PLAN: AI-generated sections rendered from the `living-plan` store record (synthesized from the plan document, Withings, Oura, and current goals). Regenerate the living_plan block on every meaningful data change (new connector data, logged weeks, goal changes, plateau breaks) — it is the plan of record. Below it, a small user addendum textarea (storage: tracker:narrative); fold addendum content into the next regeneration.

Regeneration notes:
- New logged weeks and month rows go into the store (`weekly-logs`, `tracker-weeks`, `monthly-trend`) so they survive regeneration; artifact storage is session-only.
- Storage keys for seeded data (months, current-stats) are scoped by a DATA_VERSION constant — bump it on every regeneration so new seeds always override values stored by older artifact versions. Leave tracker:weeks and tracker:narrative unversioned: user-entered weeks and the addendum must survive regenerations (read the addendum, absorb it into the next living_plan, then it may be cleared).
- Weeks keyed to Sunday start dates. Merge, never duplicate. Weeks beyond the last Oura export carry null sleep/readiness/activity (no sub-65 highlight on nulls).
- Refresh path: `scripts/refresh_from_connector.py` merges athletedata pulls into the existing blocks; a missing prefix (e.g. no Withings pull) leaves that block untouched. The CSV script `build_oura_withings.py` is a full-rebuild fallback only.
- Keep the component self-contained: React, recharts, lucide-react only. The artifact is built by `scripts/build_tracker.py` from `fitness_tracker.template.jsx`: data constants come from the store (`tracker-meta`, `tracker-weeks`, `living-plan`, `ow-*`), and `OW` is embedded by the build. Never hand-edit the built file; change data in the store, and change structure in the template (a repo change). Notes under the new tabs' charts must stay generic (no hard-coded dates or figures) because the data refreshes.
- Before presenting after any partial edit, verify integrity: every `<Component />` referenced in JSX has a matching `function Component` definition in the file, and braces balance. Partial string edits that replace "to end of file" are the known failure mode — they can delete component definitions that live below the edited section.

---

## supplement_stack.md

Markdown document. Sections, in order:

1. **Morning Stack** — table: Supplement | Dose | Brand | Notes.
2. **Evening Stack** — same columns.
3. **Problem-to-Stack Map** — table: Problem / Target | Supplement(s) | Rationale. Every supplement in either stack appears here at least once; every row's supplements exist in a stack. Keep the two in lockstep on every change.
4. **PCP Agenda** — running bullet list of items to raise at the next PCP visit (Rx-adjacent questions, lab-driven questions, flagged interactions). Items are removed only when the user says they've been addressed.
5. **Change Log** — one line per change with month/year: added / removed / moved AM↔PM, and the one-line reason.

Regeneration notes:
- A move AM↔PM changes which stack table holds the row; the problem-to-stack map row is unchanged.
- A removal deletes the stack row and its map row (unless another supplement shares the map row), and adds a change-log line.
- Notes column carries interaction flags and "monitor via [lab marker / subjective]" guidance where relevant.
