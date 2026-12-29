# Zite World

Made from Baldr's starter `godot-3d` on 2026-12-30; this page tells how that is built. Change it as the game becomes its own.

Godot 4.8, for the computer first (phone and web take the low picture: `WORLD.md`). A figure who runs, jumps, dodges, swims and fights as in Skargard, eight lands, foes, a bow, boards, sound, saves, tests; and a whole role-playing kit that one word switches on. The game itself is one file: `game/data/game.json`.

```
Play.bat                                                    for a person: full screen
sh tools/check.sh                                           every script parses; new files taken in          20 s, after every change
sh tools/run.sh looks="a:start" out=C:/folder               a picture: out of sight, silent                 W=3440 H=1440 before it for full size
sh tools/run.sh play="foe wolf 5; fight 10; snap a" out=C:/folder      a played piece                      game/src/shot.gd lists the words
sh tools/all.sh C:/folder                                   every test, played by the real keys             2 min
```

Godot itself lies in `engine/` of Baldr or is named by `GODOT=`. `world=snow clock=20 file=C:/idea.json` after any of these: another land, hour, idea. More: `TESTING.md`.

**Read next only what you need:** the land `WORLD.md`, the role-playing kit `RPG.md`, how a thing should feel `craft/` in Baldr (`fighting.md`, `foes.md`, `animation.md`, `camera.md`, `movement-and-physics.md`), Godot's traps `engines/godot-traps.md`. Every script begins with what it does, how it is called and which numbers to turn.

## The idea file

`game/data/game.json`; the form is told in `concepts/examples/README.md`. All of it may be left out. What is not known is said once in the log (`idea: ...`), nothing stops.

