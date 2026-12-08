# YouSpot Storage Contract

> **Not binding.** The skills follow [`../protocols/STORAGE.md`](../protocols/STORAGE.md) and [`../protocols/BRAIN.md`](../protocols/BRAIN.md), enforced by `tools/store.py`, `tools/brain.py` and [`registry.json`](../protocols/registry.json). This document is a proposal for a version 2 storage format (`ss:2`) that was never adopted; the store is on version 1. Anything in it that should become a rule moves into the protocols first.

**Version:** 2 (`ss:2`). It supersedes the unwritten `ss:1` convention that the skill-store migration used on 2026-12-06.
**Status:** Draft for review. Nothing in YouSpot has been changed to match it yet.
**Applies to:** every custom skill and every YouSpot agent that reads from or writes to Avi's YouSpot Brain.
**Evidence:** [`brain-audit-2026-12-06.md`](brain-audit-2026-12-06.md). Section references below, such as "Audit §3", point there.
**Related:** [`knowledge-graph-retrieval-standard.md`](knowledge-graph-retrieval-standard.md) (target graph model) and [`automation-inventory.md`](automation-inventory.md) (agents and schedules).

The key words MUST, MUST NOT, SHOULD and MAY are used in the RFC 2119 sense.

---

## 1. What this contract is for

Avi wants each skill to check the Brain when it starts and publish to it when it finishes, with tight hand-offs between skills. The audit found three things working against that:

1. **Skill state is stored as knowledge.** 95 raw-JSON `note` records are embedded and indexed like anything Avi knows, and they win semantic search (Audit §3, §4).
2. **Operational narrative outranks entities.** Run logs, traces and 15K-character window notes come before the company or person a question is about (Audit §3).
3. **Reads are expensive.** Loading one skill's state takes about 21 calls, and opening one well-connected contact returns 58 KB (Audit §5).

The contract fixes this by giving every record exactly one **layer**, a **name shape** that identifies the layer, a **size cap**, and a **read path** with a call budget.

## 2. Layers

Every object a skill or agent writes MUST belong to exactly one layer.

| Layer | What it holds | Allowed types | Name shape | Visible to general retrieval? |
| --- | --- | --- | --- | --- |
| **K: Knowledge** | People, organizations, projects, dated facts, typed edges | `contact`, `company`, `project`, `group`, `fact`, `event`, edges | Natural name (`Harris Health System`) | Yes, ranked first |
| **E: Evidence** | Source captures that support knowledge | `web_link`, `file`, `email_message`, `linkedin_*`, `tweet`, `interaction` | Source title | Yes, after the resolved entity |
| **P: Published** | Human-readable output a skill or agent produces for Avi | `note`, `fact` | `<Subject> · <kind> · <YYYY-MM-DD>` | Yes. Personal-scope records only on personal intent (§6.3). |
| **S: Skill state** | A skill's private working data | `note` (v2 parts and manifest), `file` (preferred, §5.4) | `skill-store/<skill>/<key>` | **No** |
| **O: Operational** | Queues, run markers, traces, briefings, imports | `agent_trace`, `briefing`, `prompt`, `chat`, `import_run`, `agent`, `note`/`fact` for queues and markers | `ops/<owner>/<key>`, or a system name | **No** |

Rules:

- A record MUST NOT mix layers. A contact description holds facts about the person, not the run that found them. Narrative goes to the run page (O). The durable finding goes onto the entity as a dated line (K).
- Readers MUST exclude S and O from any answer, draft or evidence set unless the task is explicitly operational (maintenance, debugging) or the skill is reading its **own** state.
- Writers SHOULD NOT create new O records as `note` or `fact` except a queue or run marker under §7. Existing run-log notes (`LinkedIn window …`) are legacy (§9).

## 3. The skill lifecycle: check in, work, publish

Every skill run follows three steps. The call budgets are targets the skill SHOULD meet and MUST report when it misses them.

### 3.1 Check in (read). Budget: 1 + one call per payload read

