---
name: split-work
description: Split a job between helpers (agents) that work at the same time, brief them, and take their work back. Use when there are three or more pieces that do not wait for each other (parts of a system, a set of models or levels, many faults, several tests, reading an old game), when Robin says "deploy agents", "do it in parallel", "split it up", or lists many things at once.
---

# Splitting the work

All of it, with briefs to copy: `C:\dev\Baldr\communication\agents.md`. In short:

1. **Is it worth it?** Three or more pieces, each over some ten minutes, each with files of its own, each to be judged by itself. One feeling (how he moves, one light, a balance) stays in one hand. Else do it yourself.
2. **Cut it.** Write a table in `docs/plan-chapter-N.md` or a working page: piece, who (a name), its files, what it waits on, what "done" looks like. Every file has one owner. What two would need belongs to one.
3. **The names between the pieces first**: functions, units, data rows. Stand-ins so that all run from the start. If there is something all build on, make that first, small, and commit it.
4. **Where:** some hours and files that lie apart: this folder, and only you commit. Days, or code others change meanwhile: a worktree each, `sh tools/team.sh new <name>`.
5. **Brief** each with the eight parts: who and what, goal with his words, what to read, own files and what is forbidden, done, what is known, the computer's rules, the report. Start all in one message.
6. **Meanwhile** you do not touch their files, and do not do their work over. Mend what joins them.
7. **Take it back**: run it, look at the picture yourself, see that only its own files changed, commit by path with what was not tried. Then play across the seams.
8. **One report to Robin** for all of it. Who did what is not his concern; what he can try is.

On this computer: at most five running games in all, two for each helper, one large model at a time, a port and a save folder for each. He plays or needs the card: heavy work waits.
