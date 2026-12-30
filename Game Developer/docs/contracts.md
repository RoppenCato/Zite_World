# Zite World: who makes what, and what they promise each other

Read by everybody who builds here, with `design.md` (names, places, numbers) and `..\..\Zite World-brief.md` (Robin's words). Owner: Roland, GD. What is written here holds; whoever needs it otherwise asks Roland, GD first.

## 1. Who owns which files

One owner a file. Need something in another's? Ask them, or ask Roland, GD; never edit it. Tiny faults that stop everybody (a line that does not parse) may be mended by whoever finds them, with a word to the owner.

| Who | What | Files (under `game/` unless said) |
| --- | --- | --- |
| **Roland, GD** | the whole, `main` and pushing, sound in the game, balance at the end | `src/main.gd bus.gd models.gd data.gd save.gd snd.gd shot.gd`, `src/world/zones.gd`, `data/zones.json`, `docs/`, `tools/` |
| **Ross** | the land as data: heights, zones, water, roads, what grows where, the map picture | `../tools/worldgen/`, `world/land/` |
| **Keith** | the land as seen: ground, grass, plants, water, sky, light, weather, glow, all shaders for figures and things, frame rate | `src/world/` (not `zones.gd`), `shaders/`, `world/` (not `land/`, `places/`) |
| **Chuck** | hubs, the city, lairs, ruins, landmarks: where every building and prop stands; since Robin's first hour the bags, the comparing, the quest windows and the pointers too | `world/places/`, `../tools/places/`, `src/world/places.gd` |
| **Norm** | rules, stats, abilities as numbers, items, loot, talents, levels, the sheet, the balance bot | `src/rules/`, `data/` (`classes abilities talents items trinkets goods curves mobs bosses`), `tests/rules*.gd` |
| **Neil** | the hero in the hand: keys, eye, movement, body, targeting, swing timer, casting, what every ability does | `src/hero.gd hands.gd view.gd`, `src/body/`, `src/combat/` |
| **Curt** | mobs and bosses: where they stand, their minds, specials, lairs' fights, their figures and movements in the game | `src/mobs/`, `data/spawns.json` |
| **Glenn** | everything on the glass | `src/ui/`, `ui/` |
| **Stan** | every effect | `src/fx/`, `shaders/fx/`, `data/fx.json` |
| **Vera** | the Book of Beasts, the great map | `src/ui/beasts*.gd map.gd map_*.gd` |
| **Hugo** | the page on which Robin plans talents and spells (`Plan.bat`) | `../tools/planner/`; his wishes land in `../docs/plans/` |
| **Dale** | people, quests, trainers, sellers, waystones, mounts, falling and rising | `src/folk/`, `data/npcs.json quests.json shops.json` |
| **Percy, AD** (a studio) | hero, armour, weapons, mobs, bosses, people, mounts, nature, buildings, icons, map ornaments | delivers in `Art Director/out/<name>/`; Roland, GD copies to `models/`, `ui/icons/` |
| **Melvin, SD** (a studio) | music, all sounds | delivers in `Sound Director/out/<name>/`; Roland, GD copies to `sounds/` |

## 2. How we work

- Each builder has a git worktree: `sh tools/team.sh new <name>` made it, `.claude/worktrees/<name>/Game Developer`. Work there only. Commit by path, small and often; `sh tools/team.sh land` puts it on `trunk` (it takes in the others' work and runs the check). Land at least after each part that works, so that others can use it. Never push, never touch `main`.
- Commit messages: from a file (`git commit -F`), ending with `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`. The repo is public: nothing private, no name or art or sound of a real game.
- **The game always runs.** A half-made part stands behind a stand-in. Before landing: `sh tools/check.sh`, then the game itself run once (`sh tools/run.sh play="secs 2; snap a" out=<folder>`), its output searched for `SCRIPT ERROR`, and the picture looked at.
- Tests run silent and out of sight (`quiet=1`, which the tools set). At most two Godots or Blenders each; `tools/gate.sh` waits for a place by itself. Never touch Robin's saves, never stop a program you did not start.
- After a new `class_name` or a new model: `sh tools/check.sh` (it imports).
- GDScript here is strict: a variable whose type is guessed from a Variant is a fault. Static variables outlive a scene: set them back in `start()`. Numbers from JSON are floats: `int()`.
- No part has a `_process`; `main.gd` calls `tick`. Never shake the eye, never turn it by itself, no flash over the whole picture.
- Read before your part: `C:\dev\Baldr\engines\godot.md` and the pages named in your brief. What Baldr has (`C:\dev\Baldr\library`, `genres`, `craft`) is copied, never changed there.
- Say in your report what you looked at yourself, what you only ran, and what nobody has seen.

## 3. The code's promises

The skeleton is in the repo; its first lines in each file say what others may call. `Bus` (signals), `Unit` (whoever has health), `Combat`, `Mobs`, `Fx`, `Rules`, `Sheet`, `Items`, `Loot`, `Talents`, `Folk`, `Quests`, `Zones`, `World`, `Look`, `Models`, `Snd`, `Save`, `Ui`. Signatures there are added to, never changed.
Order each frame (`main.gd`): hands, eye turned, `Combat.tick`, hero, `Mobs.tick`, `Folk.tick`, `Fx.tick`, `World.step`, eye placed, sound, glass.
The starter's own `Fight Foes Foe Arrows Bag Aim Idea Goal Edge` go away: Neil takes them out as `Combat` takes over (with Curt and Glenn told).

**Who asks whom.** Neil's `Combat.use("m_fireball")` asks `Rules.numbers` (cost, cast, harm), plays the hero's movement, calls `Fx.play("m_fireball_cast")`, `Snd.play("m_fireball_cast")`, reckons in `Combat.harm`, tells `Bus.hit`. Glenn draws the number from `Bus.hit`; Dale counts the kill from `Bus.felled`; Norm's sheet takes xp and loot from `Bus.felled`.

**Mobs and the fight** (Curt and Neil, 2026-12-30). Mobs strike by `Combat.harm(mob, Combat.hero, amount, {"id", "school"})`, before armour; `Combat` lowers hp, sets `dead`, counts down everybody's auras, tells `Bus`. Aura kinds: slow root stun silence dot fear frog. `Combat.shove(unit, to, secs, up)` carries somebody. `Mobs.corpse(at, reach)`, `Mobs.take(unit)`, `Mobs.under(from, dir)`. What minds need: `data/minds.json` (Curt's), by the same ids as `mobs.json`. Coins at once, things lie on the body until taken; xp from `Bus.felled` by the sheet.
**Marks**: a line begins at `at` and goes `long` along `yaw`, `wide` broad; a cone's `wide` is its whole angle. An effect's handle: `stop move turn reach(from, to)`.

**Test handles** (`play=` in `src/shot.gd`, Roland, GD): `cls warrior|magician`, `lvl 40`, `gear 40 epic`, `learn all`, `use <ability>`, `target <mob>`, `mob <id> <metres> [level]`, `boss <id>`, `zone <id>`, `hub <id>`, `area <id>`, `hour 21`, `board <name>`, with the starter's own `secs`, `snap`, `tp`, `go`, `look`, `side`. Each owner gives the static function it needs.

**Robin's additions of 2026-12-30** (drops on the ground, crafting, bags, scrolls, elixirs, diving, the little dragon, the Book of Beasts, weather): the promises stand in `additions.md`.

## 4. Data

Tables are `data/<name>.json`, read with `Data.table`. `_` begins a note. Ids from `design.md`.

- **`abilities.json`** `{"m_fireball": {"name", "cls", "school", "icon", "great": false, "kind": "swing|instant|cast|channel|passive", "aim": "foe|self|place|round|cone|line|free", "range": 30, "min_range": 0, "cast": 2.0, "wait": 0, "shared": true, "ranks": [{"level": 1, "cost": .., "min": .., "max": .., "dot": .., ...}], "text": "... {dmg} ... {dot} over {for} s"}}`. What a kind needs more is Norm's and Neil's to agree; numbers in the table, deeds in `src/combat/abilities/<id>.gd` or by kind.
- **`mobs.json`** `{"green_slime": {"name", "race", "way": "melee|ranged|caster|charger|ambusher", "hp": 1.0, "dmg": 1.0, "armour": 0, "swing": 2.0, "reach": 1.5, "run": 4.6, "see": 11, "r": 0.5, "tall": 1.0, "scale": 1.0, "loot": "slime", "special": {"id", "every", ...}, "resist": {}, "pack": 1}}`: hp and dmg multiply what `Rules.mob(level)` gives. Norm keeps the balance numbers, Curt adds what his minds need.
- **`bosses.json`** the same and `"acts"`, `"line"` (what he says), `"lair"`, `"trinket"`.
- **`items.json`** the kinds, tiers, names, joint names, stat shares; **`trinkets.json`**, **`goods.json`** (junk, food, potions, quest things). Each trinket has `"does"`: what changes, in words the card shows, and an id that Combat or Rules reads.
- **`fx.json`** `{"m_fireball_hit": {"scene" or "kind", "school", "scale", ...}}`.
- **`npcs.json`** `{"id", "name", "words" (what he is), "hub", "x", "z", "yaw", "model", "tint", "does": ["quests","train","sell","inn","stable"], "say": []}`; **`quests.json`** as in `src/folk/quests.gd`; **`shops.json`**.
- **`zones.json`** where everything is. x east, z south, metres.
- **Sounds** `sounds/index.json`; ids as the effects': `<ability>_cast`, `<ability>_loop`, `<ability>_hit`, `<mob>_call`, `<mob>_attack`, `<mob>_hurt`, `<mob>_death`, `ui_<what>`, music `music_<zone or hub>`, `music_<zone>_fight`, `music_boss_<n>`, `music_title`.

## 5. The land's files (Ross writes, Keith reads), `game/world/land/`

`size` 3072 m, `n` 1537 points a side, 2 m apart, row 0 is the north edge (z = -1536), column 0 the west.
- `height.bin` float32 n x n, metres; sea level is 0.
- `water.bin` float32 n x n: the water's face where there is water within 6 m, else -1000. Rivers slope with the land. `flow.png` RG: which way it goes and how fast.
- `ground.png` RGBA8 1537: weights of grass, path, rock, sand; `ground2.png` RGBA8: snow, mud or moss, paving, special (crystal ground, ash, dark grass by zone).
- `tint.png` RGB8 1537: the painted colour of the ground as a whole, alpha: how thick grass grows. It makes the land look painted: big soft washes, warm on sunny shoulders, violet in hollows.
- `zone.png` L8 1537: number of the zone in `zones.json`, borders wandering softly; `edge.png` L8: how far from a border.
- `plants.bin` with `plants.json`: for every model id its places, sorted by blocks of 64 m: float32 x, y, z, yaw, scale, tint. `plants.json`: `{"models": {"nature/sunblossom/oak_a": {"far": 220, "solid": 0.5, "blocks": {"12_30": [first, count]}}}}`.
- `grass.png` RGBA8 1537: which grass, how high, which flowers, how many.
- `map.png` 2048: the land painted from above for the small map; `maps/` the painted pages of the great one with `maps.json`; `roads.json` lines; `spots.json` level places found for camps, lairs, waystones, herbs, chests: `{"id", "kind", "x", "y", "z", "yaw", "r"}`.
- `places/<hub or lair>.json` (Chuck): `{"things": [{"m": "town/aurenhal/house_a", "x", "z", "y" (over the ground, 0 when not said), "yaw", "s", "solid": "box|round|no|walk", "light": {...}}]}`. Ross levels the ground there first (`flat` list in `tools/worldgen/`).

## 6. Models (Percy, AD delivers), `game/models/`

`.glb`, metres, y up, looking along +z, standing on y = 0, vertex colours (COLOR_0, linear), no textures. **The colour's alpha is 1 for what is lit and goes to 0 for what shines by itself.** Smooth, soft shapes with clear outlines; light and shade painted into the colours gently (lighter above, cooler below).

| Folder | Names | Triangles, about |
| --- | --- | --- |
| `hero/` | `hero_m`, `hero_f`: the starter's bones (Mixamo names) and all movements; meshes `body`, `face_1..4`, `hair_1..6`, `beard_1..4` (m), underclothes | 14k with hair |
| `armor/` | `warrior_00` ... `warrior_12`, `magician_00` ... `magician_12`: meshes `head_m head_f shoulders_m ... feet_f` on the hero's bones | 10k a whole set |
| `weapons/` | `<kind>_<tier two digits>`: grip at the origin, the length along +y, the edge along +x; an empty node `tip` | 1.5 to 4k |
| `mobs/`, `bosses/` | the ids; skeleton and movements `idle walk run attack attack2 cast hit death` and what the special needs, named after it | 6 to 12k; bosses 15 to 40k |
| `folk/` | `villager_m_1` ... and by hub (`forester`, `dwarf_smith`, `desert_trader` ...), on the hero's bones, movements `idle talk work sit` | 10k |
| `mounts/` | the ids; `idle walk run jump`, a node `seat` | 10k |
| `nature/<zone>/` | trees, bushes, rocks, plants, ruins | trees 2 to 6k, rocks 300 to 1.5k, small plants 50 to 300 |
| `town/<hub>/`, `props/` | walls, houses, towers, gates, stalls; barrels, lamps, banners | 1 to 12k |
| `land/` | the Zite, the isles, the great mountains far off | 5 to 40k |

Static ones come through Godot's own importer (it makes the far shapes by itself). The hero and his armour go through `models/import.gd` (as the starter's `hero.glb`).
Icons `ui/icons/<id>.png` 128 x 128, the picture to the edge, no frame, readable at 40 pixels: every ability, talent, item model, trinket, potion, mount, junk thing, aura.

## 7. Budgets

60 frames at 3440 x 1440 on Robin's computer with room to spare (12 ms), and 60 at 1920 x 1080 on a middling card with "low". In sight: 40 mobs, 60 effects, 3 million triangles, 4000 draw calls at the most. Loading under 15 s. The game's folder under 600 MB.
