# YouSpot skills storage contract

> **Not binding.** The skills follow [`../protocols/STORAGE.md`](../protocols/STORAGE.md) and [`../protocols/BRAIN.md`](../protocols/BRAIN.md), enforced by `tools/store.py`, `tools/brain.py` and [`registry.json`](../protocols/registry.json). This document is an earlier summary of rules for skill state, kept as background. Anything in it that should become a rule moves into the protocols first.

This contract keeps persistent skill state usable and keeps it out of ordinary Brain answers. It complements the [retrieval standard](knowledge-graph-retrieval-standard.md) and the [automation operating guide](automation-inventory.md).

## Addressing and ownership

- `skill-store/` is reserved for operational state. For new state, use `skill-store/<skill>/<key>` with a stable skill namespace and an unambiguous key. Build an explicit list of allowed writers for deliberately shared state. Keep user-authored knowledge and source evidence in their existing record types and scopes.
- Treat existing names, object IDs, version markers, and multipart conventions as compatibility requirements. Adding this contract does not migrate an existing store. A suffix such as `~2` cannot establish from its name alone whether a note is a version, a part, or something else.
- Before creating a key, resolve the existing identity through an exact typed lookup or the stored object ID. Follow the owning skill's rules for updates, versioning, and representation. If a key unexpectedly resolves to multiple records, stop and report the ambiguity.

## Reading and writing state

1. Open operational state only when the current task needs a particular skill or automation's state. Resolve the exact object ID or exact key. Do not infer state from free-text search snippets.
2. Where the owning skill uses multipart state, follow its recorded manifest or part list when available. Check the expected version, part count and order, and integrity metadata if defined. Do not combine parts from different versions. Report incompleteness or conflict and leave the state unchanged.
3. Preserve existing history and source evidence. For new multipart formats, record the expected parts and version explicitly, verify all parts after writing, and publish the new manifest only after the parts are complete. No transaction or concurrent-write guarantees are assumed. Give each key one writer where practical.
4. Avoid duplicating raw state into general-purpose notes, reports, and briefings. Store only the information required by the skill. Cite underlying evidence for business facts instead of citing a serialized state record.

## Ordinary Brain retrieval

- Resolve named people and organizations using an exact typed query or known object ID. Prefer verified identity links and open connected evidence first. Use broader search to supplement the resolved entity.
- Treat `skill-store/` notes, agent traces, caches, raw serialized payloads, and maintenance queues as operational records. Exclude them from ordinary results used as evidence, generated answers, and citations. Retrieve personal context only when relevant to the request.
- Apply the exclusion in chat custom instructions and in each relevant automation. These instructions govern what an assistant uses. They do not configure YouSpot's index or prevent an unfiltered search API from returning operational notes.
- Routine graph cleanup must preserve skill state and its parts. Any relocation or retirement requires a separate migration covering readers, writers, identity, compatibility checks, and recovery.

## Verification

- **Entity lookup:** Typed lookups for the user's own organizations should resolve to their verified organization records. Open each by ID and check connected evidence.
- **Ordinary answer:** Ask a named-organization question in a fresh YouSpot chat. Check that the answer links the canonical record and cites relevant evidence without quoting or citing skill state.
- **Storage read:** In the owning skill's workflow, verify exact-key lookup against a known valid record. For a multipart format, test one complete case and one missing-part case. Confirm that the incomplete case produces a clear error and no write.
- **Scope:** An unfiltered search can still surface operational records. Passing the chat checks does not imply the search index is enforcing an exclusion.

