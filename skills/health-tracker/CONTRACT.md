# health-tracker — contract

## Interface

| | |
|---|---|
| Trigger | Labs, supplements, Oura/Withings refreshes, workout logs, body composition, goals and plans, progress questions |
| Inputs | Lab PDFs, the athletedata connector, conversation |
| Produces | `lab_tracker.html`, `fitness_tracker.jsx` (built from `fitness_tracker.template.jsx`), `supplement_stack.md` |
| Live page | [Fitness Tracker](https://claude.ai/artifact/R1zDGkzvy8iuzcPBiyeqrA), [Labs and Supplements](https://claude.ai/artifact/CSQZwQZQYmompgbKBpxUvT): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream | athletedata connector |
| Downstream | month-in-review reads `Fitness Dashboard` brain notes (and may read the `fitness` record's goals, read-only). weekly-checkin reads the newest note as background |
| Never | Lab values, supplement names or medication names in any brain note |

## Storage contract

Layout: `store_layout.json`. Records live at `skill-store/health-tracker/<key>`.

| Key | Source in the data | Format | Size |
|---|---|---|---|
| `profile` | `data/profile.md` | text | 2 KB |
| `labs` | `labs.json` except genetics | json | 10 KB |
| `genetics` | `labs.json` → `genetics` | json | 7 KB |
| `fitness` | `fitness.json` except the four below | json | 6 KB |
| `monthly-trend` | `fitness.json` → `monthly_trend` | json | 6 KB |
| `weekly-logs` | `fitness.json` → `weekly_logs` | json | 13 KB, 2 parts |
| `oura-summary` | `fitness.json` → `oura` | json | 22 KB, 2 parts |
| `living-plan` | `fitness.json` → `living_plan` | json | 10 KB |
| `ow-oura-monthly` | `oura_withings.json` → `oura.monthly` | json | 19 KB, 2 parts |
| `ow-oura-daily` | `oura_withings.json` → `oura.daily_120` | json | 14 KB, 2 parts |
| `ow-withings` | `oura_withings.json` → `withings` | json | 12 KB, 2 parts |
| `ow-meta` | the rest of `oura_withings.json` | json | 4 KB |
| `tracker-meta` | `tracker.json` except WEEKS | json | 6 KB |
| `tracker-weeks` | `tracker.json` → `WEEKS` | json | 18 KB, 2 parts |
| `supplements` | `data/supplement_stack.md` | text | 7 KB |

| Operation | Reads | May write |
|---|---|---|
| `question` | profile, fitness, monthly-trend, living-plan, labs, supplements | nothing |
| `labs` | profile, labs, genetics, fitness, supplements | labs |
| `supplements` | profile, supplements, labs | supplements |
| `weekly-log` | profile, fitness, weekly-logs, tracker-meta, tracker-weeks | weekly-logs, tracker-weeks, fitness |
| `refresh` | everything except labs, genetics, supplements | everything it read except profile |

Daily Oura and Withings rows are kept (120 days of Oura, the Withings recent window): the refresh script merges into them and two tracker charts plot them, and storing them is far cheaper than re-pulling 120 days on every run. Not stored: the built artifacts and the connector's raw pulls.

Invariants: the Fitness Tracker page draws `tracker-meta` and `tracker-weeks`, so they must agree with `fitness` and the connector data before every save (`scripts/check_tracker.py` exits 1 until they do); never overwrite an earlier lab draw; never accept a body-fat record without checking `glitch_note`; weeks stay keyed to their Sunday.

## Brain contract

| | |
|---|---|
| Reads at start of a fitness update | The newest `Fitness Dashboard` note, as the baseline for "since last refresh" |
| Publishes | `Fitness Dashboard YYYY-MM-DD` on every dashboard refresh (connector pull, goal or body-comp change, regenerated living plan), after the store write. Same date → update that note |
| Body | 150–250 words in a fixed order: refresh and data-through dates per source → Goal Board currents for every goal → latest body-comp read and the monthly morning mean with its change → monthly sleep, readiness and activity → flags worth a PCP question (breathing-disturbance index, SpO2 lows) → sessions-logged status → one or two next actions. No supplement stack, lab values or medication names |
| Privacy | Scores, body composition and goal status. No lab values, supplement names or medication names. This skill sets these limits; `brain.py lint` shows them before every publish |
