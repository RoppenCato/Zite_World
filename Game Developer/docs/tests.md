# The tests of this game

How to test, what finds which fault, and the list before anything is shown: `C:\dev\Baldr\testing\README.md`; the skill `test-round`. Here is only what this game has. A new test adds its line the same day.

| What it looks at | Command | How long |
| --- | --- | --- |
| _every script parses_ | _the starter's short check (`README.md`)_ | _seconds_ |
| _the rules_ | _…_ | |
| _a new game, each level loads_ | _…_ | |
| _the bot: chapter 1, part by part_ | _…_ | |
| _the bot: chapter 1 in one go_ | _…_ | |
| _what a save keeps_ | _…_ | |
| _frame time, the same places each time_ | _…_ | |
| people, quests, stalls, bounties, saving: the data and all 89 quests by events, both classes | `sh tools/folk.sh` | seconds |
| the bot in Hearthglade: first six quests, save in the middle, stall, inn, waystone, riding, falling | `sh tools/play.sh people C:/folder [cls=magician]` | 2 minutes |

## Frame time

| Date, version | Where | Pictures a second | The slowest hundredth | Frames over 25 ms |
| --- | --- | --- | --- | --- |

## Rounds

_One block for each hunt: the date, what was tried and how much of it, what was mended, what is left with its owner, **what nobody looked at**._