1. Read the skill's manifest with `query_graph_objects {type:"note", name_contains:"skill-store/<skill>/_manifest", limit:1}`. The manifest is capped at 1,400 characters (§5.2), so the list call returns it whole.
2. From the manifest, read only the keys this run needs, **by object ID** (`read_file` or `get_graph_object`). Never page through `name_contains:"skill-store/<skill>/"` to reassemble data.
3. Verify each payload against the manifest's `sha` (§5.3). On a mismatch, stop and report. Never run on a partial or torn read.
4. Read declared inputs from other skills (§8) the same way, through **their** manifests.
5. Read the skill's own last published record (P) by the ID kept in the manifest's `pub` map. That gives the run continuity without searching.

A skill MUST NOT use `search_graph_objects` to find its own state.

### 3.2 Work

Do the work locally. Business-evidence lookups follow §6.

### 3.3 Publish (write), in this order

1. **State payloads (S):** write new parts or files for every changed key (§5).
2. **Manifest (S):** write it last. The manifest write is the commit point. Readers trust only what the manifest lists, so a run that dies midway leaves the previous revision intact.
3. **Published record (P):** create or update the human-readable output (§6.2) and connect it to its subject entities.
4. **Knowledge updates (K):** dated lines on entities and typed edges (§7.1), only where the run established something new and evidenced.
5. **Clean up superseded state:** delete only this skill's own superseded S objects, and only after the new manifest has been read back. Never delete another skill's records, and never delete K, E or P records.

## 4. Naming

