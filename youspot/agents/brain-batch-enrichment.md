# Brain batch enrichment

> **Lives in YouSpot only.** Handle `@brain-batch-enrichment` · Custom · Weekly, Tuesday 10 AM

**Step 2 of 4: submits one batch of up to 20 queued records for YouSpot's enrichment to fill missing fields.**

## Why it exists

Enrichment costs credits and has daily limits, so it runs once a week on a vetted list instead of on demand.

## Each run

- Reads the queue
- Sends all eligible IDs in a single enrichment call
- Records exactly what was requested and the aggregate result

## Data

| | |
|---|---|
| Reads | The maintenance queue |
| Writes | Enrichment requests; the queue |
| Delivers | None. |

## Rules it has learned

- At most 4 tool calls; no searching for new records
- Hitting the daily limit defers the rest to next week
- Submitted isn't verified: the Friday review checks

## How the skills use it

Fills company and contact fields the skills rely on (website, HQ, industry).

## Make your own

As for the planner. See [Building your own](README.md#building-your-own).
