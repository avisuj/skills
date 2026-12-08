# Brain maintenance review

> **Lives in YouSpot only.** Handle `@brain-maintenance-review` · Custom · Weekly, Friday 10 AM

**Step 4 of 4: verifies a sample of the week's work and sends the single weekly maintenance report.**

## Why it exists

Submitted work isn't finished work. This checks what actually changed and keeps one honest record of progress and cost.

## Each run

- Compares up to five submitted items against what was missing
- Marks only observed changes as verified
- Reports opened and completed, submitted versus verified, links created, backlog, next step
- Compares the week's credit balance as an account-wide figure

## Data

| | |
|---|---|
| Reads | The queue; a few records; the credit balance |
| Writes | One append to the queue |
| Delivers | The one weekly maintenance notification. |

## Rules it has learned

- At most 8 tool calls
- Informational only: never asks for approvals or merges
- Never infers what a single job cost

## How the skills use it

None directly.

## Make your own

As for the planner. See [Building your own](README.md#building-your-own).
