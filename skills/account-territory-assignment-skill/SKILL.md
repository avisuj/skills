---
name: "account-territory-assignment-skill"
description: Assign a list of accounts to sales regions by headquarters location, with a regional summary and an Excel workbook. Use whenever the user provides company accounts (pasted, CSV, or Excel) and asks for territory or region assignment, HQ enrichment, a regional breakdown, or account distribution.
---

# Account Territory Assignment

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

Read `CONTRACT.md`, `references/STORAGE.md` and `references/BRAIN.md` before the first step. The region map (which states belong to which sales region) is in this skill's `profile` record, `skill-store/account-territory-assignment-skill/profile`. Read it at the start of every run. If it can't be read, say so and stop rather than guess the regions.

Read `references/ORG.md` first: it names the company, its verticals, the playbook record and the brand every deliverable uses.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner account-territory-assignment-skill` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

An HQ outside the US → **International**. An unresolvable HQ → **Unknown**.

## Live page

[Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H) shows every company the three account skills have touched (region, latest play scoring, top play, lattice) and the playbook. When the user asks to see, open, pull up or share the account board or the latest territory split, or asks where it is, give the link and one line on what it shows; don't rebuild it. The page reads the store and brain notes live, so once a run's writes are confirmed it already shows them. After publishing this run's brain notes, add one line: "It's on your Account Board."

## Steps

1. **Read the brain.** Load the newest `Territory Assignment` note and reuse the HQ and region of any account already assigned, unless the user asks to re-check. For the rest, look for the account's company object in their graph and use a stored HQ location.
2. **Parse** the list (text, CSV or Excel), keeping every input field (TPID, website and so on).
3. **Find HQ** city, state and country for anything step 1 didn't settle: prior knowledge first, then web search for ambiguous or lesser-known companies. Note in Notes when the source was the brain.
   - Multiple HQs → the primary or global HQ.
   - Relocated → the current HQ (search if unsure).
   - Subsidiaries → their own HQ unless told otherwise.
   - A website that belongs to a vendor or platform rather than the account → flag it in Notes and resolve the HQ from the name.
4. **Assign** the region from the state, using the profile's map.
5. **In chat, the summary first:** Region · # Accounts · % of Total (1 decimal), omitting zero rows, with a bold TOTAL.
6. **Then the account table:** Account Name, any input fields, HQ City, HQ State, HQ Country, Sales Region. Sort by region, then name. Below it, list Unknown accounts with the reason.
7. **Always build the Excel** (read the xlsx skill first) at `/mnt/user-data/outputs/account_territory_assignment.xlsx`, then present it:
   - **Account Assignments:** all input columns plus HQ City, HQ State, HQ Country, Sales Region, Notes, sorted by region, then name.
   - **Regional Summary:** Region, # Accounts, % of Total, plus a bold TOTAL row.
   - **Formatting (the brand in ORG.md):** bold white header text on the header color (default Knowing Navy `0C193A`), alternate rows light cyan `E6F7FB`, freeze panes at `A2`, column widths = longest content + 4.
8. **Tag the companies.** For each account, find its company object (typed name lookup, confirm by domain). Find or create the tag `Region: <region>` (`brain.py name region-tag region=<region>`), connect `connect_graph_objects(from_object_id=<company>, to_object_id=<tag>, connection_type="tagged_with")`, and disconnect any other `Region:` tag on that company. Don't create companies; list unmatched accounts in the note. This tag is how the play researcher finds the region.
9. **Publish** `Territory Assignment YYYY-MM-DD` (CONTRACT.md), named and linted with `scripts/brain.py`.
