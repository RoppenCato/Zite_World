# The role-playing kit

An old-school role-playing game played alone: a town, fields of beasts by level, six classes, skills on keys, loot in colours, a forge, quests on a board. `"kit": "rpg"` in the idea file switches it on; without that word nothing of it is loaded. Why it is the way it is, and in what order to build: `genres/old-school-rpg.md` in Baldr.

**Begin:** copy `game/data/rpg/idea.json` over `game/data/game.json`, or `node tools/concept.mjs --spec concepts/examples/old-road.json --folder ...` in Baldr. The world must be one with a town in it (`vale`).

## What stands

| | |
| --- | --- |
| Fields | Camps of beasts laid out by a seed, raised when he comes near, back a while after their last one fell, never within 30 m of him or before his eyes. Champions, a rare one, a boss with a name |
| Fighting | The starter's own blows. The kit reckons the damage (`rules.gd`) and gives every skill kind its deed, light and sound. At most two strike at once |
| Skills | 72, on keys 1 to 8, with waiting time and mana. Kinds: strike, sweep, dash, shot, volley, burst, dot, buff, heal, call, passive |
| Loot | 17 kinds, 5 rarities, 8 properties, stones for sockets, 14 pieces with a name. It lies in the colour of its rarity; it comes to him as he walks by, or with E |
| Town | Smith, tailor, herbs, warehouse, forge, gate, guide, notice board; people who walk about. E speaks |
| Falling | He lies three seconds and stands again at the way into the field, or in the town with E. A twentieth of his gold, nothing else |
| Boards | Tab bag and character, K skills, L log with the book of beasts; stall, forge, warehouse, gate, class at the people. A quest shows at the side only when he tracks it |

## How it hangs together

`main.gd` loads `src/rpg/kit.gd` and calls `rpg.step(dt)` once a frame, last of the game's own parts. No part has a `_process` of its own.

| File in `game/src/rpg/` | What |
| --- | --- |
| `kit.gd` | Sets everything up; hears of every blow (`_his`, `_theirs`), every fall (`_felled`), a level, a landing in another land |
| `rules.gd` | The rules as pure sums: the same as `rules.mjs`, held against it by a test |
| `sheet.gd` | Who he is: class, level, points, what he wears and carries. This is what is saved |
| `loot.gd`, `trade.gd`, `quests.gd` | What falls; buying, selling, forging, sockets, flasks; the board |
| `zones.gd`, `field.gd`, `herds.gd` | Where camps lie; who stands there and who is back when; making living foes of them |
| `powers.gd` | What a skill does, by its kind. All his damage goes through `strike()` or `reckon()` |
| `named.gd` | What the pieces with a name do. A power that is not built is not written on the card (`WORKS`) |
| `shine.gd`, `figures.gd`, `pet.gd`, `drops.gd` | Light; the bodies made of simple shapes; one he has called; what lies on the ground |
| `town.gd`, `things.gd`, `boards/` | The people; cards for a piece or a skill; the boards |

The first four rows but `kit.gd` know nothing of figures or the screen, so a whole evening of them is tested in seconds.

## Changing it by data alone

**Where the numbers live.** In Baldr the source is `genres/rpg/`; `node game/data/rpg/numbers.mjs` copies it here and writes `answers.json` for the test. **In a game made from Baldr that folder is not there: then the files in `game/data/rpg/` are the source**, and the same command only writes the answers anew. Never change a copied table here while `genres/rpg/` exists; it would be written over.
These are the kit's own and never fetched: `arms`, `bodies`, `looks`, `lands`, `folk`, `idea`.

