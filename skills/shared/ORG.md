# Organization settings for the selling skills

The territory, play-researcher and capability-lattice skills read this file (packaged as `references/ORG.md`). It holds what is specific to the company using them: who they are, what they sell into, where the playbook lives, and the brand their deliverables use.

**To adapt the selling skills to your company, edit this file**, then run `python3 build.py --sync`. A skill's `profile` record may override any line for one person. Nothing personal belongs here; this repo is public.

## Company

| | |
|---|---|
| Name | Quisitive |
| What it sells | Microsoft Dynamics 365 and Copilot solutions, co-sold with Microsoft |
| Verticals scored | Healthcare, Manufacturing (classification rules in the play researcher's SKILL.md, section 1). Anything else is classified Other and not scored |
| Playbook | Store record `skill-store/shared/quisitive-plays` (see `README.md` in this folder). The record name is a fixed identifier |
| Roadmap | Microsoft's Dynamics 365 roadmap (the lattice's Step 2) |

## Brand for deliverables

Excel, HTML and other deliverables use this brand. The skills name colors by **role**; the hex values below fill those roles.

| Role | Name | Hex |
|---|---|---|
| Header background, page background | Knowing Navy | `0C193A` |
| Banding, light background | Cutting-Edge Cream | `EDEADF` |
| Background | Winning White | `FFFFFF` |
| Body text | Baseline Black | `000000` |
| Accent: strong / high | New Blue | `005DE8` |
| Accent: medium | Signaling Cyan | `00B3E2` |
| Accent: low | Leading Light Blue | `9EE0EF` |
| Accent: positive | Growth Green | `7AC14C` |
| Accent: deep | Reliable Royal | `061E82` |

- Font: Century Gothic (fallbacks: URW Gothic, Avant Garde, Futura, sans-serif).
- Full backgrounds use only navy, cream or white; the other colors are accents.
- No AI-generated imagery.

The skills' instructions quote these hex values as defaults. If you change a color here, the role in the table above wins over any hex in a skill's text.

## Dashboard

| | |
|---|---|
| Account Board | https://claude.ai/artifact/6SJ6a6iRL5JXw2n2NDQf1H (a private page; build your own from `live/` and put its link here) |
