---
name: "capability-lattice"
description: Build a Capability Lattice for one company, mapping its priorities to Dynamics 365 capabilities and ranked AI scenarios. Publishes the structured lattice to YouSpot. Excel and a summary note are optional.
---

# Capability Lattice

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

One company in: prepare an HTML lattice and an HTML Prioritized Scenarios table, then publish the complete validated structured record to YouSpot. A request to create or run a capability lattice authorizes this scoped store write unless the user restricts writes. A read-only or inspection request does not. Create a summary brain note or four-tab Excel workbook only when requested. Every scenario must trace to a lattice cell and to an initiative the company itself named.

Read `CONTRACT.md`, `references/STORAGE.md`, and `references/WORKBOOK.md` before the first step. Read `references/BRAIN.md` when a summary note is requested. Read the `profile` record and `skill-store/shared/quisitive-plays` at the start of every run.

Read `references/ORG.md` first: it names the company, its verticals, the playbook record and the brand every deliverable uses.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner capability-lattice` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

The profile and shared playbook are required for a complete lattice: if either cannot be read, stop the full workflow and explain the missing dependency. Other unavailable connectors may produce a clearly labeled partial result, without inventing evidence; never call it a completed lattice if required output or evidence is missing.

## Live page

[Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H) is the account skills' live page. When the user asks for it, provide the link. The checked-in page reads summary notes; do not claim the structured record is displayed unless the deployed page's behavior is verified.

## Step 0 — What the brain already knows

- **Account Plays note under 90 days old:** seed Pass 1 with its vertical, revenue, CRM/ERP, problem statement, top plays and sources, and say so. Live research in Pass 2 still verifies every fact you rely on.
- **Prior lattice:** list its top scenarios. After Pass 2, add a "Since last lattice (<date>)" delta: rows and cells that moved, scenarios added or dropped, roadmap items whose status changed.
- **Company object:** their own meeting notes and opportunity briefings are first-party evidence of stated priorities. Cite them as `(internal note, <date>)`; they can support a high cell but never appear in customer-facing deliverables. Contacts already in their graph go first in the contact map.

## Step 1 — Company research (four passes)

1. **Pre-trained knowledge.** Vertical, likely priorities, ERP/CRM, Microsoft footprint. Draft candidate priority areas.
2. **Live web.** At least 8 sources, at least 60% Tier-1 (IR filings, earnings calls, newsroom, homepage, leadership interviews), priorities from the last 18 months. Write 2–3 sentences on what changed from pass 1.
3. **ZoomInfo.** Resolve the company ID with `search_companies` by website (more reliable than name), choosing the entity that matches the HQ found on the web; reuse the ID in Step 5.
   - `enrich_companies` with `requiredFields`: name, description, employeeCount, revenue, primaryIndustry, industries, city, state, website, ticker, parentName, ultimateParentName, employeeCountByDepartment, departmentBudgets, companyFunding, socialMediaUrls.
   - `account_research` with a framed query for ERP, CRM, and Microsoft footprint (enrich_companies has no tech-stack field). Write "Unknown" rather than guess.
   - `enrich_company_signals` with no type filter (intent, news, scoops). When it disagrees with `account_research`, trust the raw signals; the synthesis lags.
4. **Company context.** Reuse public web and ZoomInfo research for profile, funding, competitors and news. Use YouSpot for relevant private company context; use its company-research tool only if it provides needed information unavailable from those sources. Inspect the current tool schema before calling. Hiring by function can come from ZoomInfo signals and the careers page; a hiring push is evidence a function is a live priority, while freezes or layoffs count against.

ZoomInfo and YouSpot are Tier-2: they corroborate, never count toward the Tier-1 share, and never alone justify a high cell. Where sources disagree on a fact, show both values and flag it.

Output this **Company Context Block** before the lattice:

```
Company / Industry / Revenue / Employees / Funding-Ownership
ERP: [system or Unknown — source]   CRM: [system or Unknown — source]
Microsoft Footprint: [confirmed signals]
Active Signals: [ZoomInfo + YouSpot news, or None found]
Hiring Signals: [functions hiring, or Not available]
Top Strategic Priorities: [3 bullets, each with source]
```

## Step 2 — AI at Work Roadmap (required every run)

Never rely on remembered D365 features. The old Release Planner is retired; use the Microsoft Release Communication Server connector, `get_recent_m365_roadmaps`, filtered server-side by product (OData), e.g.:

```
(products/any(p: p eq 'Dynamics 365 Finance') or products/any(p: p eq 'Dynamics 365 Supply Chain Management'))
```

- In-scope products only: Dynamics 365 Contact Center, Customer Service, Sales, Field Service, Finance, Supply Chain Management, Project Operations, Commerce, and Finance and Operations cross-app. Business Central, Power Platform, Copilot Studio, and M365 Copilot are out unless asked.
- Query only the products that match the Step 1 priority areas. Useful filters: `search="agent"` (titles only), `status eq 'Launched'|'Rolling out'|'In development'`, `cloudInstances/any(ci: ci eq 'GCC High')` for regulated customers, GA/Preview dates as `YYYY-MM`. Paginate with `skip` while `hasMore`. Never use Cancelled items.
- For each feature you will cite, call `get_m365_roadmap_by_id` for full text and confirm status, rings, cloud, and dates.
- Fallbacks, in order. Always try the live sources first.
  1. The live RSS feed `https://www.microsoft.com/releasecommunications/api/v2/m365/rss` using an ordinary web reader.
  2. Ordinary web search for the relevant roadmap entries.
  3. **YouSpot snapshot**, only if the public sources are unavailable or insufficient: inspect the latest Microsoft release updates agent trace and memory note, and use its saved file only if readable. Cite the snapshot date and confirm status by ID when possible.
  If nothing usable returns, label each feature "⚠ not verified against live roadmap".

