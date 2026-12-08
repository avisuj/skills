# financial-tracking — contract

## Interface

| | |
|---|---|
| Trigger | Uploads, spoken balance or goal updates, "update my financials", plan requests, questions about net worth, allocation, budget or goals |
| Inputs | Brokerage, insurance, bank, card and aggregator files; appraisal and closing PDFs; spoken updates |
| Produces | The dashboard (built each run), the Word plan on request |
| Live page | [Wealth Ledger](https://claude.ai/artifact/21rTMCJmC965tNQqhL8hVe): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream | None |
| Downstream | month-in-review reads the newest `Wealth Ledger Update` note for net worth and goal status, and may read the `goals` store record (read-only) |
| Never | Account or card numbers in any note; trade recommendations; writing when nothing changed |

## Storage contract

Layout: `store_layout.json`. Records live at `skill-store/financial-tracking/<key>`.

| Key | Source in the data | Format | Typical size |
|---|---|---|---|
| `profile` | `data/profile.md` | text | 2 KB |
| `perf` | `perf` | json | 3 KB |
| `rollover` | `rollover` | json | <1 KB |
| `budget` | `budget` | json | <1 KB |
| `paycheck` | `paycheck` | json | <1 KB |
| `spending` | `spending` | json | 3 KB |
| `goals` | `goals` | json | 5 KB |
| `notes` | `meta.notes` | json (string) | 19 KB, 2 parts |
| `sources` | `meta.sources` | json | 10 KB |
| `forecast` | `meta.forecast_rebuild` | json | 1.5 KB |
| `meta` | everything else in `financial_data.json` | json | 4 KB |
| `plan-script` | `scripts/generate_financial_plan.js` | text | 27 KB, 3 parts |

| Operation | Reads | May write |
|---|---|---|
| `question` | profile, meta, perf, rollover, budget, paycheck, spending, goals, notes | nothing |
| `update` | the above + forecast | meta, perf, rollover, budget, paycheck, spending, goals, notes, forecast, sources |
| `plan` | everything | plan-script (and data records if the plan corrected something) |

Not stored: the built dashboard, the rendered plan (both rebuilt on demand).

Invariants: never drop a `perf.years` column or a goal; decisions in `notes` stand until the data shows a genuine change; `rollover_outlook` is rewritten on every run.

## Brain contract

| | |
|---|---|
| Reads at start | The newest `Wealth Ledger Update` note: what changed last time, and which inputs it flagged as stale (ask for those first) |
| Publishes | `Wealth Ledger Update: YYYY-MM-DD` on every run that changed data, after the store write succeeds. Skip typo or cosmetic fixes |
| Body | 150–250 words, numbers first. Open with "Net worth is $X, down/up $Y since <date>." (month-in-review lifts that line). Then sources and their as-of dates; what drove the change; goal status changes; rollover outlook; forecast results if rerun; stale or unverified inputs |
| Privacy | Totals, changes, sources and goal status. No account or card numbers and no per-account identifiers. This skill sets these limits; `brain.py lint` shows them before every publish |
