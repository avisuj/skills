# YouSpot Brain Audit: Network, Retrieval, Relevancy, Latency

**Date:** 2026-12-06 (evening, America/Chicago)
**Method:** Read-only pass through the YouSpot MCP: `audit_brain`, `list_graph_objects`, `query_graph_objects` (every `skill-store/` record, both pages), `get_connections_summary`, the full agent list, four `search_graph_objects` probes, two `get_graph_object` reads, and one `find_paths` check. No records were changed.
**Companion document:** [`youspot-storage-contract.md`](youspot-storage-contract.md) sets out the rules this audit motivates.

Latency was not timed. The MCP does not expose wall-clock time, so latency is measured by two proxies: **tool calls needed for a task** and **bytes returned per call**. Responses over roughly 50 KB were spilled to a file by the client instead of reaching the agent's context. That is a practical ceiling.

## 1. Inventory

| Type | Count | Share | Note |
| --- | ---: | ---: | --- |
| `linkedin_post` | 9,959 | 57.2% | 1,569 added in the last 7 days, mostly topic-watch captures. Captures include LinkedIn page chrome ("People also viewed", footer links). |
| `linkedin_connection` | 4,263 | 24.5% | Import rows. Last export 2026-11-27, 0 new connections added. |
| `company` | 718 | 4.1% | 296 (41%) are mention stubs: no website, no description. |
| `note` | 649 | 3.7% | Includes 95 `skill-store/` records, 99 `Imported from … csv · row N` rows, run-log notes and the maintenance queue. |
| `contact` | 630 | 3.6% | 235 (37%) are mention stubs created by page understanding. |
| `agent_trace` | 553 | 3.2% | Machine logs. |
| `email_message` | 221 | 1.3% | |
| `fact` / `web_link` / `briefing` | 87 / 77 / 77 | | Some facts are run logs (8–9K characters). |
| Other 21 types | 152 | | Includes 17 agents, 19 tags, 42 files, 12 `your_day`. |
| **Total** | **17,413** | | 29 types |

`audit_brain` flags 633 machine-log objects (553 traces, 77 briefings, 2 chats, 1 prompt), 235 stub contacts, 296 stub companies, 4 duplicate company pairs (Advocate Health, Tesla, UnitedHealth Group, UnitedHealthcare) and 5 duplicate files.

## 2. Network

| Check | Finding | Effect |
| --- | --- | --- |
| Identity coverage | 4,263 connection rows against 630 contacts; 9 verified `same_as` links so far (7 people, 2 companies) | Most of the network is reachable only through import rows, not through people with edges. |
| Stub nodes | 531 people and companies created from names on saved pages, with no identity key | They inflate counts, compete in name lookups and carry no edges worth following. |
| Duplicates | 4 company pairs flagged. Run notes also record two empty Harris Health System records (`company_j6dn…`, `company_RJ65…`) that split the `works_at` edges for a 47-person cluster. That pair is not in the current audit list, and whether it was merged is unverified. | A cluster can be invisible because its edges are split across twin records. |
| Edge quality | Charles Motley → Jacob Titus resolves in one hop (`colleague_of`). Motley has 8 connected objects; the read returned 7. | Typed edges work where agents wrote them. Edge lists can clip (agents also record a 30-edge clip). |
| `last_touch` | Null for Motley, even though his LinkedIn thread with Avi is recorded in notes | Interaction history held in prose isn't counted as a contact date. Quiet-contact and warm-list logic can't use it. |

## 3. Retrieval and relevancy

