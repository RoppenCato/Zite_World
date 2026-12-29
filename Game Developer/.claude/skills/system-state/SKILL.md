---
name: system-state
description: Before changing any system of the game (movement, fighting, the world, foes, the save, menus, art, sound, a server, a tool), read how it stands in docs/state/<system>.md; after the change write there what is now true. Use whenever a game system is worked on.
---

# How each system stands

1. **Before:** its file in `docs/state/` (search it for the function or the thing), and "what touches what" in `CLAUDE.md`. Is this kind of work new to you, its page in Baldr too (`C:\dev\Baldr\GUIDE.md`, part C).
2. **After:** write what is true now, short: what it does, its numbers and why they are so, whose decision (his with the date, or "mine"), how it is tested, what is not tried. Take out what describes something gone. No dated paragraph under an old one.
3. A change in how systems meet: `CLAUDE.md`. A decision of his: the brief.
4. No file yet: make it the day the system first runs. More than 200 lines: cut it in two.
