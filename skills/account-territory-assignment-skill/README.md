# Territory assignment

**Sorts a list of accounts into sales regions by where each company is headquartered.**

## Why I use it

Account lists arrive as spreadsheets with names and IDs but no clean location. Before I can plan a region, I need to know which accounts are in it. This skill finds each headquarters, applies my region map, and remembers the answer so the next list is faster.

It is usually the first step in the selling flow: territory, then [play research](../account-play-researcher/), then a [capability lattice](../capability-lattice/) on the best account.

## Ask it

- "Assign these accounts to regions" (paste a list, or attach a CSV or Excel file)
- "Which region is Acme Health in?"
- "Give me the regional breakdown of this list"

## What you get

- A summary in chat: accounts and share of total per region
- The full table: every input column plus HQ city, state, country and region, sorted by region
- An Excel workbook with an assignments tab and a summary tab
- A `Region: <name>` tag on each matched company in YouSpot, which is how the play researcher finds the region, plus a dated `Territory Assignment` summary note

## What it needs

- YouSpot (your region map lives in your profile; past assignments are reused)
- Web search, for headquarters the agent doesn't already know

## Make it yours

Your `profile` record holds your **region map**: which states belong to which region, plus any team rules (how to treat subsidiaries, for example). Ask your agent to "set up territory assignment for me" and tell it your regions. Anything outside the US is International; anything it can't place is Unknown.

The company name and deliverable brand come from [`ORG.md`](../shared/ORG.md).
