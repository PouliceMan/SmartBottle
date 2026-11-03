# Joining the SmartBottle repository (≈ 10 minutes, no command line)

## 1. One-time setup
1. **GitHub account:** sign up at github.com (free) and send your username to Poul. Accept the invitation e-mail.
2. **GitHub Desktop:** install it from desktop.github.com and sign in with your GitHub account.
3. **Clone:** in GitHub Desktop choose *File → Clone repository*, pick `SmartBottle`, choose a folder on your PC
   (a short path such as `C:\dev\SmartBottle` is best; avoid OneDrive/Dropbox/Google Drive folders) and click *Clone*.
4. **Claude:** open that folder in Claude Code (desktop app: *Open folder*; terminal: `cd C:\dev\SmartBottle` then `claude`).
   Claude reads `CLAUDE.md` automatically and learns the team rules. Using claude.ai only? You can read and upload files on
   the GitHub website instead.

## 2. Daily workflow
| When | In GitHub Desktop |
|---|---|
| Before you start | **Fetch origin → Pull** (gets everyone's latest work) |
| Your own folder `team/members/<you>/` | Work freely. Then **Commit** (short message) → **Push** |
| At least twice a week | Update your `team/members/<you>/STATUS.md` (template inside: doing now, done, blocked, next). `/team-sync` builds the team report from it |
| Course dates and grading | See `team/shared/COURSE.md`; add new announcements there by pull request |
| Anything in `team/shared/` (goals, decisions) | *Branch → New branch* → edit → **Commit** → **Publish branch** → **Create pull request**. Everyone reviews; merge when approved |
| To see where the group agrees or conflicts | Ask Claude: `/team-sync` (it writes `team/shared/ALIGNMENT.md`; submit it as a pull request) |

## 3. Rules (also in `CLAUDE.md`)
- Write only in **your own** folder `team/members/<you>/`. Read everything else freely.
- Change `team/shared/` only through a pull request that everyone approves.
- Never commit passwords, API keys or tokens (`.env` files are ignored automatically).
- Large binary files (SolidWorks, videos): keep them small, export STEP/STL/PNG where you can.
- Made a mistake? Nothing is lost: every version is in the history. Ask Poul or Claude to restore it.

## 4. Where to find things
Start with the root [`README.md`](../README.md). The current design baseline is [`docs/PROJECT_STATE.md`](../docs/PROJECT_STATE.md);
the shared goals are [`team/shared/GOALS.md`](shared/GOALS.md).
