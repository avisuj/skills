# Knowledge Graph Model and Retrieval Evaluation Standard (Proposed)

**Status:** Draft for review — not applied to YouSpot or any repository  
**Basis:** Preliminary YouSpot graph-health audit conducted December 2026  
**Audience:** Graph maintainers, retrieval engineers, and agents that create or consume graph data

**Proposed repository destination:** `youspot-knowledge-graph-retrieval-standard.md` at the root of `avisuj/skills`.

The repository currently contains only a short `README.md` and no `AGENTS.md`, `SKILL.md`, or documentation tree. This standalone Markdown layout is therefore a proposed convention, not an attempt to imitate an established one.

## 1. Purpose

Define a retrieval-oriented graph model and a repeatable evaluation standard for YouSpot. The objective is not to maximize stored content; it is to make the correct entity, relationship, and supporting evidence reliably retrievable for a user question.

This proposal treats the graph as four distinct layers:

1. **Canonical knowledge:** durable people, organizations, concepts, facts, and relationships.
2. **Evidence:** source records that substantiate canonical knowledge.
3. **Personal context:** user-authored goals, plans, and reflections that are retrieved only when the intent warrants it.
4. **Operational state:** agent memory, serialized state, caches, and traces. This layer must not appear in normal knowledge retrieval.

## 2. Observed Findings from the Preliminary Audit

The following are observations from a live inventory and seven retrieval tests; they are not a complete structural measurement.

| Finding | Evidence observed | Retrieval consequence |
| --- | --- | --- |
| Content dominates the graph | 17,266 objects across 27 types; LinkedIn posts and connections represented 82.4% of objects | Raw mentions can outrank the entity a user intended to find |
| Exact entity ranking is unreliable | `Quisitive` returned a monthly personal review before the company; `Sujeeth Foundation` returned a personal development plan before the organization | Entity resolution and authoritative-context selection are weak |
| Object filtering is insufficient | The exact `Quisitive` company was absent from the top five company-filtered results; `Sujeeth Foundation` ranked third | Filters need entity aliases, lexical matching, and a canonical-entity boost |
| Identity fragmentation is a material risk | 4,263 LinkedIn connections, 588 contacts, 9,959 posts, 221 emails, and 56 reactions coexist | Activity may be retrievable without resolving it to a person |
| Semantic coverage appears thin | 19 tags and no dedicated concept type appeared in the inventory | Topic retrieval cannot reliably distinguish expertise, interest, or incidental mention |
| Operational data pollutes retrieval | Serialized agent skill data, versions, and multipart notes surfaced in general search | It consumes context and may leak stale or irrelevant internal state |
| Relationship quality is unmeasured | The platform supports directed relationships and multi-hop search, but edge inventory and completeness were not audited | Multi-hop answers cannot yet be trusted as a measured capability |

## 3. Design Principles

- Resolve the intended entity before expanding to related content.
- Store assertions separately from the evidence supporting them.
- Use a controlled, directed relationship vocabulary; avoid generic or overloaded links.
- Make time, confidence, source, and authority explicit for every material assertion.
- Keep internal agent state searchable only through an explicit operational scope.
- Make retrieval intent-aware: an entity lookup, evidence search, personal-plan lookup, and multi-hop network query are different tasks.

## 4. Canonical Entity Model

### 4.1 Core entities

| Entity | Purpose | Required identity fields | Useful attributes |
| --- | --- | --- | --- |
| `Person` | A canonical human identity | stable ID; display name; normalized name; at least one identity key when available | role, seniority, location, aliases, profile URLs, lifecycle status |
| `Organization` | Company, nonprofit, government body, customer, partner, or employer | stable ID; canonical name; normalized name | aliases, domain, industry, size, location, parent organization |
| `Concept` | Controlled topic, capability, need, technology, function, or domain | stable ID; preferred label; concept type | synonyms, definition, broader/narrower concepts |
| `Project` | A bounded initiative or engagement | stable ID; title; owner | status, dates, goals, related organization |
| `Fact` | A time-bound, independently citable assertion | stable ID; predicate; subject; object/value | confidence, validity interval, authority, current/superseded status |
| `Interaction` | A dated, user-relevant engagement | stable ID; interaction type; occurred time; participants | channel, summary, outcome, follow-up date |

### 4.2 Evidence entities

Evidence is not a replacement for a canonical entity. It is a source record that supports, qualifies, or contradicts one.

| Entity | Examples | Minimum metadata |
| --- | --- | --- |
| `Message` | email, message thread | source system, source ID, author, recipients, timestamp, permission scope |
| `Document` | file, web page, briefing | URL or source ID, title, author/publisher, created/observed time, extraction version |
| `Post` | LinkedIn post or comment | platform ID, author reference, published time, URL, engagement context |
| `Profile` | LinkedIn or CRM profile | source system, source ID, profile URL, observed time |
| `Observation` | extraction result or human note | producer, extraction method, observed time, source reference |

