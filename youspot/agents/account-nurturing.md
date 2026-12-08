# Account nurturing

> **Lives in YouSpot only.** Handle `@account-nurturing` · Custom · Daily, 7 AM

**Finds timely, specific reasons to reach out to people at your target accounts, and keeps those accounts current in the graph.**

## Why it exists

Account news is only useful if it's new, dated and tied to something the buyer is accountable for. This agent does that sweep every morning so outreach starts from a real reason, not a generic check-in.

## Each run

- Works through the target account list in small batches
- Looks for dated developments since the last run, tied to what the buyer owns
- Adds missing people, `works_at` links and company context to the graph as it goes, and writes corrections onto records when an earlier run was wrong
- Drafts the outreach (as an unsent draft, never sent) in your writing style

## Data

| | |
|---|---|
| Reads | Target account list; company and contact records; the web; your connections; your writing-style note |
| Writes | Company context, contacts, links and corrections; unsent drafts |
| Delivers | Email, account by account. Nothing worth reporting, nothing sent. |

## Rules it has learned

- Check the publication date: old pages with fresh URLs have fooled earlier runs
- Never pad. A quiet account is reported as quiet
- Internal enablement material (pricing, funding programs, concessions) never reaches anything you might send
- A customer's regulatory trouble is context, never an opener
- Judgments that are yours (whether to comment publicly on a live account) are flagged, not made

## How the skills use it

Its company context and contacts are what the [capability lattice](../../skills/capability-lattice/) and [play researcher](../../skills/account-play-researcher/) read in their Step 0 ("what the brain already knows").

## Make your own

Needs a target-account group. The rules above are the valuable part; keep them. See [Building your own](README.md#building-your-own).
