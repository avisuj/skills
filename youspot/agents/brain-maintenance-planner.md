# Brain maintenance planner

> **Lives in YouSpot only.** Handle `@brain-maintenance-planner` · Custom · Daily, 10 AM Central · Regular work Mondays only; recovery only on other days

**Step 1 of 4 in the weekly cleanup: looks at one small page of records and queues sourced work for the next two steps.**

## Why it exists

A graph fed by many integrations collects gaps and duplicates. Instead of an expensive whole-graph audit, four small jobs share one private queue and do a bounded slice each week.

## Each run

- Reads the queue; if work is already pending, prioritizes it instead of finding more
- Looks at one page of up to 25 records, rotating companies, contacts and web links across weeks
- Queues up to 20 enrichment candidates that have a verified public source and a known missing field
- Queues up to 3 link or duplicate candidates with exact IDs and evidence

## Data

| | |
|---|---|
| Reads | The maintenance queue; one page of records |
| Writes | The maintenance queue only |
| Delivers | None. Writes only to the maintenance queue. |

## Rules it has learned

- At most 7 tool calls
- Never infer a duplicate from a name alone
- Never queue store notes, caches, traces or private captures
- If the cursor is unclear, stop rather than reset it

## If the saved boundary disappears

[Run recovery](run-recovery.md) continues only from a prior verified checkpoint with enough recorded IDs to avoid skipping or re-queuing records. Do not start over or advance the cursor by guesswork. A full or deferred queue is a reason to wait; enrichment submission is a separate job.

## How the skills use it

Cleaner company and contact records make every skill's lookups faster and more accurate.

## Make your own

The most portable agent here. Copy the four-step pattern and the caps. See [Building your own](README.md#building-your-own).
