# Month Record Schema

`data/reviews.json` top level:

| Field | Meaning |
|---|---|
| `schema_version` | 1 |
| `owner`, `last_updated` | Owner name and the date of the last archive change |
| `domains` | `["family","wholeness","sales"]`, the IDP decision hierarchy in order |
| `metric_defs` | Every metric the archive tracks (see below) |
| `months` | One record per month, any order; the artifact sorts them |
| `year_reviews` | Optional. `{year, generated, coverage, one_line, thing_worth_naming, question, source, url}` written in Mode C, or seeded from the user's own blog year-in-review posts (`source` says so) |
| `goals` | The register: `[{id, level (1 north star, 2 goal), area (family, finance, wholeness, sales), rank (1 = first in the hierarchy), title, text, success (the Dec 31 test), deadline, source, kind (aspiration, goal), tests:{outcome, measurable, dated, controllable: true/false/"partly"}, verdict, supports:[{id, text, kind (practice, milestone, rule, decision), target, deadline, source, state (active, done, dropped), verdict}]}]`. See `references/goals.md`. |
| `obituary` | The obituary's metadata: `{title, status:"draft|final", version, started, last_revised, document:"data/obituary.md", note, fill_in:[...], sources:[...], left_out, alternates:[...], revisions:[{date,version,change}]}`. The text is `data/obituary.md`. |
| `idp` | The plan's narrative: `{title, version, written, last_amended, document:"data/idp.md", season, thesis, standing:{as_of, summary, order, not_foreseen}, chapters:[{month, title, body}], amendments:[{date, version, change, reason}], proposed:[...], how_to_amend}`. The plan's full text is `data/idp.md`. |
| `last_audited`, `goals_note` | When the register was last audited, and how it was built. |
| `reading` | Dated Goodreads snapshots: `{profile_url, snapshots:[{date, source, read, to_read, currently_reading, did_not_finish, total, ratings, avg_rating, written_reviews, current_title, current_started, highlights, favorite_genres, favorites, note}], note}`. Books finished in a month = this snapshot's `read` minus the last one's. |
| `annual_metrics` | Optional. `{"2023": {metric_key: number}}` for years with no monthly records; keys must exist in `metric_defs`. Shown in the Year tab and the Decade scorecard. |
| `annual_note` | Optional. How the annual numbers were sourced and any known mismatch. |

## Month record

| Field | Review section it comes from | Notes |
|---|---|---|
| `month` | Period | `YYYY-MM`, unique. |
| `status` | | `full` = a complete review was written. `partial` = reconstructed or thin; narrative may be empty. `metrics_only` = numbers only. |
| `completeness_note` | | One sentence on what this record is based on and what is missing. Required for `partial` and `metrics_only`. |
| `period` | Period | `["2026-09-01","2026-09-30"]` |
| `generated` | | Date the review was written. |
| `sources` | Sources | List of what the review drew on. |
| `one_line` | The Month in One Line | One sentence, no list. `null` if not archived. |
| `moved`, `stalled` | What Moved, What Stalled | Short plain sentences, one idea each. |
| `dominant_pattern` | The Dominant Pattern | One pattern across domains. |
| `energy_map` | Energy Map | `{"generative":[...],"depleted":[...]}` |
| `drift` | Drift Check | `{"family":{"status","note"},"wholeness":{...},"sales":{...}}` |
| `open_questions` | Open Questions | `[{"id":"2026-09-q1","text":"...","status":"open","resolved_in":"2026-10"}]` |
| `thing_worth_naming` | The Thing Worth Naming | One sentence. |
| `question_to_carry` | (retired Oct 10, 2026) | Old records only. Do not write it. |
| `carry_resolution` | (retired Oct 10, 2026) | Old records only. Do not write it. | `{"from":"2026-08","question":"...","status":"resolved|deepened|dropped|unanswered","note":"..."}` set on the month that answers the prior question. |
| `enrichment` | | Findings from connected sources (LinkedIn, CRM, calendar) that changed the read. |
| `project_cards` | Project Summary Cards pasted in | `[{"project","domain","summary"}]` |
| `themes` | | Tags from the vocabulary below. Reuse existing tags before inventing one. |
| `metrics` | Trending | `{metric_key: number}`. Keys must exist in `metric_defs`. |
| `metric_notes` | | `{metric_key: "how it was measured or what to watch"}` |
| `goals_audit` | Goals Audit (B2) | `{audited, status (asked, answered, partial), goals:[{id, status (on_track, behind, stalled, overdue, done, gated, dropped, unknown), evidence}], supports:[{id, status, evidence}], questions:[{id, category (is_it_a_goal, push_harder, new_goals, will_it_get_me_there), q, answer, status}], new_goal_candidates:[...]}`. 4-7 questions, at least one per category. |
| `reading` (per month) | Reading digest (E3, `scripts/reading_digest.py`) | `{finished:[{title,author,date,rating,note}], started:[...], added:{want_to_read,read_undated,source}|null, note}`. Only dated finishes count. |
| `writing` | Blog pull (`scripts/pull_blog.py`, E1) | `[{"date","title","url","note"}]`. Pattern-level notes only. An empty list means no posts that month. |
| `caveats` | | Limits on the data: single device, export date, disconnected sources. |

## Drift statuses

| Status | Use when |
|---|---|
| `honored` | The month showed the plan's non-negotiables for that domain. |
| `mixed` | Some honored, some not. |
| `drifted` | The plan's practices were visibly absent or replaced. |
| `stalled` | The domain's outcomes did not move (used mostly for Sales). |
| `unknown` | The data cannot see this domain. Prefer `unknown` to a guess. |

## Metric definition

`{"key","label","unit","domain","better":"higher|lower|none","fmt":"usd|pct|int|dec1","note","band":[lowKey,highKey],"hidden":true}`

`better` drives green/red coloring. `band` draws a shaded range from two other metric keys (used for the IDP's YTD checkpoint). `hidden` keeps helper metrics out of the pickers.

## Theme vocabulary (extend, don't fork)

The theme vocabulary is the `themes` list in the profile record. Add a new theme there (and say so) rather than inventing a synonym.

## Checklist before building

1. Month key is unique and `YYYY-MM`.
2. Every metric key in the record exists in `metric_defs`.
3. No `question_to_carry` or `carry_resolution` is written. Every question has an answer or `declined`.
4. Family members' health, safety and identity details are not in the record.
5. `python3 scripts/build_artifact.py <skill_dir> <out.html>` passes validation.
