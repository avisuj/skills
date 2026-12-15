---
name: "account-play-researcher"
description: Research a list of two or more companies, classify each by vertical, and score the plays in the shared playbook for each into a Markdown heat map plus a downloadable Excel file. Use whenever the user gives several company names (or homepages) and asks to research, score, classify, prioritize, build a heat map, or identify plays ("research these accounts", "score these companies", "which plays fit these"), or asks for the Account Board. For a deep dive on one company, use capability-lattice instead.
---

# Account Play Researcher

Read `references/EXECUTION.md` before task work. Its source, dependency, credit and authorization rules apply to this operation.

A request to research, score or classify companies authorizes this skill's scoped brain write: one `Account Plays` note per scored account, published after the heat map and Excel are delivered, unless the user restricts writes. Don't stop to ask first. That publish is what puts the account on the Account Board. A read-only or inspection request doesn't authorize it.

Read `CONTRACT.md`, `references/STORAGE.md` and `references/BRAIN.md` before the first step. The plays themselves (what each is, buyer, signals, pricing) live in the shared store record `skill-store/shared/quisitive-plays` (scoring view). Read it at the start of every run; it is the only copy, shared with capability-lattice. If it can't be read, say so and stop, because scoring without the playbook would be invented.

Read `references/ORG.md` first: it names the company, its verticals, the playbook record and the brand every deliverable uses.

Every brain note this skill publishes is named with `python3 scripts/brain.py name <family> …` and must pass `python3 scripts/brain.py lint "<name>" <body_file> --owner account-play-researcher` before it is written (BRAIN.md steps 2–3). Don't publish a note that fails.

## Live page

[Account Board](https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H) shows every company the three account skills have touched (region, latest play scoring, top play, lattice) and the playbook. When the user asks to see, open, pull up or share the account board or past scorings, or asks where it is, give the link and one line on what it shows; don't rebuild it. The page reads the store and brain notes live, so once a run's writes are confirmed it already shows them. After publishing this run's brain notes, add one line: "It's on your Account Board."

## 0. What the brain already holds

Per account, before Pass 1: the company object and its connected notes (opportunity briefings, meeting notes); the newest `Account Plays: <Company>` note; the newest `Capability Lattice: <Company>` note; the account's region from its company object's `Region:` tag (fall back to the newest `Territory Assignment` note that lists it).

A prior `Account Plays` note under 90 days old replaces pre-trained knowledge as that account's Pass 1; label it "from brain note <date>". The Pass 2 delta then reads against it. If a lattice exists, add "lattice <date>" in Top Play(s), and say so if your top play now disagrees with it. Their own meeting notes are first-party evidence of stated priorities: cite them as `[internal note, <date>]`, keep them out of the Excel, and never let them alone carry a 🟩.

## 1. Classify

- **Healthcare:** payers, providers, health systems, RCM, care management, health plans, clinical services.
- **Manufacturing:** discrete or process manufacturing, OEMs, physical-goods supply chains, and life sciences (medtech, pharma, biotech, medical device) unless the majority of revenue comes from care delivery or health plan administration.
- **Other:** everything else. Listed in the classification summary with a note that no rubric applies; not scored.

Ambiguous → the vertical with the majority of revenue or stated strategic focus; note the ambiguity in the problem statement.

## 2. Score

Score every play in the account's vertical from the shared plays record. Each cell: `<🟩|🟨|🟥>[💎] <≤10-word rationale> [S#]`. 🟩 strong · 🟨 mixed, conflicting or early · 🟥 weak or none · 💎 the account's top 1–2 plays · `—` not in the account's vertical. Conflicting evidence → 🟨 with the conflict noted.

A confirmed competitor platform (Salesforce, SAP, NetSuite, Oracle) is itself a signal for takeout and migration plays; cite it there. A play's stated prerequisite (for example, an existing ERP platform) is its strongest qualifier: without it, the play can't score 🟩.

## 3. Research in two passes

**Pass 1 — pre-trained knowledge** (or the brain note, per section 0). Right after the classification summary, output the heat map from prior knowledge only, labeled "⚡ Pass 1: Pre-Trained Knowledge (no live research)". Cite `[prior knowledge]`; where knowledge is thin, 🟨 "insufficient prior knowledge".

**Pass 2 — live research.** Per account: at least 10 sources, at least 70% Tier-1 (homepage, leadership, newsroom, careers, 10-K/10-Q, earnings transcripts), evidence from the last 18 months (bios and platform footprint may be older). Label it "🔍 Pass 2: Live Research", cite `[S#]`, and add 1–2 sentences per account on what changed from Pass 1.
- **Est. Revenue:** public = the latest annual figure from filings; private = a credible reported estimate with `~`; else `Unknown`. Format `$4.2B`, `~$800M`.
- **CRM and ERP platforms:** ZoomInfo first (`enrich_companies` or `account_research`; load with `tool_search` if needed), then job postings, go-live or migration press, and vendor or SI case studies. Format `Salesforce [S4]`; no evidence → `Unknown`.

## 4. Output

Order: classification summary (name → vertical, plus region when a territory note has it) → Pass 1 heat map → Pass 2 heat map with per-account deltas → Excel (Pass 2) → brain notes → offer a lattice for the strongest 💎 account.

Heat map columns: Account · Vertical · Est. Revenue · CRM Platform · ERP Platform · Problem Statement (≤25 words, "Because <root driver>, implying <opportunity>. [S#]") · one column per healthcare play · one column per manufacturing play (in the record's order) · Top Play(s). Group rows under bold **— HEALTHCARE —** and **— MANUFACTURING —** headers. Legend: 🟩 strong • 🟨 mixed • 🟥 weak/none • 💎 top play • — not applicable.

**Excel** (read the xlsx skill first): all heat map columns; rows grouped by vertical with bold group headers; header row in the brand's header color (ORG.md; default `0C193A`) with white text; score cells filled green/yellow/red to match the emoji; `—` cells light gray; Est. Revenue, CRM and ERP as left-aligned plain text.

**Brain notes:** publish one `Account Plays: <Company> YYYY-MM-DD` per scored account (CONTRACT.md), connected to the company object, without asking. The Account Board reads the play-score line (`Denial 🟩💎 · Care Supply 🟨 · …`) to show the top play, so keep 💎 on that line, and it reads each account's region from its `Region:` tag or the newest `Territory Assignment` note. Verify each note after writing (BRAIN.md step 6) and tell the user how many reached the board. Report once for the batch: "Published to your brain: N account notes."
