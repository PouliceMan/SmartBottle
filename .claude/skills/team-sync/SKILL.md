---
name: team-sync
description: Compare every SmartBottle group member's work and write team/shared/ALIGNMENT.md listing where the group agrees, where it conflicts, and open questions. Use when someone asks to sync, compare or align the team's work, "what are the others doing", or before a group meeting.
---

# /team-sync — group alignment report

You compare the group's work **read-only** and write exactly one file: `team/shared/ALIGNMENT.md`.

## Rules
- Never edit, move or delete anything in `team/members/*/`, `team/shared/GOALS.md`, `team/shared/DECISIONS.md`
  or Poul's domain folders. Only `team/shared/ALIGNMENT.md` is written.
- Quote facts with their source as `path:line`. Do not invent values. If a member's text is ambiguous, list it under
  "Open questions" instead of guessing.
- Write in English. Keep the report under ~150 lines.

## Steps
1. Run `git pull` first if the folder is a git repository, so you compare the latest work. If it fails, say so and continue.
2. Read the baseline: `team/shared/GOALS.md`, `team/shared/DECISIONS.md`, then `docs/PROJECT_STATE.md` §2 (Poul's current
   baseline) and `docs/interfaces.md` only where a member's work touches those numbers.
3. Read each member's workspace `team/members/<name>/` (start with `STATUS.md`/`README.md`; open other files only as needed).
4. Compare on concrete items: requirements and targets, dimensions and envelopes, components and part numbers, pin maps,
   power and budget numbers, schedule and task ownership, design concepts.
5. Write `team/shared/ALIGNMENT.md` with this structure:

```
# SmartBottle — Alignment Report
Generated <YYYY-MM-DD> by /team-sync (run by <member>). Sources: <commit hash if git>.

## Agreed            (same value/idea in ≥ 2 places, or matches GOALS/DECISIONS)
| Topic | Value | Sources |

## Conflicts         (different values or incompatible ideas — each needs a decision)
| # | Topic | Version A (source) | Version B (source) | Suggested resolution |

## Not covered yet   (goals or requirements nobody is working on)

## Open questions    (per member, things to clarify)

## Suggested additions to DECISIONS.md   (only items that look agreed; the group confirms by PR)
```

6. Tell the user: the number of agreements, conflicts and open questions, and that the next step is to review the file and
   open a pull request (branch `team-sync/<date>`), never a direct push to `main`.
