# YouSpot automation inventory and operating guide

> The current, per-agent description of each automation is in [../agents/](../agents/). This file is the December 2026 review behind it. Foundation agents are out of scope for this repo.

This guide documents a December 2026 review of a personal YouSpot workspace. Times are Central. The [knowledge graph and retrieval standard](knowledge-graph-retrieval-standard.md) defines the evidence and identity rules. This guide records which automation owns each job.

## Active automations

| Automation | Cadence | Responsibility |
| --- | --- | --- |
| Account nurturing | Daily, 7 AM | Sweep recent target-account signals, verify the strongest leads, and report up to three priorities with coverage gaps. |
| Network updates | Tuesday, 7 AM | Report verified job moves affecting people at live target accounts. Record quiet weeks on the run page. |
| Weekly warm list | Monday, 7 AM | Suggest up to three timely, non-sales reconnects with eligible existing contacts. Draft suggested messages for review. |
| CRM updates | Monday, 9 AM | Reconcile target accounts and CRM records against current authorized captures. Write results to the run page. |
| Brain maintenance planner | Monday, 10 AM | Scan one bounded page after the scheduled CRM update and queue sourced candidates. |
| Brain batch enrichment | Tuesday, 10 AM | Submit one batch of up to 20 eligible records from the queue. |
| Brain Connections | Wednesday, 10 AM | Check up to two queued pairs and create missing, evidence-backed links. |
| Brain maintenance review | Friday, 10 AM | Verify a sample of outcomes and deliver the single weekly maintenance report. |
| Update Linkedin | Daily, 7 AM | Process new LinkedIn captures, link engagement to verified identities, and record useful briefings. Write results to the run page. |
| LinkedIn posts: your topic | Daily, 8 AM | Surface noteworthy posts on commercial and technical topics. |
| HR Partner Post Alerts | Friday, 7 AM | Watch first-party HR vendor posts for developments relevant to healthcare workforce leaders. Email only qualifying findings. |
| Microsoft release updates | Daily, 9 AM | Record meaningful changes in the Microsoft roadmap feed. |
| New posts on blog.avisuj.com | When the site changes | Capture new posts in the Brain and report a short summary. |
| Your day | Weekdays, from 7 AM | Surface priorities and follow-ups that need the user's attention. |

## Recovery outside YouSpot

A separate Dot automation checks Weekly warm list, CRM updates, and Brain maintenance planner after their Monday schedules and follows up on later recovery results or fresh CRM captures. See the [run recovery guide](../agents/run-recovery.md) for the one-retry limit, checkpoint rules, and verification steps. It is not a YouSpot worker or a replacement for a normal run.

## Simplifications applied

- **Network updates** now reports job moves only. Account nurturing owns account news, and Weekly warm list owns warm reconnect suggestions. The network report uses the last eight days of job-change evidence and suppresses items it has already reported.
- **HR Partner Post Alerts** moved from daily to Friday morning. The existing relevance threshold and delivery condition still apply. This removes six scheduled checks in a typical seven-day week and trades same-day coverage for a weekly review.
- **Brain maintenance** now uses four short, staggered jobs and one shared queue. CRM updates still starts Monday at 9 AM. The planner starts an hour later and checks source freshness independently of the clock.
- **Update Linkedin** now checks for an exact profile match before creating a contact. It reuses a verified CRM identity, preserves the import, and adds a missing `same_as` link when supported. Ambiguous identities go to review.

Daily brief was already paused. How We Feel Check-In was a one-time run. Setup templates and automations waiting for a connection are outside the active inventory.

## Weekly Brain maintenance

The private **Brain maintenance queue** is operational state. It records the scan cursor, exact object IDs, evidence, status, and next action. Each worker resumes from the queue and appends outcomes. Business research should exclude the queue, skill-storage notes, caches, and agent traces as evidence.

| Job | Operating limit | Evidence and outcome |
| --- | --- | --- |
| Planner | Up to seven tool calls and one page of up to 25 records | Resume the cursor and check eligible company, contact, or public web-link records. Queue up to 20 enrichment IDs and up to three typed-link or duplicate candidates. Reuse existing pending work. |
| Batch enrichment | Up to four calls and one batch of up to 20 IDs | Require a verified public source and a recorded missing field. Skip ineligible and previously submitted records. Record the requested IDs and aggregate result. Submission does not verify a field change. |
| Brain Connections | Up to eight calls and two queued pairs | Verify exact IDs, relationship direction, source, and existing edges. Create only missing links and reserve a call to append outcomes. Stop discovery when the queue is empty. |
| Review | Up to eight calls, including up to five targeted object checks | Report attempted and verified work, remaining queue, skipped cases, the next cursor, and the observed account-wide credit change when both balances are available. |

### Unattended duplicate handling

When stable public evidence confirms two records represent the same entity, add `same_as` from the duplicate to the canonical record. Prefer the record with stronger verified identity and fuller evidence, and preserve both source records and connections. Agents that follow this workflow should resolve the link and use the canonical record once in their answer. Skip ambiguous matches and record why. Friday's report is informational and does not ask for approvals.

Physical merges and deletions use separate, record-specific YouSpot actions and are outside the scheduled cycle. Links can consolidate retrieval for agents that follow them. General search can still show both records.

### Credit controls

Planning, enrichment, and linking runs use no notifications. Friday is the only scheduled maintenance notification. Workers avoid duplicate discovery and in-run retries, stop when their queues are empty, and carry unfinished items forward. Compare the Monday and Friday balances as an account-wide net change. It cannot establish the cost of a specific operation.

## Maintenance and verification

1. When adding or changing an automation, define its trigger, sources, the record or report it owns, its delivery behavior, and what counts as new. Check this inventory for an existing owner first.
2. Resolve people and companies from an exact saved identity, verify evidence dates, and look for existing links before writing. Preserve source records. Keep operational traces and skill-storage notes out of business evidence. Follow the unattended duplicate rules for scheduled maintenance.
3. Review the next scheduled runs after a change. For Account nurturing, check that broad discovery came before deep verification and that the run result states actual account and source coverage. On Tuesday, confirm Network updates reports job moves only. On Friday, confirm the partner watch scans since its last successful run and remains silent when nothing qualifies. Verify that Monday's plan feeds Tuesday's batch and Wednesday's link worker, and that Friday distinguishes submitted from verified work. On the next LinkedIn import, verify an existing profile is reused or linked.
4. If coverage drops or a duplicate report appears, inspect the run logs and restore the prior cadence or scope for the affected automation while diagnosing it.

The four maintenance schedules and revised instructions were saved in YouSpot. Seven exact-profile duplicate contact links were verified as an initial pass. The first scheduled cycle and its Friday report still need end-to-end verification.
