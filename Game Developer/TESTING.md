# Testing Zite World

The game plays itself: scripts press the real keys, move the mouse and lay fingers on the glass, look for faults and take pictures.
Every window is out of sight and silent, and a player's saves are never touched. All commands start in this folder.

| What | How | Takes |
| --- | --- | --- |
| Every script and shader parses; new pictures and sounds are taken in | `sh tools/check.sh` | 20 s |
| One test | `sh tools/play.sh walk C:/folder` | 5 to 40 s |
| All tests marked `## ALL` | `sh tools/all.sh C:/folder` (`AT_ONCE=2`) | 2 min |
| Without a screen, while somebody plays | `sh tools/silent.sh C:/folder` (26 tests, three at once; left out: what needs a drawn picture) | 15 min |
| A picture of a place | `sh tools/run.sh looks="a:start/b:0,0,45,10" out=C:/folder clock=20 world=snow` | 8 s |
| Pictures of something happening | `sh tools/run.sh play="tp 0,0; foe wolf 3; act strike; strip blow 8,4" out=C:/folder` | 8 s |
| A fight, a stroke from beside him | `sh tools/run.sh play="foe wolf 5; fight 20 well; foes; side 1.6,0.3,3.6; act strike; strip s 8,2" out=C:/folder` | 8 s |
| Frame time | `W=3440 H=1440 sh tools/play.sh frames C:/folder kinds=meadow,snow` | 20 s a land; three or more: `T=300 MOST=280` |
| For a person | `Play.bat`; `SEE=1 SOUND=1 sh tools/run.sh` | |

**After each change:** `check.sh`, then the test of what was changed. **Before a build goes out:** `all.sh`, then `monkey` with a new `seed=`.
**A picture is judged at the player's size** (`W=3440 H=1440`, or a full-size crop); a phone is `W=412 H=915 touch=1 dp=1`.

## The tests

| Test | Tries |
| --- | --- |
| `walk` | runs, sprints, jumps, dodges, swims, comes to ten places |
| `fight` | fells one of each foe; the shield holds; he falls and rises (`foes=wolf weapon=axe`) |
| `doors` | the calls that skills, traps and other systems make of the fight and the foes: stun, slow, push, leap, land, a fall told of |
| `goals` | every goal an idea file can set, won and lost; who hunts, who waits, who comes again |
| `boards` | every board opened, whole on the glass, shut; a picture of each (`theme=wood`, `only=bag,shop`) |
| `saves` | save and load, a broken save, a save of a newer game, settings, a new game knows nothing of the old |
| `sounds` | every file opens, every name asked for in `src/` exists, rain, night and fire are heard |
| `worlds` | every kind of land made, left and made again |
| `monkey` | presses everything at random: `minutes=10 seed=3`. An hour: `MOST=300 T=320 sh tools/play.sh monkey C:/folder minutes=60` |
| `frames` | frames a second, the slowest hundredth, the card, our own code; real time. The card must be free |
| `report_test` | a report from a made voice file: `voice=C:/voice.wav`. **It never opens the microphone; no test may** |

## Writing one

A script in `game/tests/` that extends `Bot`; the head of `game/tests/bot.gd` lists what it can do.

```gdscript
extends Bot
## ALL the well gives water            (the mark for all.sh, and what it tries)
func play() -> void:
	await tp(4, 2)
	await secs(0.5)
	act("use")
	want(await until(func() -> bool: return Bag.has("water") > 0, 3.0), "he has water")
	await pic("well")
```

- Drive it by keys (`act hold tap go press_on finger`), not by calling the game's functions: that is how faults a player meets are found.
- `want(false, ...)`, a script error anywhere and a run that never ends are all faults. The last line is `BOT: no faults` or how many.
- `## ARGS touch=1 W=412 H=915` on a line of its own: what the test always needs.
- Time is moved by hand, 1/30 s a step, as fast as the computer can: ten minutes of play take about half a minute. `real = true` draws every step.

## Rules that cost us something

- **One test runs from its start to its end by itself.** Give each its own folder; two may run at once, `tools/gate.sh` makes the rest wait. While somebody plays from `Play.bat` all tests wait.
- **A shell that breaks a command off after two minutes** needs `T=` and `MOST=` below that, or the command in the background.
- **New pictures and sounds** are unknown to Godot until `check.sh` has run: a tile then shows two letters.
- **Files written under `user://` by a test** may not be seen by other programs when it was started from a packaged app (Claude's desktop app on Windows). Tests that hand files on take a real folder: `reports=C:/folder`.
- **A script error that names another builder's file** while several work in the folder: run it again before looking for it; a file may have been half written.
- **An export** needs `*.json,*.txt` in its filter for files that are not Godot's own (`tools/publish/export_presets.cfg` in Baldr has it).

What was never tried here: a real phone, a real gamepad, the microphone.
