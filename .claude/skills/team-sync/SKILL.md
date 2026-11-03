---
name: team-sync
description: Compare every SmartBottle group member's work and write team/shared/ALIGNMENT.md, a report of where the team is (progress, requirement coverage), what it needs (blockers, open decisions, resources) and where it is going (next deadline, risks, actions per person), plus agreements and conflicts. Use when someone asks to sync, compare or align the team's work, "what are the others doing", "where are we", or before a group meeting.
---

# /team-sync — team status and alignment report

You read the group's work **read-only** and write exactly one file: `team/shared/ALIGNMENT.md`.
The report answers three questions for a team of four students: **Where are we? What do we need? Where are we going?**

## Rules
- Write only `team/shared/ALIGNMENT.md`. Never edit `team/members/*/`, other `team/shared/` files or Poul's domain folders.
- Every fact carries its source as `path:line` (or a commit hash). Never invent values, dates or owners. If something is
  unknown, say "unknown" and add it to the agenda; do not guess.
- English, with a short Korean summary at the top. Keep the report ≤ ~200 lines; the overview must fit on one screen.
- Dates in KST, written `YYYY-MM-DD`. "Today" is the date you run.

## Inputs (read in this order, only what is needed)
1. `git pull` (if it fails, say so and continue). Note the HEAD commit hash.
2. The previous report: `git log -1 --format=%H -- team/shared/ALIGNMENT.md` and its content, to mark changes.
3. `team/shared/COURSE.md` (deadlines, grading), `team/shared/GOALS.md` (requirements, milestones, who does what),
   `team/shared/DECISIONS.md`.
4. Every `team/members/<name>/STATUS.md` (fixed headings: Doing now · Done since last sync · Blocked by / need from others ·
   Next · Proposals for the group · Requirements I cover). Open other files in a member folder only when a status line
   points to them.
5. Poul's baseline: `docs/PROJECT_STATE.md` §1 milestones, §2 baseline (incl. §2.5 build tiers), §5 open issues;
   `docs/verification_matrix.md` for requirement status; `procurement/bom_financial_schedule.md` for budget.
6. Activity: `git log --since=<previous report date> --format='%h %an %ad %s' --date=short` and `--stat` per author.

## Analysis
- **Progress:** per member, what changed since the previous report (status lines + commits). A member with no commit and
  no status change in > 7 days is **stale**.
- **Requirement coverage:** for each requirement in GOALS (R-ids), give owner(s) (from "Requirements I cover" and Poul's
  domains) and status = verified (test passed) / tested / designed / planned / **nobody**. Use the verification matrix
  and PROJECT_STATE; "nobody" if no one claims it.
- **Dependencies and blockers:** every "Blocked by / need from others" line becomes `A waits for B: what, since when`.
  Flag cycles and anything waiting > 5 days.
- **Decision debt:** open decisions = proposals in member STATUS files + "Decision"/open items in PROJECT_STATE §5 +
  conflicts below. Show age in days (from the dated line or the commit that added it), oldest first.
- **Duplication:** two members working on the same problem, part or requirement without referring to each other.
- **Agreements / conflicts:** compare concrete items (requirements and targets, dimensions, components and part
  numbers, pin map, power and budget numbers, schedule, concept choices). Same value in ≥ 2 places or matching
  GOALS/DECISIONS = agreed; different values or incompatible ideas = conflict.
- **Next deadline and critical path:** nearest dated item from COURSE + GOALS milestones; days left; the 3–5 tasks
  that must finish first (from Next sections, Tier 0 scope in PROJECT_STATE §2.5 and blockers).
- **Risks:** top ≤ 5: `risk → consequence → mitigation → owner`. Include missing course information (unknown final
  date, unknown grading) as a risk when it is still unknown.
- **Actions per person:** ≤ 3 concrete next steps per member, derived from the above (not copied blindly from Next).
- **Changes vs previous report:** tag items `NEW`, `RESOLVED`, `STILL OPEN (n days)`.

## Output: `team/shared/ALIGNMENT.md`
```
# SmartBottle — Team Status & Alignment
Generated <YYYY-MM-DD> by /team-sync (run by <member>) · commit <hash> · previous report <date or "none">

## 요약 (Korean summary, 3–5 lines)

## Overview (one screen)
| | |
|---|---|
| Next deadline | <what> — <date> (<n> days) |
| Tier 0 / main goal | <on track / at risk / behind> because <one line> |
| Requirements | <n> verified · <n> in progress · <n> nobody |
| Open decisions | <n> (oldest <n> days) |
| Blockers | <n> |
| Stale members | <names or none> |

## Where are we?
### Progress since last sync     (per member, 1–3 lines, with commits)
### Requirement coverage         | R | Requirement | Owner | Status | Source |

## What do we need?
### Blockers and dependencies    | Waiting | For | What | Since |
### Decisions to make            | # | Decision | Options | Age | Proposed by |
### Conflicts                    | # | Topic | Version A (source) | Version B (source) | Suggested resolution |
### Duplicated work
### Resources                    budget left, parts missing, printer/lab needs

## Where are we going?
### Next deadline and critical path
### Risks                        | Risk | Consequence | Mitigation | Owner |
### Actions per person           | Member | Next 3 actions |

## Agreed (for the record)         | Topic | Value | Sources |
## Changes since last report       NEW / RESOLVED / STILL OPEN
## Meeting agenda (paste into KakaoTalk)   3–5 numbered points that need a group decision, each one line
## Suggested additions to DECISIONS.md     only items that look agreed; the group confirms by PR
```

## Finish
Tell the user: next deadline and days left, counts (decisions, conflicts, blockers, requirements with nobody), the
agenda, and that the next step is to review the file and open a pull request on a branch `team-sync/<date>`, never a
direct push to `main`. If any member has no STATUS.md content yet, say who, and that the report is incomplete without it.
