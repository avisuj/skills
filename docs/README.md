# Docs

Start with [getting-started.md](getting-started.md). The rest is reference, for when you or your agent need the detail.

| Doc | Read it when |
|---|---|
| [getting-started.md](getting-started.md) | You're setting the skills up for yourself |
| [STORAGE.md](STORAGE.md) | You want to know how a skill saves and loads its data in YouSpot (records, versions, the run procedure) |
| [BRAIN.md](BRAIN.md) | You want to know which summary notes each skill publishes and how the skills feed each other |
| [dashboards.md](dashboards.md) | You want to rebuild or change a dashboard |
| [../agents/](../agents/) | You want to know what runs automatically in YouSpot |
| [youspot/](youspot/) | You want the design reasoning behind the YouSpot setup |

## youspot/

These are working design documents, written while auditing and tightening the YouSpot setup in December 2026. The skills don't depend on them; STORAGE.md and BRAIN.md are what the skills follow.

| Doc | What it is |
|---|---|
| [brain-audit-2026-12-06.md](youspot/brain-audit-2026-12-06.md) | Findings on retrieval, relevance and speed that motivated the contracts |
| [storage-contract.md](youspot/storage-contract.md) | Proposed version 2 of the storage rules (a draft, not yet applied) |
| [skills-storage-contract.md](youspot/skills-storage-contract.md) | Short rules for keeping skill data out of ordinary answers |
| [knowledge-graph-retrieval-standard.md](youspot/knowledge-graph-retrieval-standard.md) | How agents should find things in the graph and repair it safely |
| [automation-inventory.md](youspot/automation-inventory.md) | The December 2026 schedule review that the [agent pages](../agents/) are built on |
