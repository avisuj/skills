---
name: "financial-tracking"
description: Manage the user's Wealth Ledger — the household balance-sheet dashboard, its data (kept in the user's YouSpot store), and the Word comprehensive financial plan generated from it. Use whenever the user uploads a brokerage, insurance, bank, card or aggregator CSV or statement; says "update my financials", "refresh the dashboard", "generate the financial plan"; mentions or asks to open the Wealth Ledger; or asks about net worth, asset allocation, the rollover IRA, budget, spending, debt payoff, or progress toward their financial goals — even with no file attached.
---

# Wealth Ledger

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

Read `CONTRACT.md` (what this skill reads and writes), `references/STORAGE.md` (how the store works) and `references/BRAIN.md` (brain notes) before the first step. The skill package never changes after a run: data lives in the user's YouSpot store, and every run reads it, works on it, and writes back only what changed.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner financial-tracking` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

## Live page

| Page | Shows |
|---|---|
| [Wealth Ledger](https://claude.ai/artifact/21rTMCJmC965tNQqhL8hVe) | Overview, Allocation, Budget & Spending, Goal Tracker |

When the user asks to see, open, pull up or share the dashboard or Wealth Ledger, or asks where it is, give the link and one line on what it shows; don't rebuild it. The page reads the store and brain notes live, so once a run's writes are confirmed it already shows them. Build a file version only when the user asks for a file, an offline copy or something to attach.

## Where things live

| Store record | Holds |
|---|---|
| `profile` | Household name, the five goals, the outlook allocation table, standing decisions (such as an intended over- or under-weight), institutions and account roles, tone notes |
| `perf` | Assets, liabilities, net worth and composition by year |
| `rollover` | IRA target vs. actual |
| `budget`, `paycheck`, `spending` | Recurring budget, paycheck split, the current spending analysis |
| `goals` | The Goal Tracker's goals (`status`, `pct`, `detail`) |
| `notes` | `meta.notes`: confirmed exclusions, cancelled items, known gaps, their explicit decisions. These stand until the data shows a genuine change |
| `sources`, `forecast`, `meta` | Source log; the latest forecast rebuild; everything else in `meta` (`last_updated`, `current_year`, `rollover_outlook`, …) |
| `plan-script` | Their personalized `scripts/generate_financial_plan.js` (the Word plan template, with their constants) |

`dashboard_template.html` is a four-tab Chart.js dashboard (Overview, Allocation, Budget & Spending, Goal Tracker). `scripts/build_dashboard.py <work_dir> <out.html>` splices the data in and smoke-tests the JSON, for a file copy on request; the live page uses the same template. Never hand-edit the data blob.

## Every run

1. `store.py plan store_layout.json <question|update|plan>`, then read those records (STORAGE.md). Always read `profile` and `notes`.
2. Questions: answer from the records with numbers. Nothing is written.
3. Anything that changes data, however small (one balance, one goal status, a new outlook classification): assemble into `/tmp/financial-tracking`, change `data/financial_data.json` there, update `meta.last_updated` and `meta.sources`, then `store.py split` with `--base` and write the changed records.
4. Point them to the [Wealth Ledger](https://claude.ai/artifact/21rTMCJmC965tNQqhL8hVe) in one line (it now shows the update). Build a dashboard file only if the user asks for one.
5. Publish the `Wealth Ledger Update: YYYY-MM-DD` brain note (CONTRACT.md).

## Every run: rollover target from the economic outlook

`rollover.target` is re-derived on each run, alongside whatever else was asked. Search the web fresh each run; don't reuse an old read. Use the allocation table in `profile`: the user set those percentages, so don't change them unless the user tells you to. They apply to the full account total. Honour any standing decision in `profile` about a specific holding: show the deviation as it is, and never "fix" it or recommend trimming it.

**Classify** from two signals: the consensus 12-month recession probability (Fed and regional-Fed surveys, the WSJ economist survey, the Sahm Rule, yield-curve models) and live equity conditions (is a ≥10% drawdown underway?).
- Recession highly likely: probability around 50% or more, or a recession confirmed or imminent.
- Correction likely: low-to-moderate recession odds but a live or recent correction.
- Stable: low odds, no correction, unremarkable growth.
- Bull: very low odds, indices near highs, broad strength, low volatility.
- Mixed signals → the more conservative tier, and say so.

Write `meta.rollover_outlook` = `{classification, as_of, rationale, sources}`. This counts as a data change. Present it as a judgment, not a precise calculation.

## Uploads

**Brokerage positions and history.** Inspect the headers.
- *Positions export* (Symbol, Quantity, Current Value): feeds `rollover.actual`. For any symbol not in the targets, ask for its target.
- *Transaction history*: feeds contributions. It changes `perf.investment` only if it states totals.
- *Cross-checks*: compare any account total against `perf.investment`. Surface a mismatch rather than picking one. A year-end snapshot for a new year adds a `perf.years` column (`null` for series it doesn't cover).

**Insurance and annuity statements.** Identify what the file holds (the profile names each account's role).
- *Policy cash value*: `perf.insurance`.
- *Roth or brokerage balance*: `perf.investment`. Ask whether it is incremental or a restated total.
- *Premium log*: informational only, unless it states a resulting balance.
- *Statement dates*: update the matching `perf.years` column; a mid-year statement updates the current year.

**Transactions** (bank, card or aggregator). Each upload does three things by default:
1. **Normalize.** Inspect the headers (formats vary, e.g. `"- $255.71"` with a Type column of Transfer/Discretionary/Fixed/Income). Strip `$`, spaces and commas. Count only spend rows (Discretionary or Fixed, negative). Transfers between their own accounts are not spend.
2. **Recompute `spending`:** top categories, monthly totals, the top-5 monthly trend, largest transactions, `totalSpend`, `txCount`. Inside the data window an empty category-month is `0`; outside the window it is `null`.
3. **Rebuild `budget` from recurring spend.**
   - A recurring item appears in 3 or more distinct months; start from Fixed rows when they exist.
   - Add structurally certain bills that are too new to reach 3 months (a new mortgage or HELOC).
   - Exclude lumpy project or medical spend even if it repeats; mention it in the spend notes instead.
   - Each line item is its average over the months it actually appears.
   - Respect confirmed exclusions and cancellations in `notes`, and record new ones there.
   - Flag real ambiguities (a possible finite payment plan, a charge for something noted as cancelled), but ship your best-judgment version rather than blocking.

A new period replaces the current `spending` block. Mention the prior period's totals in your summary, and offer a `spending_history` array only if the user wants a multi-period trend.

**Spoken updates** ("liabilities are now $X", "we closed on the condo") are data updates too. Find every affected field (often `perf` plus a goal) and save them.

## Interpretation and staleness

- Updates refresh meaning, not just numbers. When new data changes the picture, update the affected goal's `status`, `pct` and `detail`, because the Goal Tracker renders from them. Skip the prose for changes that don't move the picture. The test: would the Goal Tracker mislead someone after this update?
- When a full-balance update lands in a new year, move `meta.current_year` forward; the Overview cards read that year. Later years remain projections.
- Known structural gaps are listed in `profile`. Don't restructure the schema without asking, because it changes the Overview chart.
- When two sources can't be reconciled, say so plainly.

## Word financial plan

Use the docx skill, with the `plan-script` record as the template; don't build from scratch. If the user wants only one or two sections refreshed, edit just those in the latest plan.

1. Operation `plan`: assemble into `/tmp/financial-tracking`; the script lands at `scripts/generate_financial_plan.js`.
2. These sections are already wired to the JSON: 1 (snapshot), 2.2–2.4 (recurring budget, spend observations, cash after average expenses), 4–6 (goal narratives) and 8 (rollover rebalancing).
3. **Section 2.4, cash after average expenses**, is derived:
   - Average monthly expense = (`spending.totalSpend` − `ONE_TIME_CATEGORIES` − `spending.oneTimeItems`) ÷ the months from Jan 1 of `meta.current_year` to `meta.last_updated`.
   - Net that against the `INCOME_LOW`/`INCOME_HIGH` constants, which Section 2.1 shares.
   - If expenses exceed income, lead with it; don't soften it.
   - Revisit the one-time lists when categories change or an item is confirmed as one-time.
4. **Fill every `FILL IN` from sources; never invent figures:**
   - Real estate: appraisal PDFs, via the pdf-reading skill.
   - Named account balances: statements or the latest CSVs.
   - Income, loan terms and timelines: what the user states, or their documents.
   - Monte Carlo (Section 7): run it fresh with numpy using the stated return and volatility assumptions, then hardcode the table into the script.
5. Edit with `str_replace` section by section; run `node`.
6. Render to PDF, then to images with `pdftoppm`, and check every page for table overflow and heading levels.
7. Present the plan. Save the edited script back to the store (`plan-script`), and save the JSON too if writing the plan surfaced a data correction.

## Tone

Financially precise and direct: state risks plainly, show the math in sequence, no hedging. After an update, lead with what changed and what it means for the goals, then the one-line store and brain reports.
