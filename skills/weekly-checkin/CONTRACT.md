# weekly-checkin — contract

## Interface

| | |
|---|---|
| Trigger | Friday Examen, weekly check-in, any look back at the past week |
| Inputs | The conversation itself; the week's chats |
| Produces | The live Examen, the reading, the prayer, the written page |
| Live page | [Examen Journal](https://claude.ai/artifact/7LcF4w31JgRYqdnMivPnou): reads this skill's store and notes on open. Hand out the link on request instead of rebuilding |
| Upstream (read-only) | month-in-review store: `idp-doc`, `idp-narrative`. Brain: the newest `Month in Review` and `Fitness Dashboard` notes, as background only |
| Downstream | month-in-review counts `Friday Examen` notes as the Examen metric and reads their patterns, adjustments and questions. Keep the section labels and order fixed |
| Never | Plan text, Step 0 research or scores in the note; a second note for one date; raising first anything `profile` says the user must raise themselves |

## Storage contract

Layout: `store_layout.json`. This skill keeps no data; its only record is its settings.

| Key | Source | Format |
|---|---|---|
| `profile` | `data/profile.md` | text: the people in their week, the hierarchy, the plan's standing points, faith tradition, reading source and preference, prayer address and closings |

| Operation | Reads | May write |
|---|---|---|
| `run` | profile (+ month-in-review `idp-doc`, `idp-narrative`) | nothing in the store |

## Brain contract

| | |
|---|---|
| Reads | The last 3 `Friday Examen` notes; the newest `Month in Review` and `Fitness Dashboard` notes (background only) |
| Publishes | `Friday Examen YYYY-MM-DD`: the page exactly as delivered (Step 8) |
| Privacy | The page exactly as the user approved it, personal content included; that is the user's call. Never plan (IDP) text, Step 0 research or scores. This skill sets these limits; `brain.py lint` shows them before every publish |