- `<skill>` MUST equal the skill's folder or `name:` slug (`health-tracker`, `month-in-review`). Shared records use the skill name `shared`.
- `<key>` segments MUST match `[a-z0-9][a-z0-9-]*`, joined by `/`. No spaces, capitals or punctuation. `goodreads/audible/1h 38m left/01` becomes `goodreads/audible/in-progress`.
- Dates in keys MUST be `YYYY-MM` or `YYYY-MM-DD` (`month-in-review/month/2026-11`).
- Parts MUST be suffixed `#NN` (`skill-store/health-tracker/weekly-logs#01`). The `ss:1` suffixes `~2` and `/01` are retired.
- Reserved keys: `_manifest` (one per skill), `profile` (the skill's private settings and tone).

## 5. Skill-state format (layer S)

### 5.1 Envelope (`ss:2`)

Every part or file is one JSON object:

```json
{"ss":2,"skill":"health-tracker","key":"weekly-logs","rev":7,
 "updated":"2026-12-06T20:41:00-06:00","cls":"private",
 "file":"data/fitness.json","path":"weekly_logs","fmt":"json",
 "enc":"gz+b64","part":1,"parts":3,"data":"H4sIAAAAA…"}
```

| Field | Required | Meaning |
| --- | --- | --- |
| `ss` | yes | Contract version, `2` |
| `skill`, `key` | yes | Must match the record name |
| `rev` | yes | Integer. Increments on every write of this key. |
| `updated` | yes | ISO 8601 with offset (not date-only, as in `ss:1`) |
| `cls` | yes | `private` (health, finance, family, personal plans), `internal` (business configuration such as pricing) or `shareable` |
| `file`, `path` | yes | Where the data lives in the skill's own files, so the skill can rehydrate them |
| `fmt` | yes | `json`, `csv`, `md` or `text`: the format of the decoded payload |
| `enc` | yes | `gz+b64` (default) or `none` |
| `part`, `parts` | if split | 1-based index and total |
| `data` | yes | The payload, encoded per `enc` |

### 5.2 Manifest

One manifest per skill, at `skill-store/<skill>/_manifest`, at most 1,400 characters, `enc:"none"`:

```json
{"ss":2,"skill":"health-tracker","rev":31,"updated":"2026-12-06T20:41:00-06:00",
 "keys":{"weekly-logs":{"rev":7,"sha":"9f2c…","bytes":10765,"store":"note","ids":["note_…","note_…"]},
         "labs":{"rev":2,"sha":"41ab…","bytes":9519,"store":"file","ids":["file_…"]}},
 "pub":{"dashboard":"note_<object-id>"},
 "readers":["month-in-review","weekly-checkin"]}
```

- `sha` is the first 16 hex characters of SHA-256 over the **decoded, joined** payload. `bytes` is its length.
- `pub` maps each published output to its stable object ID (§6.2).
- `readers` lists the skills allowed to read this skill's state (§8).
- If the manifest would exceed 1,400 characters, move rarely used keys into `skill-store/<skill>/_manifest#02` and keep the hot keys in the first part.

### 5.3 Encoding, splitting and integrity

- **Encode by default.** Payloads MUST be gzip-compressed and Base64-encoded (`enc:"gz+b64"`) when `cls` is `private` or `internal`, and SHOULD be for `shareable`. This does two jobs:
  - It keeps raw health, finance and pricing text out of the embedding index and out of page understanding (`mentioned_names`), which is how `ss:1` state reached semantic search (Audit §3).
  - It cuts size. Samples of the current `ss:1` text compressed about 2.5× after Base64. Expect 164 KB of health-tracker state to drop to about 65 KB.
- **This is not encryption.** YouSpot can still read the data. Keeping sensitive state in YouSpot at all is an owner decision (§10).
- **Split independently.** Split the *encoded* string into parts of at most 10,000 characters. Rejoin parts in order, then decode once. A reader MUST check that it has `parts` parts and that the `sha` matches before using any of them.
- `enc:"none"` is allowed only for `shareable` payloads under 1,400 characters, and for manifests.

### 5.4 Storage medium

- **Notes only.** A test showed that file storage does not work for this purpose, so skill state is never saved as a file. Parts are notes as in §5.3, each read with one `get_graph_object` by ID, and the manifest is a note so the one-call check-in in §3.1 works.
- Personal and sensitive state (health, finance, family) stays in YouSpot. It is `enc:"gz+b64"` encoded, marked `private`, and excluded from retrieval by §6.3. It is not published elsewhere.

### 5.5 Size budget per skill

| Measure | Target | Today (`ss:1`) |
| --- | --- | --- |
| Check-in calls (manifest plus needed keys) | ≤ 5 | ~21 (health-tracker) |
| Bytes read at check-in | ≤ 60 KB | ~164 KB |
| Largest single response | ≤ 30 KB | 101 KB (listing 50 skill-store notes) |

## 6. Retrieval contract (how skills and agents read the Brain)

### 6.1 Entity first

1. **Have an ID?** Open it with `get_graph_object {object_id}`. Never call `get_graph_object {name}`: it is ambiguous and returns full bodies (30 KB for "Harris Health System").
2. **No ID:** run `query_graph_objects {type, name_contains}`, check for an exact normalized-name match, then verify one identity key (domain, LinkedIn `/in/` slug or email). If the match is ambiguous, say so and don't pick.
3. Follow `same_as` to the canonical record. Treat import rows as evidence.
4. Only then search for evidence, with `search_graph_objects` **always type-filtered** where possible.
5. Store IDs you have verified in the skill's `profile` key, so the next run skips steps 2 and 3.

### 6.2 Published records (layer P)

- **Name:** `<Subject> · <kind> · <YYYY-MM-DD>`, for example `Fitness · dashboard · 2026-12-06` or `November 2026 · month in review · 2026-12-01`.
- **First line of the description:** `scope: <business|personal> | skill: <skill> | as of <YYYY-MM-DD> | rev <n>`. This line appears in every list, search and query result, so any reader can filter on it without another call.
- **Body:** plain prose or Markdown, at most 2,500 characters, with no raw JSON. Put the answer first.
- **Last line:** `Source: skill-store/<skill>/<key> rev <n>`.
- **Edges:** MUST connect with `about` or `relevant_to` to each subject entity (a company, person or project), and to the tag `scope:personal` when the scope is personal.
- **Rolling, not piling up.** Each `(skill, subject, kind)` has one current record, with its ID kept in the manifest `pub` map. A rolling output such as a dashboard is updated in place with `set_graph_object_fields`, and its date in the name moves forward. A periodic output such as a month in review or an Examen gets a new record each period, connected `supersedes` to the previous one.
- **Contradictions:** when a later finding contradicts an earlier line, replace the line or start the record with `CORRECTED <date>:`. Never append a contradiction below the claim it withdraws (Audit §3, run-log notes).

### 6.3 Exclusion filter (MUST apply before using any result as evidence)

Drop a result if any of these holds:

- Its name starts with `skill-store/` or `ops/`, or is `Brain maintenance queue`.
- Its name starts with `Imported from ` (import rows).
- Its type is `agent_trace`, `briefing`, `prompt`, `chat`, `import_run` or `agent`.
- Its description starts with `scope: personal` and the task is not about Avi's own life.
- It is a `linkedin_post` not authored by Avi, unless the task is topic listening.
- Its description starts with an operational marker (`OPERATIONAL CONTROL RECORD`, `WINDOW:`, `Run 20`).

The filter exists because the platform does not yet do it (retrieval standard §12, P0). Remove it from skills once YouSpot excludes these records natively.

### 6.4 Response-size discipline

- Use `get_graph_object` only when you need edges. It inlines neighbor descriptions (51 KB of them for Charles Motley). For a record's own text, `query_graph_objects {name_contains, type, limit:1}` is cheaper when the text fits in 1,500 characters.
- Use `limit` no higher than the task needs. 50 skill-store notes came to 95–101 KB.
- Anything over about 50 KB is spilled to a file and lost to the agent's context. Treat that as a failure, not a slow path.

## 7. Writing knowledge (layers K and E) and operational records (layer O)

### 7.1 Entities and edges

- **Identity keys:** LinkedIn `/in/<slug>` (lowercase, no query string), work email, organization domain. Search by key before creating anything.
- **No stubs.** A name mentioned on a page stays in that page's `mentioned_names`. Create a `contact` or `company` only when you have an identity key **and** a reason to write an edge to it. (Audit §2: 531 stubs today.)
- **Duplicates:** link `same_as` from the duplicate or import to the canonical record. Never merge or delete unattended.
- **Edge vocabulary:** `works_at` (dated), `worked_at`, `colleague_of`, `reports_to`, `knows`, `introduced`, `same_as`, `about`, `relevant_to`, `part_of`, `published_by`, `quantifies`, `supersedes`. Anything else needs adding to this list first.
- **Interactions:** record a real touch with `record_interaction`, so `last_touch` works. Prose like "messaged 30 Sep" in a description doesn't count (Audit §2, Motley).
- **Description caps:** contacts at most 3,000 characters and companies at most 4,000. Longer analysis goes in a `P` briefing note connected `about` the entity. The cap keeps an entity open under 30 KB.
- **Dated lines:** additions use `append`, one line each: `YYYY-MM-DD · <skill or agent> · <fact> · <source>`.

### 7.2 Operational records

- **Queues:** `ops/<owner>/queue`, at most 8,000 characters, holding open items only. When an item is verified or skipped, move it to `ops/<owner>/queue-archive/YYYY-MM` in the same run. Today's queue note is 15K characters and append-only, against agent budgets of 4–8 calls.
- **Run markers:** one `ops/<agent>/marker` per agent, at most 1,500 characters. It holds the latest state, overwritten each run, not a history.
- **Run narrative:** belongs on the agent's run page (`agent_trace`), never in a `note` or `fact`.
- **Descriptions:** every O record starts with `scope: operational`.
- **Retention, third-party LinkedIn posts:** `linkedin_post` captures not authored by Avi (topic-watch captures) are kept 30 days from `created_at`, then deleted. Exceptions: a post connected as evidence to a person, company or published record is kept, and Avi's own posts are never deleted. Deletes use the soft `delete_selected_graph_objects` so they can be restored.

## 8. Hand-offs between skills

A skill MAY read another skill's state only if it appears in that skill's manifest `readers` list. Anything else goes through the other skill's **published** records or a `shared/` key.

| Producer | Key or output | Consumers | Notes |
| --- | --- | --- | --- |
| `shared` | `quisitive-plays` (`cls:internal`) | account-play-researcher (scoring view, with pricing), capability-lattice (overlay view, never quote pricing) | Single maintainer. Both views updated together. |
| month-in-review | `idp-doc`, `goals/*`, `metric-defs` (`cls:private`) | weekly-checkin | The Integrated Development Plan lives here. Weekly-checkin reads it, never writes it. |
| month-in-review | P: `<Month> · month in review` | weekly-checkin, Avi | Periodic, `supersedes` chain |
| weekly-checkin | P: `Week of <date> · examen` | month-in-review | Periodic. Month-in-review reads the month's Examens through the `supersedes` chain. |
| goodreads | P: Read and Currently Reading summary | month-in-review | State keys (`library/*`, `audible/*`) stay private to goodreads. |
| health-tracker | P: `Fitness · dashboard`; `goals` summary | month-in-review (mobility goal) | Labs and genetics never leave S. |
| financial-tracking | P: `Wealth Ledger · summary` | month-in-review (finances goal) | Balances and account details never leave S. |
| account-territory-assignment-skill | `profile` region map | account-play-researcher, capability-lattice | Candidate to move to `shared/region-map` |

Every hand-off writes its output **before** the consumer's next scheduled run, and the consumer checks the producer's `rev` and `as of` date. If the input is stale, the consumer says so instead of using it silently.

## 9. Migrating from `ss:1`

1. **Readers first.** Teach every skill to read both `ss:1` and `ss:2`, preferring the manifest when one exists.
2. **One skill at a time,** smallest first: account-play-researcher, capability-lattice, account-territory-assignment-skill, weekly-checkin, goodreads, financial-tracking, month-in-review, health-tracker. For each: write the `ss:2` parts, write the manifest, read back and verify `sha`, then delete that skill's `ss:1` notes.
3. **Published records:** rename and retag the existing readable outputs (for example `Fitness Dashboard 2026-12-06`) to the §6.2 shape, and record their IDs in `pub`.
4. **Operational:** cap and rotate the maintenance queue. Fold run-log notes into run pages going forward; leave old ones until the owner rules on deletion.
5. **Agent prompts:** replace the per-agent exclusion sentences with a pointer to §6.3.

## 10. Acceptance checks

Re-run the audit after each migration step. The contract is met when:

| Check | Target | Baseline (2026-12-06) |
| --- | --- | --- |
| `search "body fat goal"`: S/O records in the top 10 | 0 | 9 of top 10 |
| `search "Harris Health"`: company record rank | 1 | Not in top 20 |
| `search "Quisitive plays"`: pricing text in any result | none | Ranked 1st, with pricing |
| health-tracker check-in calls / bytes | ≤ 5 / ≤ 60 KB | ~21 / ~164 KB |
| Largest `get_graph_object` on a target-account contact | ≤ 30 KB | 58.6 KB |
| `skill-store/` records without `ss:2` | 0 | 95 |
| Contacts and companies with no identity key, created after adoption | 0 | n/a |
| Maintenance queue size | ≤ 8,000 characters | 15,053 |

## 11. Decisions made (2026-12-06)

1. Skill state is stored as notes only. File storage failed in an earlier test.
2. Personal information stays in YouSpot, encoded and excluded from retrieval.
3. Audit deletion candidates are deleted (soft delete, restorable):
   - 553 agent traces and 77 briefings.
   - 246 stub contacts and 326 stub companies (no description, no URL).
   - 4 duplicate company pairs merged.
   - About 437 third-party LinkedIn posts older than 30 days. About 4,500 older captures remain and are removed by the retention rule in §7.2. The sweep is not finished.
   - Not yet done: 5 duplicate files, and the 2 chat objects and 1 prompt object (the chats hold GTM briefings, so check them before deleting).
4. Third-party topic-watch LinkedIn posts are kept 30 days (§7.2).
