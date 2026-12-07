# YouSpot graph: in-system retrieval and maintenance standard

**Status:** Documentation-only proposal for review. It does not modify Brain objects, platform configuration, or agent data.  
**Basis:** December 2026 read-only feasibility review and the existing [Brain audit](youspot-brain-audit-2026-12-06.md).  
**Constraint:** Work within the currently available YouSpot tools and object model. Do not treat this document as a feature request or a platform-change specification.

## Purpose

Improve retrieval, relevance, latency, and reliability by changing how agents use the current graph and by making carefully verified object repairs. The governing principle is:

> Improve agent routing and graph hygiene before proposing graph expansion or platform changes.

## Confirmed in-system approach

| Need | Use the existing system this way |
| --- | --- |
| Named company or contact | Query the expected object type with an exact or normalized name; open the selected object by ID before using it |
| Professional discovery | Use the dedicated LinkedIn person, title, or company search before broad graph search |
| Evidence | Start from the resolved object and follow its connected records; use typed search only to fill an identified evidence gap |
| Relationship question | Use established relationships and bounded path search; cite the returned path and its evidence |
| Topic or concept | Pair a tag with a searchable concept note; use the note for definition, synonyms, boundaries, and context |
| Identity resolution | Preserve source identities, connect verified equivalents with existing `same_as` links, and use preview-and-approval merges only |
| Agent state | Read exact `skill-store/` keys only when the owning workflow requires them; do not treat it as ordinary knowledge |

Do not rely on a general semantic search to resolve a known entity. A typed name lookup, verified ID, or source-specific search is the first step; a broader search is supplementary evidence.

## Existing object model and fields

Use the current object types rather than asking for new schema types:

| Role | Existing objects and fields |
| --- | --- |
| Canonical person or organization | Contact or company; use name, description, summary, topics, key facts, plus headline/industry/website/category where available |
| Source identity and activity | LinkedIn connection and LinkedIn post; retain as source records and link only when identity evidence is sufficient |
| Knowledge and evidence | Note, fact, web link, file, brand kit, project |
| Classification | Tag plus a concept note named `Concept: <label>` |
| Operational state | Existing skill-store notes, agent traces, caches, and run markers; preserve their format and ownership |

Tags classify. Concept notes carry the searchable explanation. A topic mention, an expressed interest, and evidence of expertise are different claims; record only what the existing evidence supports.

## Relationship and merge rules

Use relationship names already established in the graph, including `same_as`, `works_at`, `worked_at`, `worked_with`, `knows`, `about`, `mentions`, `authored`, and `supported_by`. Do not invent a new relationship label merely to make a document complete.

1. Resolve the candidates using durable evidence such as a verified profile, domain, source ID, or corroborating organization and role.
2. For a likely duplicate, inspect connected objects and preserve both source identity and evidence.
3. Use the platform's merge preview and obtain approval before a merge. Never merge from a name alone.
4. For conflicting classifications, preserve the user-confirmed classification and attach or retain the competing evidence for review.
5. Open the resulting canonical record and confirm that expected relationships and evidence remain available.

## Skill-store preservation

The [storage contract](youspot-storage-contract.md) remains authoritative for operational state. In particular:

- Use exact keys or known object IDs; do not infer state from a free-text snippet.
- Preserve existing names, versions, parts, manifests, readers, writers, and compatibility conventions.
- Do not move, merge, delete, or republish skill-store records as part of graph cleanup.
- Keep raw serialized state, caches, traces, maintenance queues, and run markers out of ordinary answers and citations. This is an agent-routing rule, not a claim that the platform index enforces it.

## Specific repair backlog

This backlog is intentionally limited to repairs supported by current fields, connections, and merge behavior. It is a review queue, not authorization to write.

| Priority | Repair | Safe in-system action | Verification |
| --- | --- | --- | --- |
| P0 | Canonical company records with empty descriptions | Draft a concise description from already verified summary, website, topics, and key facts; review before update | Typed name lookup selects the expected company and its linked evidence remains intact |
| P0 | Foundation organization record with an empty description | Add a reviewed organization and program summary using existing verified fields | Object opens by ID, summary is accurate, and existing connections are preserved |
| P0 | Apparent duplicate person/source-identity pair | Review `same_as` evidence and merge preview; preserve the source identity if approved | Canonical record retains relevant connections and source evidence |
| P0 | Conflicting relationship classification | Retain the user classification and document conflicting evidence; do not auto-resolve | Agent response distinguishes confirmed information from conflict |
| P1 | Brand kits without discoverable context or organization connection | Add a reviewed description and connect the kit to the verified organization and guidance already in the graph | Brand query starts at the kit or organization and reaches supporting notes |
| P1 | Fragmented or unconnected tags | Normalize only after reviewing all edges; retain aliases in a concept note and migrate relationships before retiring a tag | Topic query reaches the canonical tag/note and no evidence edge is lost |
| P1 | Under-described contacts and companies | Populate supported summary, topics, headline, key facts, industry, or website from verified evidence | Exact typed lookup and evidence inspection remain unambiguous |
| P2 | High-value posts and links | Classify only evidence that supports a useful relationship or concept; retain author/source links | Retrieval can state whether a result is evidence, interest, or expertise |

The live object IDs, individual names, and merge decisions remain in the private workspace rather than this public repository. No Brain changes are made by this documentation.

## Agent routing playbook

1. Classify the request: named entity, professional discovery, relationship/path, evidence, concept, personal context, or operational diagnosis.
2. Select the least broad existing tool: typed exact lookup for a named object; source-specific search for LinkedIn discovery; path search only after endpoints are resolved.
3. Open the selected object by ID and inspect its summary, fields, and connected evidence.
4. Exclude skill-store state and operational records unless the request explicitly calls for the owning workflow.
5. State the basis of any conclusion: direct field, established relationship, or linked evidence. Mark ambiguity, missing evidence, and conflict.
6. Stop before any write unless a separate request explicitly authorizes the specific update or merge.

This sequence reduces avoidable retries and response size without requiring an index, ranking, schema, or retrieval-engine change.

## Evaluation and latency targets

The following are agent-level targets, not measured product guarantees. Measure them with a versioned set of real, permission-appropriate questions and record the tool route, selected object IDs, evidence, result, calls, and bytes returned.

| Dimension | Target | Measurement |
| --- | --- | --- |
| Exact named entity | >=98% correct at rank 1 | Expected canonical object selected after typed lookup |
| Relevance | Precision@5 >=85%; Recall@10 >=90% | Human-judged results by intent |
| Relationship answer | >=90% correct path/answer pairs | Answer is supported by an existing path and evidence |
| Reliability | >=95% material claims have direct supporting evidence | Sampled answers include usable source objects |
| Operational leakage | 0% in ordinary answers | No skill-store, trace, cache, or run-marker record cited unless explicitly requested |
| Duplicate safety | 0 unapproved merges | Every merge has evidence, preview, and approval |
| Latency proxy | Meet the agent's call and response-size budget | Track calls and bytes per benchmark case; resolve by ID before broad expansion |

Report each metric by intent. Do not convert proposed targets into claims of present performance.

## Limitations

- The feasibility review validates available tool routing and selected object/relationship behaviors; it is not a complete graph census or statistical benchmark.
- Current general search may still return operational records. Agents must apply the exclusion rule themselves.
- Field availability and connection completeness vary by object. Do not infer a missing value.
- This document does not authorize Brain updates, merges, tag retirements, or storage migrations.
