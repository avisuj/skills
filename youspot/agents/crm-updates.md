# CRM updates

> **Lives in YouSpot only.** Handle `@crm-updates` · Custom · Daily, 9 AM Central · Regular work Mondays only; recovery only on other days

**Keeps target accounts, opportunities, leads and contacts in the graph in step with your CRM's saved views, and reports only what changed.**

## Why it exists

The CRM is the record of which accounts are in play, but it sits behind a corporate sign-in that agents can't reach. The workaround: you save the CRM views with the YouSpot browser extension, and this agent reconciles the graph against those captures every week.

## Each run

- Finds the saved CRM view captures through a tag, and checks whether each capture changed since the last run
- Adds new target accounts (never removes any), and replaces opportunity, lead and contact sets only when a view is complete
- Appends dated lines to records instead of overwriting them
- Reports counts first (created, updated, linked, skipped, unreadable), then only what's new

## Data

| | |
|---|---|
| Reads | Saved CRM view captures (web links); existing companies and contacts |
| Writes | Target account list membership; company and contact records; dated notes on them; a run record |
| Delivers | Run page only. Email is off by choice. |

## Rules it has learned

- A close date passing on a stale capture isn't news: it can't tell whether the deal closed, slipped or moved
- Never guess a name from an unreadable row; never delete because list membership changed
- When the capture is stale, name the one fix (re-save the view) instead of repeating the observation

## If the saved views are stale or incomplete

Re-save Opportunities and Leads through the YouSpot extension while signed in to Dynamics. Compare the readable rows with each view's footer. Keep the last complete data rather than assuming missing rows were removed. [Run recovery](run-recovery.md) can pick up work blocked by old captures once both are fresh and complete, if no later sync has already used them.

## How the skills use it

Defines the target account list and keeps company records current. The [play researcher](../../skills/account-play-researcher/), [capability lattice](../../skills/capability-lattice/) and [territory assignment](../../skills/account-territory-assignment-skill/) all start from those company objects, and the Account Board shows them.

## Make your own

Needs a CRM whose views you can save with the browser extension, and a target-account group in YouSpot. See [Building your own](README.md#building-your-own).