Capture per feature: name, Roadmap ID (link `https://www.microsoft.com/microsoft-365/roadmap?id=<ID>`), product, AI/agent flag, status, release ring, GA and Preview dates, cloud instances. Roadmap dates are month-level estimates; caveat Preview and In-development items in the Technology column.

## Step 3 — Play overlay

Surface a play only when Step 1 evidence shows the pain it addresses; do not force-fit. Tag each with its stage and sequence Land → Prove → Expand; never open with an Expand play. Healthcare Land plays are full implementations; manufacturing Land plays are fixed-scope assessments or rapid deploys. Pricing is deliberately omitted; tell the user to confirm current pricing internally before quoting.

The plays (stage, what it is, fit signal, buyer, Microsoft outcome) are in the shared store record `skill-store/shared/quisitive-plays`, overlay view. Read it in Step 0; it is the only copy, shared with account-play-researcher. Never quote prices from it in a lattice.

## Step 4 — The lattice

**Columns (fixed, never change):** 1 Summarize Context · 2 Draft Content · 3 Role-Based Assist · 4 Operational Insight · 5 Workflow Assist · 6 Data Unify · 7 Process Orchestrate. Technology mapping: columns 1–2 → D365 native Copilot; 3–5 → D365 + Copilot Studio; 6–7 → D365 + Power Platform / Azure AI Foundry.

**Rows:** 6–8 priority areas in 3 groups named in the company's own language (defaults: Growth + Service, Site + Finance, Data + Journeys). Drop any function with no credible signal. Each row has a short name, one quantified KPI/benchmark, a 2–3 line company-specific rationale, cells, and ★ on the 1–2 highest-value cells.

**Cells:** a 1–2 word ALL-CAPS agent name (TRIAGE, RECONCILE, SPEND; never ASSIST, BOT, TOOL) derived from Step 2 features; see `references/d365-roadmap-patterns.md` for ideas. Intensity: **high** = explicit priority + known pain + clear fit; **medium** = adjacent or implied; **low** = plausible but unconfirmed; **none** = blank. Conflicting evidence scores medium. Enrichment signals can lift a cell one level only when paired with a company-disclosed priority, never above medium on their own; a freeze or layoff can lower it one level. Record the signal in the rationale. In the workbook and the stored record, write each cell as `[★ ]LABEL (high|medium|low)` so intensity and the star survive as text; the template colors cells from that text.

Show a Pass 1 markdown lattice (pre-trained) and a Pass 2 markdown lattice (after research) with delta notes.

## Step 5 — Prioritized Scenarios