| Probe | Result | Verdict |
| --- | --- | --- |
| `search "body fat goal"` | 14 of 15 hits were `skill-store/` raw-JSON notes. The one readable answer (`Fitness Dashboard 2026-12-06`) ranked first. `total_matching` came back as 0 alongside 15 results. | Skill state crowds out published knowledge in semantic search. |
| `search "Quisitive plays"` | `skill-store/shared/quisitive-plays` ranked first, with pricing bands, though the record itself says prices must never reach a lattice | Internal configuration leaks into retrieval that agents with send and draft tools consume. |
| `search "Harris Health"` | The first four hits were an 8.8K-character run-log fact, two `agent_trace` records and a 14K-character run-log note. The company record was not among the 20 returned (of 32 matching). | Operational narrative outranks the entity. |
| `get_graph_object name="Harris Health System"` | Ambiguous: it returned three full records (~30K characters). The company came third, after two notes whose titles contain the name. | Name-based get is slow and imprecise. Use typed lookup, then the object ID. |
| `search "Charles Motley" type=contact` | 2 results; the exact name ranked second, behind Jacob Titus | Even type-filtered person lookup needs an exact-name check before use. |
| Run-log notes | `LinkedIn window …` notes run 11–15.5K characters, and later sections contradict earlier ones (one says an email was sent; a correction below says it wasn't) | Retrieval returns claims that the same record later withdraws. |

Agents already carry exclusion rules for skill-store records, traces and caches. Those rules are written into agent prompts, not into the data, so any new skill or ad-hoc chat search hits the pollution.

## 4. Skill-store (current convention, `ss:1`)

95 notes, about 502,000 characters, all written 2026-12-06 between 00:01 and 02:25 UTC.

| Skill | Records | Characters |
| --- | ---: | ---: |
| health-tracker | 21 | 164,070 |
| month-in-review | 32 | 150,796 |
| goodreads | 22 | 100,148 |
| financial-tracking | 15 | 75,609 |
| shared (quisitive-plays) | 1 | 8,208 |
| weekly-checkin, account-territory-assignment-skill, capability-lattice, account-play-researcher | 1 each | 434–1,565 |

Defects:

1. **Read cost.** `list` and `query` truncate descriptions at 1,500 characters, and 78 of the 95 records are longer, so each needs its own `get_graph_object` call. A full health-tracker load is about 21 calls (one query plus 20 reads). All skills together come to about 80 calls.
2. **Non-independent slices.** `~2` parts are cut mid-string (`weekly-logs~2` begins `luded as late-day.`), so a part can't be parsed alone and a missing part fails silently.
3. **Three part conventions.** `key~2`, `key/01` and `month/2026-11`, plus keys with spaces (`goodreads/audible/1h 38m left/01`).
4. **No integrity data.** There is no checksum, no byte count and no manifest, and `rev` is 1 almost everywhere, so a torn multi-part write can't be detected.
5. **Indexed as knowledge.** The records are `note` objects. They get embedded, and they run through page understanding (`json_data.mentioned_names`), which is how they reach semantic search.
6. **Sensitive classes stored in the clear.** Labs, genetics, finances and a development plan with family details sit in plain text in an index that outreach agents search.

## 5. Latency proxies

| Operation | Calls | Bytes returned | Note |
| --- | ---: | ---: | --- |
| Load one skill's state (health-tracker) | ~21 | ~164 KB | One call per record over 1,500 characters |
| Open a well-connected contact (Motley) | 1 | 58.6 KB | ~51K of it is inlined neighbor descriptions. Spilled to a file. |
| Name-based get (Harris Health System) | 1 | ~30 KB | Ambiguous; three full bodies |
| Read the maintenance queue | 1 | 15 KB | Append-only, growing. Agents have 4–8 call budgets and must read it whole. |
| List 50 skill-store records | 1 | 95–101 KB | Spilled to a file |

## 6. Scorecard (baseline for the contract's acceptance checks)

| Dimension | Baseline | Grade |
| --- | --- | --- |
| Network: identity coverage | 630 contacts / 4,263 connections; 9 `same_as` links; 531 stubs | Weak |
| Network: edge typing | Typed edges exist (`colleague_of`, `works_at`, `same_as`, `published_by`); `last_touch` not populated from LinkedIn threads | Fair |
| Retrieval: entity-first lookup | Exact entity ranked 1st in 0 of 3 name probes (Harris Health, Motley, name-based get) | Weak |
| Relevancy: operational leakage | 14/15 (body fat), 3/4 top hits (Harris Health) were operational or skill state | Failing |
| Relevancy: freshness and contradictions | Run logs carry self-contradicting, superseded claims | Weak |
| Latency: skill check-in | ~21 calls and ~164 KB for one skill | Failing against a 5-call target |
| Latency: entity open | 58.6 KB for one contact | Over the ~50 KB spill line |

## 7. Owner decisions surfaced (not acted on)

- Delete the 633 machine-log objects and the 531 stub contacts and companies the audit card lists, or keep them collapsed. Deleting is record-by-record and outside the unattended maintenance agents.
- Merge the 4 flagged company pairs, and confirm the Harris Health twin.
- Set a retention rule for third-party `linkedin_post` captures (1,569 in a week).
- Decide whether health, genetics and finance state should live in YouSpot at all, or only in the skills' own files with a published summary in YouSpot.

## Cleanup status (2026-12-06, end of day)

Deletes use `delete_selected_graph_objects`, which is soft and reversible with `restore_graph_objects`.

| Item | Result |
| --- | --- |
| Agent traces (553) and briefings (77) | Deleted |
| Stub contacts | 246 deleted |
| Stub companies (no description, no URL) | 326 deleted |
| Duplicate company pairs | 4 merged |
| Third-party `linkedin_post` older than 30 days | About 437 of roughly 4,900 deleted; about 4,500 remain |
| 5 duplicate files | Not done |
| 2 chat objects and 1 prompt object | Not done. The chats hold GTM briefings with artifacts. |

How to finish the LinkedIn sweep: query `linkedin_post` with `created_before_days=30` in pages of 50, skip posts whose URL contains `linkedin.com/posts/avisuj` or whose name starts with "Avi Sujeeth", and delete the rest in batches of 200. Topic-watch posts carry no distinct `source` value, so the filter is "not authored by Avi". Posts linked as evidence to a person, company or published record should be kept, but this sweep did not check for links. Doing about 4,500 posts through chat takes dozens of rounds, so a scheduled maintenance agent should run the sweep from the §7.2 retention rule.
