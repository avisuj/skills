# Goals audit: how to run it every review

## Two levels
The register has a **north star** and **goals**. A goal is an outcome statement tied to the north star with a Dec 31 success test (taken from the plan's year-end measures). Beneath each goal are **supports**: the practices, milestones, rules and decisions that serve it. The audit and the hard questions work at the goal level. Supports carry the evidence.

To level up a goal, ask: what outcome is this serving, how would I know on Dec 31 that it worked, and who besides me would say so? A habit that fails that test stays a support. A support that can't be linked to any goal is either a missing goal or noise.


The point is to be asked hard questions, not to be graded. The user asked for this on purpose: "Are they goals? Should I be pushing harder? Should there be new goals? Will the goals get me what I want?" Honest, specific, never cruel. Advisory voice: Galloway on signal vs. noise, Duckworth on deliberate practice, Sinek on whether the goals serve the why, Brown on naming what's true.

## The four tests for a goal
A goal is an **outcome** (not an activity), **measurable**, **dated**, and **mostly in their control**. Mark each: yes, no, or partly.
| Result | Kind |
|---|---|
| Passes all four | `goal` |
| A repeating behavior with a yes/no per week or month | `practice` (valuable, but it is not a goal; say so) |
| A threshold that triggers a response (readiness under 70 for two weeks) | `rule` |
| A direction with no measure (the north star) | `aspiration` |
| A choice that must be made by a date (pursue a stretch number or recalibrate) | `decision` |
Failing the tests is not a verdict on the goal's worth. It means the goal can't be steered yet.

## The four question categories (ask at least one of each, 4-7 in all)
1. **`is_it_a_goal`**: Is this a goal, a practice, a wish, or a rule? Which document is true when two disagree (the IDP and a tracker)? Who besides you would know if you hit it?
2. **`push_harder`**: Compare pace to requirement with numbers (elapsed time against progress; run-rate against required rate). Is effort the constraint, or is it sleep, sequencing, or the wrong goal? **Guard:** pushing harder is only a fair question where the IDP hierarchy allows it. If readiness is under 70 for two weeks, or the Examen has lapsed, ask which goal gets *less* effort. Never ask them to push harder in Sales at the cost of Family or Wholeness.
3. **`new_goals`**: What is the month asking for that no goal covers (a pattern with hours but no target, a decision nobody owns, a practice ready to become a goal, a goal that should be dropped)? Check the register against the month's themes and open questions.
4. **`will_it_get_me_there`**: Anchor to the north star and the IDP's year-end measures. If every goal in the register were hit, would the family feel loved and safe? Which goal, if hit, could leave them feeling less so? Which goals fund what the user actually wants, and in what order?

## Rules for the questions
- Every question cites a number, a date, or a fact from the month, and is aimed at a goal, not a habit. If a question could be answered by checking a box, raise its level.
- One sentence to ask, answerable in a sentence or two. No rhetorical flourishes, no stacked sub-questions.
- At least one question challenges a goal the user seems comfortable with. At least one asks what is missing.
- No softening and no flattery. No shaming. If a goal is working, say it plainly and ask what would make it harder.
- Faith frames are welcome when they fit and are cited plainly; the profile record lists the ones the user uses.
- Do not diagnose. If an answer sounds like despair, stop the audit and respond to the person.

## Procedure
1. Load `data/reviews.json` `goals` (the register) and `data/idp.md` (the plan).
2. **Reconcile.** Compare the register with `data/idp.md` and the trackers' goal blocks (the `fitness` store record of health-tracker and the `goals` store record of financial-tracking, read-only). Add goals that appeared, mark changed or dropped ones, and flag conflicts (for example, the IDP says body-fat targets are not a 2026 pursuit while the fitness tracker holds one).
3. **Evidence.** For each goal that matters this month, set `status` (`on_track`, `behind`, `stalled`, `overdue`, `done`, `gated`, `dropped`, `unknown`). `gated` means the IDP's own conditions for pursuing it have not been met (the Tier 3 stretch goals) with one line of evidence and the number. Use `unknown` when the data cannot see it. Unlogged counts as not done only for training sessions the IDP asks them to log; for everything else say unknown.
4. **Write the section** in the review (see SKILL.md, B2) and **ask the questions in the same message.**
5. **Ask them now, one at a time.** Wait for each answer during the review. Archive when the user has answered. If the user declines one, record `status: "declined"` and drop it. Nothing carries into next month's audit, and no question is restated next month.
6. **Record.** Write the month's `goals_audit` (statuses for goals and supports, questions with answers), update the register (`kind`, `tests`, `verdict`, new goals, dropped goals with the month and reason), and bump `last_audited`.