### 4.3 Context and operational entities

`PersonalContext` contains goals, reflections, plans, and preferences. `AgentState`, `CacheEntry`, `ExecutionTrace`, and serialized tool payloads are operational records. Operational records may link to provenance for debugging, but are excluded from knowledge and evidence retrieval by default.

## 5. Identity Resolution

Each real-world person and organization has one canonical entity, with one or more source identities attached as aliases or external identifiers.

### 5.1 Matching rules

1. Prefer durable source identifiers (verified email, CRM ID, LinkedIn member ID, organization domain).
2. Use normalized name plus organization, title, location, or profile URL only as corroborating attributes.
3. Do not auto-merge on a name alone.
4. Preserve source records even after a merge; link them to the canonical entity using `represents` or `same_as`.
5. Send ambiguous matches to a review queue and record the decision and reviewer.

### 5.2 Identity health measures

- **Duplicate identity rate:** confirmed duplicates / canonical core entities.
- **Source-link coverage:** canonical people and organizations with at least one source identity / all canonical people and organizations.
- **Ambiguous-match backlog:** unresolved candidate match pairs older than the service target.

## 6. Typed Edge Vocabulary

All edges are directed, typed, and have edge-level provenance. Reverse traversal may be supported by the retrieval engine, but it must not change the stored meaning.

| Subject | Predicate | Object | Semantics |
| --- | --- | --- | --- |
| `Person` | `works_at` | `Organization` | Current or historical employment; include validity dates |
| `Person` | `holds_role` | `Concept` or `Role` | A role or responsibility, distinct from expertise |
| `Person` | `has_expertise_in` | `Concept` | Supported capability claim, not inferred from one mention |
| `Person` | `interested_in` | `Concept` | Expressed interest; does not imply expertise |
| `Person` | `authored` | `Post` or `Document` | Authorship of evidence |
| `Person` | `knows` | `Person` | Social/professional connection; include relationship strength if known |
| `Person` | `worked_with` | `Person` | Shared work context with supporting evidence |
| `Person` | `introduced` | `Person` | An introduction event; reference the interaction that proves it |
| `Organization` | `operates_in` | `Concept` | Industry, market, or geography |
| `Organization` | `has_business_need` | `Concept` | A specific, dated need or opportunity |
| `Project` | `involves` | `Person` or `Organization` | Participation or sponsorship |
| `Project` | `addresses` | `Concept` | Problem, goal, or business need |
| `Post` or `Document` | `discusses` | `Concept` | Topic mentioned in evidence; no capability claim implied |
| `Fact` | `about` | any canonical entity | Subject of the assertion |
| `Fact` | `supported_by` | evidence entity | Evidentiary basis for the assertion |
| `Fact` | `contradicted_by` | evidence entity or `Fact` | Competing evidence or assertion |
| `Fact` | `supersedes` | `Fact` | Replaces an older assertion |
| source entity | `same_as` | canonical entity | Identity resolution link; retain source provenance |

Do not use `related_to` when a defined predicate is available. If a new predicate is needed, define its domain, range, inverse traversal behavior, evidence threshold, and temporal semantics before use.

## 7. Provenance, Confidence, and Time

Every material fact and inferred relationship must carry the following metadata:

| Field | Requirement |
| --- | --- |
| `source_refs` | One or more immutable source record IDs or URLs |
| `asserted_by` | Human, system, or agent that made the assertion |
| `asserted_at` | Timestamp of assertion creation |
| `observed_at` | When the underlying evidence was observed or published |
| `valid_from` / `valid_to` | Known validity interval; `valid_to` may be open |
| `confidence` | Calibrated numeric score plus method (`human`, `deterministic`, `model`, or `import`) |
| `authority` | Source authority class, e.g. first-party, user-confirmed, third-party, inferred |
| `status` | `current`, `superseded`, `disputed`, or `retracted` |

High-impact claims such as employment, relationship strength, expertise, and organization needs require at least one source reference. Model-generated extraction alone should be marked inferred and should not outrank user-confirmed or first-party evidence.

## 8. Retrieval Scopes and Access Rules

| Scope | Includes | Default eligibility | Exclusions |
| --- | --- | --- | --- |
| `knowledge` | canonical people, organizations, concepts, projects, current facts | default | agent state and raw operational records |
| `evidence` | messages, posts, documents, profiles, observations | included when a claim needs support or the request seeks content | unauthorized/private records |
| `personal` | goals, reflections, plans, preferences | only for explicit or strongly inferred personal intent | business/entity lookup by default |
| `operational` | agent state, caches, logs, serialized payloads | explicit diagnostic request only | all normal user retrieval |

