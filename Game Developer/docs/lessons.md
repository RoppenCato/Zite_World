# What this game taught

What worked, what went wrong, and the rule it left. His words "(Robin, date)", ours "mine". What would serve any game goes to Baldr at a chapter's close (the skill `harvest`).

## The numbers that felt right

A number he has not judged is "pending".

| What | Number | His word | Date |
| --- | --- | --- | --- |
| the run | 5.4 metres a second (Baldr's rule), the mount faster | pending | 2026-12-30 |
| the eye | begins 9 metres off, the wheel from 1.6 to 20; never moves by itself | pending | 2026-12-30 |
| steep land | no foothold over 52 degrees: he slides, one low jump, no climbing by jumping | pending | 2026-12-30 |
| a boss | 19 of them, the red shape on the ground first, then the blow | pending | 2026-12-30 |

## What worked

1. **One page of design and one of contracts before any helper starts.** Every name, id, place and number in `design.md`, who owns which file and what each part promises in `contracts.md`. Nine builders and two studios worked at the same time for a whole night, and what they made fitted.
2. **Stand-ins from the first hour.** Every model by its name through one door (`Models.make`): what is not made yet is a plain shape in the right place, and the day the file comes it is there. Nobody waited for anybody.
3. **The builders never commit to main**: each has a worktree, lands on `trunk`, and one script takes trunk to main after a check (`tools/team.sh`).
4. **One picture word for each thing one wants to see** (`play="cls magician; lvl 60; boss zithrael; look target; snap a"`). Nine pictures on one sheet show more faults than an hour of reading.
5. **The land made by a program from one page of numbers** (`tools/worldgen`), and then walked by the hero's own legs along all 79 ways: what cannot be reached is found by the machine.
6. **A bot that lives a life** finds what sums cannot: that the early gear came too slowly, that three goblins at once fell him at 5.

## What went wrong, and the rule

1. **Too many Godots at once.** Nine helpers with a test each brought the processor to 100 % and every look took minutes. A queue in the run script (three places, and it waits when memory is short) from the first day; short runs; sheets of nine.
2. **The scratch folder is one for all helpers.** Two wrote `sheet.py` and one lost. Each writes in a folder with its own name.
3. **Godot's `.uid` files stop a merge** when both sides have made them. The bringing script clears those that trunk has already.
4. **The sheet of the hero was started too late**, and a saved game lost it. What is saved starts before what loads.
5. **The first of a kind made the picture hitch** (190 ms for a creature's file). Read ahead beside the game: `Models.ahead`, `Models.ready`.
6. **Everything on the glass lay over the boss in his great moment**: bar, zone, name, words and a wall of light. Look at each great moment as a picture, not at each part.
7. **The strength of forty minds was reckoned each frame**: thinking, sight and figures are spread over the frames, near ones first.
8. **The start file is tested by running the start file.** Every test of ours found Godot through `tools/godot.sh`; `Play.bat` had a list of its own that lacked the one folder where Godot lies on Robin's computer, and nobody had run it (2026-12-30). What he clicks on gets its own trial, from a fresh copy of the repo (it takes 100 s to read everything in).
9. **A test that finds nothing to try must fail.** `errands` skipped every town whose ways were not written and said "no faults, 0.0 minutes of play"; it stood as passed in two rounds (2026-12-30). Read how long a test ran and how much it tried, not only its verdict.

## Harvested

- 2026-12-30: the start file (Baldr's own Godot starter had the same hole) and four lessons on testing and sharing work, two traps of Godot. Committed in Baldr, not pushed: that is Robin's to say.
- 2026-12-30, evening: the check that reads shaders and says how much it read, the queue that waits as long as somebody plays, tests that press buttons without a screen, and the stranger through every new thing on the day it lands. Tried in the starter; committed in Baldr, not pushed.
- 2026-12-31: the classic auto-attack, a click told from a turn of the eye, a blow measured from the feet up, a test that fails one time in three, the queue that sees World of Warcraft. Committed in Baldr, not pushed.
- **A check that is cut off must not be green.** `tools/check.sh` stopped the import after 100 s and took an empty answer for a clean one; with a few hundred new files it said "every script parses" of a game it had not read (Vera, 2026-12-30). Now the reading ends with a line of its own, and without that line it is a fault. For Baldr: the same file lies in the starter `godot-3d`.

