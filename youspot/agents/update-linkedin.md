# Update Linkedin

> **Lives in YouSpot only.** Handle `@update-linkedin` · Custom · Daily, 7 AM

**Keeps the graph current with your LinkedIn activity, links engagement to real people, and writes a briefing on anyone new worth knowing.**

## Why it exists

LinkedIn's sync stores your posts and the reactions to them, but doesn't connect a reaction to a person. That linking, plus a short briefing on new connections, is what turns activity into relationships.

## Each run

- Reads its run marker first, so it never trusts a stale summary
- Picks up new connections from the browser-extension capture of your connections page
- Reuses existing contacts by exact profile URL; links duplicates with `same_as`
- Links reactions and comments to people
- Briefs anyone who connects or engages substantively: who they are, why it may matter, common ground, three topics, one opening question
- Checks each new person against the target account list

## Data

| | |
|---|---|
| Reads | LinkedIn posts, reactions and comments; the connections capture; contacts; target account list |
| Writes | Contacts, links, briefing notes, a run marker |
| Delivers | Run page and run notes. Email is off by choice. |

## Rules it has learned

- There is no LinkedIn connections API: the capture and the export are the sources
- Reaction count isn't the measure; don't call a post dead within a day
- Where an engager overlaps a live deal, write the guardrail beside it
- Carry forward what's unanswered instead of re-reporting it

## How the skills use it

Its contacts and briefings feed the contact map in the [capability lattice](../../skills/capability-lattice/) (contacts already in your graph go first), and the [play researcher](../../skills/account-play-researcher/)'s Step 0.

## Make your own

Needs the LinkedIn integration and the browser extension. See [Building your own](README.md#building-your-own).
