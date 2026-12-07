# account-territory-assignment-skill — contract

## Interface

| | |
|---|---|
| Trigger | A list of accounts to assign to regions, enrich with HQ, or break down by region |
| Inputs | Pasted text, CSV or Excel |
| Produces | A chat summary, the account table, the Excel workbook |
| Live page | [Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream | His graph's company objects (HQ location); the prior `Territory Assignment` note |
| Downstream | account-play-researcher reads the region from the note. Keep one `Account — Region` line per account so it can be found by name |
| Never | Write regions onto company records without being asked; put input fields such as TPID in the note |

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
| Publishes | `Territory Assignment YYYY-MM-DD`: the regional summary as lines (`West: 12 (24.0%)`), then one `Account — Region (HQ City, ST)` line per account. Over 80 accounts, list only International, Unknown and changed accounts, and state the total. If an earlier note from today exists, `append` the new accounts instead of replacing it |
