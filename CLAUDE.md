# SmartBottle — Team Rules (read by every agent)

## Human group (GitHub) — applies to every member's Claude
The repository is shared by Poul, dong-hoon, kyung-won and min-Joo (setup: `team/SETUP.md`).
- **Find out who you work for** (ask if unclear). A teammate's Claude writes **only** in `team/members/<that-member>/`
  and may read everything. The agent-team rules below apply to Poul's sessions.
- `team/shared/` (GOALS, DECISIONS, ALIGNMENT) changes **only** through a branch and a pull request approved by all
  members, never a direct push to `main`. `/team-sync` generates `team/shared/ALIGNMENT.md`.
- Never commit secrets (keys, tokens, passwords). Run `git pull` before starting work.

## Orientation (read in this order, and read nothing else unless the task needs it)
1. `docs/PROJECT_STATE.md`: baseline, decisions, contradictions, open issues. **It wins over every other doc.**
2. Your own `STATUS.md` (see the table below).
3. `docs/interfaces.md`, only if your task touches another domain.
4. Then only the specific files your task needs. Do not read whole folders "for context".

## Team & file ownership
| Agent (`.claude/agents/`) | Owns (may edit) | Status file |
|---|---|---|
| orchestrator (main session) | `docs/PROJECT_STATE.md`, `docs/interfaces.md`, `CLAUDE.md`, `.claude/` | — |
| `mechanical-expert` | `mechanical/**` | `mechanical/STATUS.md` |
| `electronics-expert` | `electronics/**` | `electronics/STATUS.md` |
| `firmware-expert` | `firmware/**` | `firmware/STATUS.md` |
| `systems-expert` | `docs/**` (except the two orchestrator files), `procurement/**`, `README.md`, `tests/**` | `docs/STATUS.md` |

- **Never edit files you don't own.** If another domain needs a change, put it in your report under "Requests to other experts".
- To change a value in `PROJECT_STATE.md` or `interfaces.md`, propose it in your report; the orchestrator applies it.
- `Masterplan.txt` is the historical baseline. It is superseded and must not be edited.

## Documentation duties (every task)
1. Update the documents in your domain that the task affected, so they agree with `PROJECT_STATE.md`.
2. Rewrite your `STATUS.md` so it shows the **current** state. It is not a log: delete stale lines and keep it ≤ 80 lines.
   Sections: `Current state` · `Open tasks` · `Hard-won facts / gotchas` · `Key files`.
3. End with a report to the orchestrator (≤ 300 words):
   - **Done:** files changed, one line each
   - **Decisions needed:** questions for the user or orchestrator
   - **Proposed changes to PROJECT_STATE / interfaces**
   - **Requests to other experts**
   - **Not verified:** what you could not check

## Engineering standards
- English only. SI units. State assumptions before calculations.
- No invented datasheet values, citations or table numbers. Mark an unmeasured value `assumed` and say where it came from.
- Code is verified by running it (compile, script run or test) before you call it done. Say so if you could not run it.
- Physical realism: tolerances, FDM limits (≥1.6 mm walls, overhangs), ADC noise, contact bounce, thermal drift.
- Windows paths here are long: when you run a Windows .exe from Bash, use a short working directory or `%TEMP%`.
