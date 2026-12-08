# HR partner post alerts

> **Lives in YouSpot only.** Handle `@hr-partner-post-alerts` · Custom · Weekly, Friday 7 AM

**Watches a short list of HR-technology vendors' own LinkedIn pages for announcements a healthcare workforce leader would care about.**

## Why it exists

Partner news can open a conversation with a healthcare buyer, but almost all of it is noise. The bar is strict on purpose: it has passed roughly one item in fifteen runs.

## Each run

- Searches the named vendors' first-party posts since the last run
- Keeps only posts about healthcare workforce: staffing, scheduling, payroll, compliance, labor cost, retention
- For each: company, date, link, what it says, why it matters

## Data

| | |
|---|---|
| Reads | LinkedIn post search |
| Writes | Run record |
| Delivers | Email only when something qualifies. |

## Rules it has learned

- Company posts only: no job ads, culture posts, partner marketing or listicles
- Match reshared stories by content, or the same item arrives five times
- Moved from daily to weekly to save checks

## How the skills use it

None directly.

## Make your own

Swap in the partners you co-sell with and the buyer you serve. See [Building your own](README.md#building-your-own).