**Candidate pool.** From the Pass 2 lattice, list 12–20 cells: all ★ cells, then high cells, then medium cells only in high-evidence rows. Show the pool as `★ [Row] × [Column] → LABEL — intensity`.

**Value Score** = Priority Area Strength × 0.40 + Cell Intensity × 0.35 + Roadmap Match × 0.25. Each factor is 3/2/1 (high/medium/low). Roadmap Match: Launched or Rolling out = 3; In development or Preview with a date = 2; general D365 capability with no roadmap entry = 1. Keep the top 10–12. Rank in two tiers: every ★ cell must appear as a scenario and all ★ scenarios rank ahead of all non-★ scenarios (there is no star bonus; the tier is the star's effect). Within each tier order by score; break ties by Roadmap Match, then Priority Area Strength. Roadmap Match also picks the feature but never moves a non-★ cell above a ★ cell. For a ★ cell, choose the roadmap feature that matches the cell's label (e.g. a TRIAGE cell gets a classification/routing feature, not a resolution feature). Impact and Difficulty are informational, not sort keys.

**Table columns:** Scenario # · Lattice Reference (Row × Column) · Company Initiative (company's own words + source, e.g. "Reduce cost-to-serve 15% (FY25 earnings call)") · Persona · Contact Name · Contact Email · LinkedIn · Warm Path (YouSpot) — internal · I want to… (verb-first task) · Technology (product, feature, Roadmap ID, status, GA date; add "(Play name)" when a playbook play applies) · Play · Success is when… (measurable) · # Users Impacted · Business Impact / ROI · Est. Annual $ Impact · Calculation Basis · Impact (H/M/L) · Difficulty (L/M/H).

**Rules.** Remove any scenario that lacks a lattice cell or a named company initiative. No scenario from a "none" cell. Scenarios per group roughly track that group's density of high cells. Scenario #1 is always a ★ cell from the strongest row and maps to a Land or Prove play where evidence supports it.

**Impact:** High = top priority with quantified KPI and exec visibility; Medium = meaningful gain on a lesser priority; Low = narrow or unclear. **Difficulty:** Low = GA out-of-box; Medium = Preview or Copilot Studio agent on Dataverse; High = cross-module, Power Platform layer, or Azure AI Foundry custom model.

### Dollar impact

Pick the model from the row's KPI. Time-based KPI (hours, FTE, cycle time) → time savings. Rate tied to money (denial, conversion, OEE, churn, leakage) → revenue/cost. Unclear → time savings; it is harder to inflate.

- **Time savings:** users × hours saved/week × loaded rate × 48 weeks. Without a time-based KPI, use 2–4 hrs/wk for columns 1–3 and 4–8 for columns 5–6, and say so.
- **Revenue/cost:** narrowly scoped affected base × conservative % (half the disclosed gap, or a documented case-study range). Never use total revenue unless the scenario truly touches all of it.
- **Loaded rates:** use the reference table in this skill's `profile` record and cite it by the name given there. Use a disclosed company figure instead when one exists.
- **Tag every figure:** (Est.) by default; (Modeled — disclosed data) only when base, rate, and % all come from company disclosures.
- Always show the formula with numbers in Calculation Basis, e.g. `42 users × 5 hrs/wk × $60/hr (skilled, reference table) × 48 wks ≈ $605K/yr`. Never invent a company financial figure. Round to $1K under $1M, $10K above.

### Contacts (ZoomInfo)

1. `get_recommended_contacts(ziCompanyId, useCaseType="PROSPECTING", pageSize=100)`.
2. Deduplicate persona titles; match each to the most senior fitting person at HQ.
3. Gaps: `search_contacts` by company ID and title keyword, then a broader title. Still nothing → "—".
4. `enrich_contacts` in batches of 10 with firstName, lastName, jobTitle, email, externalUrls (required for LinkedIn), managementLevel, contactAccuracyScore. Flag low accuracy scores "verify before outreach".

Never invent names, emails, or URLs. One contact may serve several scenarios. Write LinkedIn URLs as plain text, not `=HYPERLINK()`. Run calls in parallel.

### Warm paths (YouSpot)

When a warm-path map is needed, first use one company-scoped connection search and reuse the result across contacts. Only make a targeted follow-up when the company result is incomplete or ambiguous and the detail affects the requested output; avoid duplicate lookups. Inspect the tool schema first. Name and company must both match; otherwise "Possible match — verify". If the result says no LinkedIn data is imported, mark the column "LinkedIn not imported" rather than "no connection". "—" means no known first-degree connection only when the search was sufficient; otherwise say "Not checked". Tell the user to delete this column before sharing with a customer or co-sell partner.

## Step 6 — Outputs

Show in order: Context Block → Pass 1 lattice → roadmap results (by product, with source used) → play overlay → Pass 2 lattice with deltas → candidate pool with scores → contact map → HTML lattice → HTML scenarios table. Include Excel only if requested. Publish and verify the structured store record after validating the scenarios; do not wait for an optional workbook. A failed publication is not completion.

- **Optional brain note:** only when requested, after the structured record is confirmed. `Capability Lattice: <Company> YYYY-MM-DD`, 150–250 words: context in two lines (vertical, revenue, ERP/CRM, Microsoft footprint); top 3 company priorities with sources; top 5 scenarios as `LABEL — play — $ (Est.) — Roadmap ID`; contacts by name and title only; warm paths found; source count and run date; the delta since the last lattice, if one exists. Then connect it to the company as specified in BRAIN.md.
- **Brand:** all deliverables use the brand in `references/ORG.md` (roles and defaults there; layout in the design spec). Never use AI-generated imagery.
- **HTML lattice:** follow `references/html-design-spec.md` exactly.
- **HTML scenarios table:** white background, Knowing Navy `#0C193A` header with white bold text, cream `#EDEADF` banding, bold Scenario #, Century Gothic. Column tints (light tints of brand colors): Company Initiative cream `#F6F4EE`; contacts green `#EEF7E8` small italic; warm path light blue `#E6F7FB` small italic; $ Impact (bold, right-aligned, tag inline) and Calculation Basis new-blue `#E5EFFD`. Impact: New Blue / Signaling Cyan / Leading Light Blue. Difficulty: Low Growth Green, Medium cream, High Reliable Royal. Show the play as a secondary line under Technology.
- **Publish structured record:** after validation, follow `references/WORKBOOK.md` and STORAGE.md. Construct the four sheets as text rows directly from the validated results, run `scripts/lattice_to_record.py`, then use `store.py split` and write and verify the existing `workbook/<slug>` format. A spreadsheet is not needed. Preserve other companies' records, privacy boundaries and revision checks. Do not connect store notes to company objects.
- **Optional Excel** (only when requested; start from `templates/capability-lattice-template.xlsx`, which `scripts/build_template.py` regenerates from this layout; read the xlsx skill first): the ORG.md brand throughout (defaults shown): Century Gothic, Knowing Navy `0C193A` headers with white text. Tab 1 Lattice heat map (high `005DE8`, medium `00B3E2`, low `9EE0EF`, none white, ★, bold group headers). Tab 2 Scenarios with the same columns; tints Company Initiative `F6F4EE`, contacts `EEF7E8`, warm path `E6F7FB`, Play `EDEADF`, $ columns `E5EFFD`. Tab 3 Company Profile (context block as key/value, with an ERP/CRM AI note per group). Tab 4 Source Log (citation, description, URL, date; ZoomInfo and YouSpot calls as rows; roadmap items with `?id=` links; contact accuracy scores).

## Step 7 — Validate and finish

Before publishing, write the four sheets to a JSON file and run `python3 scripts/validate_lattice.py <sheets.json>`; fix every `ERROR` (scenario count, star coverage and ordering, formula arithmetic, dollar tags, source count and Tier-1 share) and re-run until it prints `ok`. It does not replace judgment on evidence quality. Then apply the CONTRACT.md acceptance gate and shared execution ledger. If ZoomInfo account research fails, continue direct enrichment and raw signals, then public research for technology confirmation. If recommended contacts fail or return no results, execute company-ID/title searches, broaden titles, and enrich available matches; use public leadership sources for names and titles if needed, with unverified fields blank. Do not stop after the first error or after generating files. On continuation, update existing artifacts rather than regenerating valid work. Inspect the final HTML and any requested workbook, reconcile scores and formulas, and report only the terminal state justified by the ledger. If a required dependency is genuinely blocked, finish independent work and identify exhausted fallbacks. Honor any user restriction on publication.
