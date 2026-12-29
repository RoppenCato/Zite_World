---
name: test-round
description: Check a change, or go looking for faults. After any change to the game, before a commit, before anything is shown to Robin, before a chapter closes, and whenever he says "test it", "does it work", "find bugs", "playtest it", or sends notes from playing.
---

# A round of testing

The whole of it: `C:\dev\Baldr\testing\README.md` (the ladder, what finds which fault, the list before he sees it). This game's own tests: `docs/tests.md`.

## After a change (minutes)

1. The short check and the rule tests. Read the last line, and look for `!!` and errors in the rest.
2. The bot's part for what you changed, and the part beside it.
3. Look: a picture from the player's eye at his size; for a movement a strip of frames; for a new kind of thing, each kind of place it stands in.
4. Tried broken off in its middle? Through a save and a load?
5. `docs/state/` true, a test for each fault found, commit by path.

## A hunt (hours; before a chapter closes, or when he asks)

1. Say what is hunted in, and what not. Split it (the skill `split-work`): one tester each for the way through by the bot; the wanderer and the odd cases; saves; pictures by one who made none of them; the stranger, who has read nothing; frame time, last and alone.
2. Each brings the table of `C:\dev\Baldr\testing\faults.md`. Put them together, worst first, doubles out, an owner for each.
3. See each fault yourself before it is mended. Then: test that shows it, mend, test green, look.
4. The round in `docs/tests.md`: what was tried, what was left, what nobody looked at.

## Robin's notes from playing

His words, word for word, into `docs/playtests.md`. Slow, broken or gone: first where he was and which link or version. All of them mended and tested, then one answer: a table (what you said, what was wrong, what is done), and a numbered list of what to look at next time in the order he meets it. A number he likes goes to `docs/lessons.md`. Spoken reports: the skill `voice-reports`.

## The message to him

The link or the file, what to press, what he should see, **what nobody has seen, heard or felt**. The link asked for an answer in the same turn.