| Field | As this starter takes it |
| --- | --- |
| `name`, `line` | the title screen |
| `view` | `behind`, or `eyes`: through his own |
| `world` | `kind` (a row of `data/worlds.json`), `seed`, `hour`, `day_minutes`, `weather` |
| `look` | `light`, `sky`, `mist`, `ground`, `leaf`: colours laid over the land's own |
| `hero` | `name`, `weapon` (a row of `data/weapons.json`), `shield`, `hp`, `run` in m/s, `tint` of his tunic, `wear` (rows of `data/wear.json`, or `"rags"`), `arrows` (left out: without end); with the kit also `class` |
| `can` | of `strike shoot guard jump dodge sprint sneak use`; left out: all |
| `foes` | rows: `body` (a row of `data/foes.json`, or `man` with a `weapon`), `count`, `at` (`round`, `middle`, `far`, a place's name, `[x, z]`), `after`, `again` in seconds, `mood` (`hunts`, `waits`), and any field of `data/foes.json`: `name hp blow run see size tint level` |
| `goal` | `fell`, `gather`, `reach`, `last` or `none`; `count`, `what`, `seconds`, `say`, `won`, `lost`: `src/goal.gd` |
| `sound` | `music`, `place`: names in `game/sounds/index.json` and `src/snd.gd` |
| `bag`, `theme`, `names` | what he begins with; the look of the boards (`src/ui/look.gd`); names a voice report should spell right |
| `kit` | `"rpg"`: levels, skills, loot, a town, quests |

## Keys

WASD run, Shift sprint, Space jump, Q dodge, C sneak, X walk, left mouse strike (held: heavy), right mouse guard, or draw the bow and loose it with the left; right held and left: bash with the shield, kick without one. R weapon away, E use, wheel nearer and farther, 1 to 0 the belt, Tab bag, M map, N tell of a fault by voice, Esc menu, F5 begin again, F11 full screen. A gamepad does all of the moving and fighting; a phone has its stick and buttons (`touch=1` shows them here). Settings has another way to play: click to go, click a foe to strike it (`src/click.gd`).

## The map

`main.gd` makes every part and calls each in turn once a frame; its `step` is the whole order of the game. No other part has a `_process`. One script, one `class_name`. Metres, y up; he looks along (sin yaw, cos yaw).

| In `game/` | What |
| --- | --- |
| `src/main.gd`, `idea.gd`, `goal.gd`, `data.gd` | the order of all things; the idea file; winning and losing; the tables |
| `src/hands.gd`, `click.gd` | what the player wants, from keys, pad, finger or test; the click way |
| `src/hero.gd` | how he goes, jumps, dodges, swims; health and breath; what he wears and holds. `MOVE` |
| `src/view.gd` | the eye behind him |
| `src/fight.gd`, `arrows.gd`, `aim.gd` | his blows, guard, dash, bow; **its head lists every call for skills, traps and other systems**. `FEEL`, `STROKE` |
| `src/foes.gd`, `foe.gd` | how they think; one of them: struck, stunned, falling |
| `src/edge.gd`, `bits.gd` | the sweep of a blade, rings, the glow before a blow; chips, blood, dust |
| `src/body/` | `fig.gd` skin, bones, movements mixed; `body.gd` feet, back, head and hands laid over them; `strokes.gd` and `stance.gd` his poses; `man.gd` and `ways.gd` other people; `paws.gd` beasts; `fall.gd` dying; `hang.gd` hair and cape |
| `src/world/`, `shaders/` | `WORLD.md` |
| `src/ui/`, `bag.gd`, `snd.gd`, `save.gd`, `report.gd` | boards and glass, what he has, sound, saves, voice reports |
| `src/rpg/`, `data/rpg/` | `RPG.md` |
| `src/shot.gd`, `aside.gd`, `parse.gd`, `tests/` | pictures from the command line, windows out of sight, the check, the tests |
| `data/` | `foes weapons wear items worlds` and `game.json`: numbers, no code |
| `models/`, `shapes/`, `sounds/` | figures (`.glb`), weapons (`.res`), sound with its `CREDITS.md` |

## Adding

**A weapon:** a row in `data/weapons.json`, `"like"` the nearest one, with only what differs: `"greatAxe": {"like": "axe", "name": "Great axe", "both": true, "d": 24, "reach": 1.7, "cost": 9}`. `hand` decides how it is swung. Its shape is `shapes/<shape>.res`, a mesh with the hand at 0 and the point up y; until there is one it looks like the one it is `like`. In his bag: a row in `data/items.json` too.

**A foe:** a row in `data/foes.json`, `"like"` the nearest: `"greyWolf": {"like": "wolf", "name": "Grey wolf", "hp": 120, "size": 1.25, "tint": "8a8a92"}`. The first lines of the file tell every field. In play: `Foes.add("greyWolf", place, {"level": 5})`. Try it: `play="foe greyWolf 6; fight 20; foes"`.

**A beast with a body of its own:** a `.glb` in `models/` with the bones that `src/body/paws.gd` names and the movements `idle walk run bite hit death`; copy `wolf.glb.import` beside it under its name without the lines `uid`, `path`, `source_file` and `dest_files`; `check.sh`; `"body": "<file>"` in its row.

**A stroke:** its poses in `src/body/strokes.gd` (`TRACK`; the head of the file says how one is written, `craft/animation.md` how one is made good), its time and the moment it lands in `Fight.STROKE`, and its name in `STROKES`, `HEAVY` or `LEAPS` for the hand that swings it. For a skill alone the first two are enough: `Fight.skill("name", {"on": func(): ...})`. Look: `play="skill name; side 1.6,0.3,3.6; strip s 8,2"`.

**A movement from elsewhere** (Mixamo, Blender): into the `.glb` as an animation of that name; `hero.act("name")` plays it once, `src/body/man.gd` has `clip` for people. Its bones must carry the names in `models/import.gd`.

**A key:** a row in `Hands.KEYS`, a field beside it, and whoever reads it. For a board: `Ui.add(name, script, KEY_K, "Skills")`, nothing else.

**A land:** a row in `data/worlds.json`: `WORLD.md`. **A board:** a script that extends `UiPanel`: the head of `src/ui/panel.gd`. **A sound:** a line in `sounds/index.json`. **A thing:** a row in `data/items.json`.

**Another figure for the hero:** `models/hero.glb` with the same bones; its meshes are named in `data/wear.json`.

**A system of your own:** a folder in `src/` with a `kit.gd` that extends Node and has `step(dt)`; `"kit": "<folder>"` loads it, its `const IDEA := {"hero": ["class"]}` names the words of the idea file that it reads. It hears of the fight by signals and `Fight.his`, `Fight.theirs`; it changes nothing in the scripts above.

**Without the role-playing kit** (tried: the rest parses, plays and passes its tests): delete `game/src/rpg`, `game/data/rpg`, `game/tests/rpg_*` and `RPG.md`; nothing else names them but the last row in `TESTING.md`. Left in and not asked for, it is never loaded.

## Making another game of it

Change in this order and look after each (`run.sh looks=` or `play=`): the land (`world.kind`, then colours in `look`), the hero (`hero`: weapon, dye, speed), the foes and the goal, the title, the sound. All of that is `game.json`, no code. Then the numbers (`data/foes.json`, `data/weapons.json`), then the one new thing that makes it this game: a kit folder of its own, so that the starter's scripts stay as they are. Through his own eyes: `"view": "eyes"`; where he carries his weapon then is `SEEN` in `src/body/stance.gd`, the lens `WIDE_OWN` in `src/view.gd`.

## The feel is measured: keep it

He goes as in Skargard, compared key for key (2026-12-29): run 4.40 m/s, sprint 6.80, sneak 1.60, on guard 2.20, swim 2.90; jump 1.33 m high; dodge 5.5 m, 11.2 m/s at its quickest; the eye 5.9 m behind and 54 degrees wide, 45 with the bow drawn; the same stroke times; head, hands and feet within 1.3 cm. **Turn a number only because a player asked for it.** What was left out of Skargard: thrown spears and axes, two-handed swords, climbing.

No shake of the picture, the eye never turns by itself, a blow is felt by a held breath, a shove, a mark and its sound: `craft/fighting.md`.
