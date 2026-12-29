---
name: voice-reports
description: Read, mend and answer the reports Robin speaks into the game (N, talk, N). Use when he says "read my reports", "I made some reports", "check the reports", or when tools/reports.py shows new ones.
---

# His spoken reports

How they are made and how the part is put into a game: `C:\dev\Baldr\modules\report\README.md`. **`reports/` is private**: his voice and his saves; never committed, never sent anywhere, nothing in the docs but his words about the game.

No `tools/reports.py` in this game? The part is not in yet: that README says how; offer it to him.

1. `python tools/reports.py`: the new ones, with what the machine was unsure it heard, the place, the hour, what he held, the errors. `python tools/reports.py sheet <id> <file.jpg>` and **look**: he says "that thing there".
2. **Tell him what you understood**: a list by topic, few words each, unsure words marked. Clear ones need no yes: go on. A real question of design is asked, one.
3. **Write them down** before anything is mended: a table in `docs/playtests.md`, number, what (his words where they matter), who, state. The recordings go one day; his words stay.
4. **See each fault**: stand where he stood, or open a copy of the save it carries. Not seen? Say so; do not mend a guess.
5. **Mend** (many: `split-work`, by system), test, look (`test-round`).
6. `python tools/reports.py mark <id> mended "what he will see now"`: he reads it in the game. `asked` when you wait for his answer.
7. When the mending is in the version he plays: `python tools/reports.py clear`. "Good" and "again" are his alone; what he calls good is Checked in the plan.
8. One answer in the chat: each report, what is done, what is left and why, what to look at.
