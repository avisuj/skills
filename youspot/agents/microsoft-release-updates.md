# Microsoft release updates

> **Lives in YouSpot only.** Handle `@microsoft-release-updates` · Custom · Daily, 9 AM

**Keeps exactly one current copy of Microsoft's roadmap feed in YouSpot and reports what moved in the product areas you sell.**

## Why it exists

Microsoft's roadmap changes daily, and the dates on it are re-stamped constantly. This agent measures the real change (new, edited, withdrawn) and ties anything relevant to a play you actually run.

## Each run

- Saves today's roadmap feed as `m365-roadmap-rss-YYYY-MM-DD.xml`, confirms the save, then deletes yesterday's copy
- Counts new, edited and withdrawn entries using each entry's creation date, not its modified date
- Lists every entry in the Dynamics 365 areas you care about, each tied to a play

## Data

| | |
|---|---|
| Reads | Microsoft's public roadmap feed and API |
| Writes | One roadmap feed file (always exactly one) |
| Delivers | Run page. Email is off by choice. |

## Rules it has learned

- The file name format is fixed, so the lattice can find the snapshot
- Save first, verify, then delete the old copy
- A frozen build date with a moving entry count is a real finding
- Never present an unchanged feed as news

## How the skills use it

The [capability lattice](../../skills/capability-lattice/) checks every feature it cites against the roadmap. It goes to Microsoft directly first (the roadmap connector, then the live feed). Only if both fail does it fall back to this agent's latest run report, and the saved file if it can be read, citing the snapshot date. The agent has reported that `read_file` won't open the saved `.xml`, so the run report is the dependable part of the fallback. Keep the file name format either way.

## Make your own

Change the product areas and plays to yours. Keep the file name if you use the lattice. See [Building your own](README.md#building-your-own).