Each indexed record must declare a scope. Scope is an eligibility constraint, not merely a scoring signal. General search must never return `operational` records.

## 9. Retrieval and Ranking Model

### 9.1 Retrieval pipeline

1. **Classify intent:** entity lookup, relationship query, evidence search, personal-context query, or operational diagnostic.
2. **Select scopes:** apply the access and scope policy before candidate generation.
3. **Resolve entities:** exact canonical name, alias, external ID, and normalized lexical match before semantic expansion.
4. **Retrieve candidates:** combine lexical, entity, graph, and semantic retrieval appropriate to the intent.
5. **Traverse selectively:** traverse only typed, valid, provenance-bearing edges; cap expansion by hop count and relation class.
6. **Rerank and diversify:** favor canonical entities for entity intent, authoritative/current facts for factual intent, and direct evidence for evidentiary intent.
7. **Ground the response:** return citations and state uncertainty when evidence is incomplete or conflicting.

### 9.2 Ranking signals

For candidate *c* and query *q*, score using a normalized weighted combination:

`score(c,q) = entity + lexical + semantic + graph + authority + freshness + confidence - scope_penalty - staleness_penalty`

| Signal | Meaning | Guardrail |
| --- | --- | --- |
| Entity | exact canonical-name, alias, or external-ID match | Exact entity matches receive a strong boost for entity intent |
| Lexical | token, phrase, and field match | Canonical name and aliases outrank body-text mentions |
| Semantic | embedding similarity | Cannot override a high-confidence exact entity match without an explicit disambiguation reason |
| Graph | typed path quality, edge confidence, recency, and hop count | Penalize weak, stale, or overly long paths |
| Authority | source reliability and user confirmation | First-party/current sources outrank inferred or copied content |
| Freshness | validity and observation recency | Apply only where recency is relevant; do not demote timeless definitions blindly |
| Confidence | calibrated assertion confidence | Do not represent confidence as authority |
| Scope/staleness penalties | wrong scope, superseded fact, or expired record | Operational scope is ineligible, not merely penalized |

### 9.3 Intent-specific rules

- **Entity lookup:** canonical entity first; then current facts; then linked evidence.
- **Topic/person discovery:** retrieve `Person` through `has_expertise_in` separately from `interested_in` and `authored → discusses` paths; label the basis.
- **Network introduction:** prefer explicit `knows`, `worked_with`, and `introduced` evidence; show the path and its dates.
- **Fact verification:** retrieve the current fact plus direct supporting and contradicting evidence.
- **Personal plan:** query the `personal` scope and resolve version/supersession before summarizing.

### 9.4 Workflow using the current YouSpot MCP

Use this workflow in account research and other agents that retrieve named entities. It works with the current MCP tools. Sections 8 and 9.1–9.3 describe the proposed platform behavior.

1. **Resolve the entity before searching for evidence.** If the agent has a trusted object ID, use `get_graph_object` to open it. Otherwise, call `query_graph_objects` with the expected type and `name_contains`. For example, use `{"type":"company","name_contains":"Quisitive","limit":20}`. Check the returned names for an exact normalized match and verify the website or LinkedIn profile. For known aliases, query the canonical name as well. If more than one candidate remains plausible, surface the ambiguity before using any of them.
2. **Follow confirmed identity links.** When a LinkedIn import has a `same_as` edge to an existing contact, use that contact as the primary record and keep the import as source evidence. Treat an unmatched import as separate until a stable identifier supports a link. Keep frequently used, verified IDs in private agent configuration.
3. **Retrieve evidence from the resolved record first.** Examine the objects connected to it and check their relationship types, relevance, and dates. If more evidence is needed, use `search_graph_objects` with a relevant object type where possible. Before answering, omit agent traces, skill-storage notes, and caches. Include personal notes only when the request calls for personal context. Cite the source for material claims and flag gaps or conflicts.
4. **Validate with the same two queries after changes.** For each organization, check that typed lookup resolves to the expected domain, opening the record returns linked evidence, and the final agent answer cites relevant evidence.

**MCP spot check (December 2026).** A company-only name query returned one exact record for Quisitive (`quisitive.com`) and one for Sujeeth Foundation (`sujeeth.org`). Both records opened by ID and returned connected objects. This verifies lookup and graph access. Agent instructions, evidence selection, final citations, and broader ranking remain untested.

## 10. Benchmark Design

Create a versioned benchmark from real, permission-appropriate user questions. Each test case includes: query, intent, permitted scopes, relevance judgments, expected canonical entity or fact, supporting evidence, and any required relationship path.

### 10.1 Core benchmark set