| To change | Where |
| --- | --- |
| A class | `classes.json`: health, mana, stats, weapon, where its points go. Its colour: `looks.json`, `classes` |
| A skill | `skills.json`: power, mana, wait, targets, level. How it looks and moves: the same id in `looks.json`. A new one is a row in each, as long as its kind is one of the eleven |
| A beast | `beasts.json`: level, way of fighting, body, zone. Its look: `bodies.json`, `bodies` for all of a sort, `kinds` for one (size, tint, `light` for a brighter one, `marks`: tusks, scars, stumps, so far with places on the boar only) |
| How hard, how long | `CURVE.hit` in `rules.mjs`, `minutes` in `levels.json`; then `node check.mjs --fit` beside them, which works out the rest of `levels.json`, then `numbers.mjs`. `rules.gd` reads the table and needs no change |
| A zone | `zones.json`: levels, beasts, size, back. Which land it lies in: `lands.json` |
| A shop | `shops.json`: kinds, prices, how often the stall changes. Who stands there and what they say: `folk.json` |
| A weapon's look | `arms.json`: shapes from plain to fine; a piece takes a finer one with every twelve levels and each rarity. `set` changes the row of `weapons.json` for it |
| A new shape | Baldr's `library/tools/sculpt/to_shape.gd` makes one of any weapon in `library/models/arms/`; put it in `game/data/rpg/shapes/` |

A name in a save that the tables no longer have is told once and passed over.

## Testing

From this folder. All out of sight and silent.

```
sh tools/check.sh                                                               every script parses
T=60 sh tools/play.sh rpg_play C:/pics file=res://data/rpg/idea.json to=4       a bot plays from level 1 to 4
T=60 sh tools/play.sh rpg_ways C:/pics file=res://data/rpg/idea.json            gate, save, fall, recall, full bag, named pieces; only=boss from=5
W=1920 H=1080 T=90 sh tools/play.sh rpg_look C:/pics file=res://data/rpg/idea.json only=field,fight,great,town,loot,boards
godot --path game --headless --script res://tests/rpg_rules.gd                  the rules against rules.mjs
godot --path game --headless --script res://tests/rpg_sheet.gd                  the sheet, trade, quests, fields
```

`rpg_ways` is one of `tools/all.sh`; without the kit it passes at once. `rpg_play` takes `class=kindler from=5 to=7`, `guard=0` (it never raises the shield), `pics=1`. It presses the real keys: fells, gathers, learns, wears, sells, buys, forges, takes quests, saves, loads, and tells the minutes of each level against `levels.json`. `rpg_look only=fight skill=sunfall` photographs one skill, `plain=1` the plain blow, `side=1.3` from the side, `only=stand` counts how often each beast really strikes.

## What the bot measured (2026-12-29)

| | |
| --- | --- |
| Level 1 to 4, warden | 6 to 8 minutes; the tables say 11.5 |
| Level 5 and 6, all six classes | 5.7 to 8.2 minutes; the tables say 11 |
| One beast after another | 3.6 to 6 s, of it a fight 25 to 50 %, the way 50 to 73 % |
| Falls in ordinary fields | None. Least health seen 29 % |
| Old Grubsnout at level 5 | 87 s, four flasks, least health 27 % |

It never stops to look, so a person will be slower. If the beasts are too tame, `CURVE.hit` is the number.

## Stand-ins

- **Beasts:** 13 of 52 have a look of their own, those of the first fields. The others are one of nine bodies, sized and tinted. `library/models/beasts/` in Baldr has more.
- **Clothes:** one tunic, dyed by the metal of the piece; helms, gloves and rings are not seen on him.
- **The staff** is swung as a sword is: with the spear's thrust its foot went through his back. A movement of its own would be better.
- **The bow** in a skill: the arrow flies while he only lifts his arm. The plain shot has not been looked at with the kit on.
- **Gems** share one picture. A weapon or a shield is pictured as the shape he carries: after a new shape in `arms.json`, `python game/data/rpg/pictures.py <shape>`, then `sh tools/check.sh`.

## Not built

- Hired helpers (`helpers.json`) and pets he owns: only what a skill calls goes beside him. The market and the caller's way of fighting (`beasts.json`).
- Two named powers: Brine's Boots, No Crown. Their cards say nothing of it.
- Eight zones of 17 lie in no land yet: `saltmere`, `drowned_chapel`, `highstair`, `frost_pass`, `ember_waste`, `glass_mines`, `pale_crown`, `last_stair`. So there is no second town.

## What nobody has felt or heard

Nobody has played it by hand. The weight of a blow, the sounds, whether one wants to fell one more camp, the time to read a drop: all unjudged. Levels from 9 on, every boss but the first, and most skills above level 10 have not been played even by the bot (their kinds have been tried). Frame time was not measured with the kit on. Not tried on a phone.
