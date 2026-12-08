# Brain connections

> **Lives in YouSpot only.** Handle `@brain-connections` · Custom · Weekly, Wednesday 10 AM

**Step 3 of 4: checks up to two queued pairs and creates missing, evidenced links, including `same_as` between duplicates.**

## Why it exists

Duplicates and missing links make an agent see two half-people instead of one. A `same_as` link lets retrieval treat a pair as one entity without a risky merge.

## Each run

- Opens only the exact records in each queued pair
- Verifies identity, direction, evidence and existing links
- Creates the missing link, or skips with a logged reason

## Data

| | |
|---|---|
| Reads | The maintenance queue; the queued records |
| Writes | Typed links; the queue |
| Delivers | None. The Friday review owns the report. |

## Rules it has learned

- At most 8 tool calls, 2 pairs
- Never merge, delete or create placeholder records
- An existing link is a no-op

## How the skills use it

Fewer duplicates means skills find one canonical company or person.

## Make your own

As for the planner. See [Building your own](README.md#building-your-own).
