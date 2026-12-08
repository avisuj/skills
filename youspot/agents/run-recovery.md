# Recovering interrupted YouSpot runs

Weekly warm list, CRM updates, and Brain maintenance planner each own their recovery inside YouSpot. Each has a daily YouSpot schedule at its existing Central time: Weekly warm list at 7 AM, CRM updates at 9 AM, and Brain maintenance planner at 10 AM. Monday remains the only day for regular weekly work. Tuesday through Sunday are recovery-only and exit quietly if there is no eligible checkpoint. There is no external scheduler or separate agent that calls them. Normal delivery settings are unchanged; recovery results stay in YouSpot.

## When to resume

1. Save a small private checkpoint during the work, with the scheduled run key, the last verified step, the remaining work, and whether any delivery or write was attempted. Give a completed, quiet, incomplete, or blocked outcome explicitly; an unfinished check is not a quiet result.
2. On an eligible daily run, verify that the checkpoint is still usable and that no later run has finished the work. If there's no trustworthy checkpoint, don't reconstruct or replay an old run.
3. Record one recovery attempt before doing work against the original checkpoint. Check current state before edits and skip anything already applied. Don't retry a recovery, repeat an uncertain delivery, or start overlapping work.
4. Verify the remaining work and record the result. If a persistent sign-in, source, quota, or checkpoint problem remains, leave the work blocked instead of replaying it.

| Agent | Safe continuation | When to stop |
| --- | --- | --- |
| [Weekly warm list](weekly-warm-list.md) | Finish the remaining evidence checks for up to three already-shortlisted contacts. Keep the result on the run page; no email or DMs during recovery. | The shortlist is missing or no longer timely, a later run resolved it, or delivery is uncertain. |
| [CRM updates](crm-updates.md) | Reconcile only the unfinished work. Confirm approved Opportunities and Leads captures are fresh, complete, and not already consumed; check readable rows against view footers. | Data is stale, incomplete, inaccessible, or already reconciled. Keep the last complete set. |
| [Brain maintenance planner](brain-maintenance-planner.md) | Continue a bounded page from the existing queue. After a missing boundary, resume only when a prior checkpoint and known processed IDs establish where to continue. | The boundary is still unknown, the queue is full or deferred, or a provider limit remains. Never reset the scan to zero. |

Verify the next scheduled runs in YouSpot before relying on recovery. Confirm the agent can resume an incomplete checkpoint once, leave a completed quiet run alone, and keep unsafe work blocked. Keep checkpoint contents, trace references, and private inputs out of Git. They are operational state, not business evidence.
