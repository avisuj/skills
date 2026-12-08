# Network updates

> **Lives in YouSpot only.** Handle `@network-updates` · Custom · Weekly, Tuesday 7 AM

**A short Tuesday roundup of verified job changes affecting people at your target accounts.**

## Why it exists

A champion leaving, or a new executive arriving, changes a deal. This agent reports only verified moves, one line each.

## Each run

- Reads the target account list and the last eight days of job-change signals
- Matches each person to the existing contact by ID or exact profile
- Verifies the new role, employer and date, preferring first-party evidence
- Emails one line per move: old role, new role, date, why it matters, source

## Data

| | |
|---|---|
| Reads | Target account list; job-change signals; contacts |
| Writes | Run record |
| Delivers | Email when there are moves; a quiet week is recorded on the run page. |

## Rules it has learned

- A headline change alone doesn't prove a move
- Owns job moves only: account news belongs to Account nurturing, reconnects to Weekly warm list
- If coverage is incomplete, say so rather than calling it a quiet week

## How the skills use it

None directly. Its output is for you.

## Make your own

Needs a target-account group and the job-change integration. See [Building your own](README.md#building-your-own).
