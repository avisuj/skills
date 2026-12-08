# account-territory-assignment-skill — contract

## Interface

| | |
|---|---|
| Trigger | A list of accounts to assign to regions, enrich with HQ, or break down by region |
| Inputs | Pasted text, CSV or Excel |
| Produces | A chat summary, the account table, the Excel workbook |
| Live page | [Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream | Company objects in the graph (HQ location), kept current by the YouSpot agents `crm-updates`, `account-nurturing` and `update-linkedin` (target accounts, company context, contacts, briefings: background, never a cited source; see `youspot/agents/` in the repo); the prior `Territory Assignment` note |
| Downstream | account-play-researcher reads each account's region from its `Region: <region>` tag (primary) or the `Territory Assignment` note (fallback). Keep one `Account — Region (HQ City, ST)` line per account in the note |
| Never | Edit company fields (it only adds `Region:` tags); create a company object for an account it can't match; put input fields such as TPID in the note |

## Storage contract

| Key | Source | Format |
|---|---|---|
| `profile` | `data/profile.md` | text: the region map (region → states) and any team-specific rules |

| Operation | Reads | May write |
|---|---|---|
| `run` | profile | nothing in the store |

## Brain contract

| | |
|---|---|
| Reads | The newest `Territory Assignment` note; company objects for stored HQ locations |
| Publishes | A `Region: <region>` tag on every matched company object (`tagged_with`; remove a stale `Region:` tag when the region changes), then `Territory Assignment YYYY-MM-DD`: the regional summary as lines (`West: 12 (24.0%)`), then one `Account — Region (HQ City, ST)` line per account. Over 80 accounts, list only International, Unknown and changed accounts, and state the total. If an earlier note from today exists, `append` the new accounts instead of replacing it |
| Privacy | Account names, regions and HQ city and state only. No input fields (TPID, owners, revenue) and no contact names. This skill sets these limits; `brain.py lint` shows them before every publish |
