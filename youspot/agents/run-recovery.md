# Recovering interrupted YouSpot runs

A separate Dot automation checks Weekly warm list, CRM updates, and Brain maintenance planner after their Monday runs. Daily checks can pick up a later recovery result or fresh CRM captures. The YouSpot agents keep their existing schedules. This page documents the recovery workflow; nothing in this repo runs it.

## When to retry

1. Find the latest scheduled run for the exact agent. Check how it stopped, its final output, and its last step. A run can be labeled `completed` or `quiet` even if work was interrupted. A genuinely quiet run needs no action. A missing trace alone does not prove failure.
2. Retry only when the previous run has stopped, the remaining step is known, and a saved checkpoint or verified trace shows what already happened. Check for a newer successful run or an active run first. Do not retry a persistent sign-in, provider limit, or missing-checkpoint blocker.
3. Reserve one retry per original trace and at most one dispatch per agent in the weekly cycle. Record the reservation privately before calling the same agent. Pass the original trace, the checkpoint, and the unfinished work. The agent must skip completed work and any action whose outcome is uncertain. If the call returns no clear result, check for a matching run before doing anything else; do not send the request again.
4. Verify the recovery result or updated checkpoint before marking it recovered. If it stops again, keep the checkpoint and do not retry the retry. Notify the owner once for verified recovery or a new blocker they can resolve. Do not send customer messages or repeat email delivery during recovery.

## What each agent can resume

| Agent | Safe continuation | Leave it alone when |
| --- | --- | --- |
| [Weekly warm list](weekly-warm-list.md) | Finish the remaining evidence checks for up to three candidates from an existing shortlist. Save a clear result; mark unfinished checks incomplete. | The shortlist cannot be recovered, another run superseded it, or delivery is uncertain. Do not re-email or send DMs. |
| [CRM updates](crm-updates.md) | Continue a known unfinished sync from fresh, complete inputs. If old captures blocked the sync, resume only when both saved views have been refreshed, their readable counts match the footers, and no later sync has consumed them. | Captures are unchanged, incomplete, or inaccessible. Keep the last complete data. |
| [Brain maintenance planner](brain-maintenance-planner.md) | Continue one bounded page from a trusted queue checkpoint. A missing boundary is recoverable only if the prior checkpoint and processed IDs establish a safe resume point. | The boundary is still unknown, the queue is full or deferred, or a provider limit has not cleared. Never reset the scan to zero. |

## Verify before relying on it

Check an interrupted run with a known checkpoint, a complete quiet run, and a stale or incomplete source. Only the first should trigger a retry. Check that a later wake can verify the result without dispatching again. Keep live schedules, trace and record IDs, captured data, and the retry ledger out of Git. Traces and checkpoints are operational state, not business evidence.