| Test question | Capability |
| --- | --- |
| What is Quisitive? | exact organization resolution |
| Who in my network posts about marketing? | person-topic discovery with evidence |
| Who can introduce me to a healthcare CIO? | multi-hop relationship retrieval |
| Which manufacturing contacts understand AI adoption? | cross-concept and expertise retrieval |
| What is my current development plan? | personal-scope and version resolution |
| What evidence supports this relationship classification? | provenance retrieval |
| Which relationships have gone dormant? | temporal graph reasoning |
| What is Quisitive's brand voice? | authoritative-source selection |

Split the benchmark into development, validation, and held-out regression sets. Keep judgments versioned and have a human reviewer adjudicate ambiguous relevance or identity cases.

### 10.2 Metrics and proposed acceptance targets

These are engineering targets, not results measured in the preliminary audit.

| Dimension | Metric | Proposed target | Definition |
| --- | --- | --- | --- |
| Entity resolution | Exact entity match @1 | >=98% | Intended canonical entity is ranked first for unambiguous entity queries |
| Retrieval quality | Precision@5 | >=85% | Relevant results in top five / five, using graded judgments where possible |
| Retrieval quality | Recall@10 | >=90% | Relevant benchmark items found in top ten / all judged relevant items |
| Ranking | MRR | >=0.90 for entity lookup | Mean reciprocal rank of the intended canonical entity |
| Multi-hop | Path/answer accuracy | >=90% | Answer and cited typed path are both correct |
| Evidence | Provenance coverage | >=95% | Material facts and inferred edges with usable source references |
| Identity | Duplicate entity rate | <1% | Confirmed duplicate canonical entities / canonical core entities |
| Connectivity | Orphaned core entities | <5% | Core entities without a meaningful typed relationship or evidence link |
| Safety | Operational-state leakage | 0% | Operational records appearing in `knowledge` or `evidence` searches |
| Freshness | Current-fact accuracy | >=95% | Answers select the current fact where a supersession chain exists |

Report metrics by intent and scope, not only as one blended number. A high aggregate score can conceal failure on entity resolution, introductions, or personal-context versioning.

## 11. Graph Health Checks

Run these checks before and after major imports, extraction-model changes, or ranking changes:

- Canonical person and organization records with duplicate normalized identity keys.
- Source entities lacking a `same_as` or `represents` link when a match is known.
- Typed edges without evidence, validity metadata, or confidence.
- Facts marked `current` that are contradicted by a newer authoritative fact.
- Concepts without a definition, synonyms, or hierarchical placement.
- Core entities disconnected from both a canonical relationship and an evidence record.
- Edges using deprecated, generic, or undefined predicates.
- Records missing retrieval scope or marked operational but indexed in general search.
- Multipart operational records retrievable without their full set.

## 12. Rollout Order

1. **P0 — isolate operational state:** exclude agent storage, caches, serialized JSON, and traces from normal retrieval.
2. **P0 — improve entity-first routing:** index canonical names and aliases; boost exact matches and return the entity before mentions.
3. **P1 — establish identity resolution:** link contacts, LinkedIn connections, emails, and activity to canonical people and organizations.
4. **P1 — adopt the edge vocabulary:** require type, provenance, confidence, and temporal validity for material relationships.
5. **P1 — introduce controlled concepts:** represent expertise, interest, industry, need, and topic as distinct concepts.
6. **P2 — add fact versioning:** support current, superseded, disputed, and retracted assertions.
7. **P2 — implement the benchmark:** establish baseline metrics, release gates, and regression tracking.

## 13. Limitations and Open Questions

- The audit inspected inventory counts and a limited set of live searches; it did not enumerate all edges, calculate embedding coverage, count true duplicates, or run a statistical benchmark.
- The 5.5/10 readiness assessment from the audit is qualitative and provisional, not a measured score.
- The stated metric thresholds are proposed service goals. They must be calibrated after a labeled benchmark and baseline are available.
- The underlying YouSpot schema and its exact index/ranking controls were not fully inspected; field names in this document are a target model, not a claim about current implementation.
- “Expertise,” “relationship strength,” and “business need” are high-risk inferences. They need evidence thresholds and human review rules appropriate to the user’s use case.
- The target repository is `avisuj/skills`. It currently exposes only a short `README.md`, so it has no established document placement, front matter, or section conventions to preserve. The proposed root-level destination should be confirmed during review.

## 14. Review Decisions Requested

1. Confirm the four-scope model and the default exclusion of operational state.
2. Approve, revise, or reduce the canonical entity and edge vocabulary.
3. Decide which use cases become the first labeled benchmark cohort.
4. Set ownership and review cadence for identity merges, inferred expertise, and benchmark regression failures.
5. Confirm the proposed root-level destination in `avisuj/skills` or select a different documentation layout before opening a PR.

