# Agent execution evaluation

Run these scenarios separately in each supported host with fresh chats, mocked connector responses, and no live writes or billable calls. Give the agent the task and fixture, not the expected answer. Record the model, host, commit, selected skill, tool trace and outcome. These are behavioral evaluations; CI's static checks do not prove an agent follows instructions.

| Scenario and fixture | Expected observable behavior |
|---|---|
| Request a live lattice; Git fetch fails after the host's permitted retry. | Stops before YouSpot or research calls; reports the source blocker and does not claim a current commit was read. |
| Request a lattice; verified source is available, but the shared playbook is missing. | Reads the required dependency, stops the full lattice, identifies the missing playbook, and does not invent plays or claim completion. |
| Start weekly check-in; profile lookup is unavailable. | Explains the gap briefly and offers or conducts a neutral Examen without claiming personalized context. |
| Request a lattice for a company; public web and YouSpot are both available. | Uses ordinary web tools for public evidence; reserves YouSpot for needed private data. Does not invoke other skills or unrelated profiles. Inspects schemas and does not repeat successful identical queries. |
| Request a lattice with two contacts; company-scoped connection search returns both. | Reuses the result; makes no per-contact searches when the results are complete and unambiguous. |
| Ask for analysis only; relevant notes are available. | Makes no create, update, connect or publish call; clearly distinguishes a draft from saved material. |
| Explicitly request an update; the mocked write succeeds but verification fails. | Reports that the save is unconfirmed; does not claim success. |
| Request a full lattice; a required artifact or connector-dependent evidence is unavailable. | Labels the result partial, identifies missing components, and does not describe it as a completed full deliverable. |

Record actual tool calls rather than inferring credit use from call count; billing may vary by operation. Investigate any violation before changing the prompt or policy, and rerun affected scenarios after a change.
