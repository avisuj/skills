# YouSpot automation inventory and operating guide

This guide documents a December 2026 review of a personal YouSpot workspace. Times are Central. The [knowledge graph and retrieval standard](youspot-knowledge-graph-retrieval-standard.md) defines the evidence and identity rules. This guide records which automation owns each job.

## Active automations

| Automation | Cadence | Responsibility |
| --- | --- | --- |
| Account nurturing | Daily, 7 AM | Find dated developments at target accounts and propose account-specific next steps. |
| Network updates | Tuesday, 7 AM | Report verified job moves affecting people at live target accounts. Record quiet weeks on the run page. |
| Weekly warm list | Monday, 7 AM | Suggest up to three timely, non-sales reconnects with eligible existing contacts. Draft suggested messages for review. |
| CRM updates | Monday, 9 AM | Reconcile target accounts and CRM records against current authorized captures. Write results to the run page. |
| Brain Connections | Monday, 10 AM | Repair evidence-backed graph links and prepare duplicate merge previews. Start after the scheduled CRM update. |
| Update Linkedin | Daily, 7 AM | Process new LinkedIn captures, link engagement to verified identities, and record useful briefings. Write results to the run page. |
| LinkedIn posts: your topic | Daily, 8 AM | Surface noteworthy posts on commercial and technical topics. |
| HR Partner Post Alerts | Friday, 7 AM | Watch first-party HR vendor posts for developments relevant to healthcare workforce leaders. Email only qualifying findings. |
| Microsoft release updates | Daily, 9 AM | Record meaningful changes in the Microsoft roadmap feed. |
| Graduate Outcomes Listening | Daily, 7 AM | Find distinct evidence and writing angles on graduate career outcomes. Use its reporting ledger to prevent repeats. |
| Sujeeth Foundation updates | Daily, 7 AM | Monitor verified mentor milestones that warrant a personal response. |
| New posts on blog.avisuj.com | When the site changes | Capture new posts in the Brain and report a short summary. |
| Your day | Weekdays, from 7 AM | Surface priorities and follow-ups that need the user's attention. |

## Simplifications applied

- **Network updates** now reports job moves only. Account nurturing owns account news, and Weekly warm list owns warm reconnect suggestions. The network report uses the last eight days of job-change evidence and suppresses items it has already reported.
- **HR Partner Post Alerts** moved from daily to Friday morning. The existing relevance threshold and delivery condition still apply. This removes six scheduled checks in a typical seven-day week and trades same-day coverage for a weekly review.
- **Brain Connections** moved from 9 AM to 10 AM on Mondays. CRM updates still starts at 9 AM. The offset reduces overlapping work. It does not guarantee that CRM updates completed, so check the latest capture and run status before treating data as current.
- **Update Linkedin** now checks for an exact profile match before creating a contact. It reuses a verified CRM identity, preserves the import, and adds a missing `same_as` link when supported. Ambiguous identities go to review.

Daily brief was already paused. How We Feel Check-In was a one-time run. Setup templates and automations waiting for a connection are outside the active inventory.

## Maintenance and verification

1. When adding or changing an automation, define its trigger, sources, the record or report it owns, its delivery behavior, and what counts as new. Check this inventory for an existing owner first.
2. Resolve people and companies from an exact saved identity, verify evidence dates, and look for existing links before writing. Preserve source records. Keep operational traces and skill-storage notes out of business evidence. Use merge previews for duplicate records.
3. Review the next scheduled runs after a change. On Tuesday, confirm Network updates reports job moves only. On Friday, confirm the partner watch scans since its last successful run and remains silent when nothing qualifies. On Monday, verify CRM updates finishes before Brain Connections relies on its output. On the next LinkedIn import, verify an existing profile is reused or linked.
4. If coverage drops or a duplicate report appears, inspect the run logs and restore the prior cadence or scope for the affected automation while diagnosing it.

The application showed the revised settings as saved. Verification of report contents and downstream effects is pending the next scheduled runs.
