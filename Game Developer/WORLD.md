# The world of the Godot starter

One land is one row in `game/data/worlds.json`: a **kind** of world. Land, water, woods, town, sky, weather and light are made from its numbers and a seed when the game
starts, in 0.4 to 1.2 seconds. Nothing is laid by hand. **Another land for another game is another row, no code.** The calls a game makes of it stand at the top of
`game/src/world/world.gd`; what makes a world good to look at in general is in `craft/look-of-the-world.md` and `craft/light.md`.

## Look first

```
sh tools/play.sh worlds C:/folder                          every kind built twice, run about in and asked questions; a picture of each
sh tools/play.sh worlds C:/folder kinds=snow hour=20       one of them, in the evening       (W=3440 H=1440 before it for full size)
FLAGS="--rendering-method gl_compatibility" sh tools/play.sh worlds C:/folder kinds=meadow      the low picture, as a phone and the web get it
```

The kinds there are: `meadow` (bright and green, a lake), `vale` (a town with four fields, a camp and three gates: the shape of an old role-playing game), `coast` (an
island in the sea), `autumn`, `desert`, `snow`, `dark_forest`, `flat` (an empty test ground). A game asks for one in `game/data/game.json`: `"world": {"kind": "vale",
"seed": 3, "hour": 10, "day_minutes": 20, "weather": "rain"}`. A held weather never changes; without it the days bring their own.

**Asking for a new land:** say what it feels like, its colours, what grows, whether it has water, and which hour is its best. Then copy the row that is nearest.

## A row

`"like": "meadow"` takes everything from another row that this one does not say itself, part by part. Places are `[x, z]` in metres from the middle; turns are degrees,
0 looks along +z and 90 along +x. Read `meadow` beside this table: it has every part but zones and gates, and `vale` has those.

| Field | What it does | Numbers that worked |
| --- | --- | --- |
| `size` | metres a side; the land goes on beyond it to be looked at | 640 for one place, 768 with a town and four fields, 256 to test |
| `land` | `base` height, `high` hills, `wide` how broad, `rough`, `dunes`; `edge`: `"hills"` (`rim` high, `rim_wide`), `"sea"` or `""`; `margin` where the edge begins; `back` the mountains behind | hills of 9 m, 170 m broad. More than 12 m is tiring to run in |
| `ground` | how much `sand`, `snow`, `heath`, `bare` everywhere, 0 to 1 | `bare` over 0.15 looks worn out |
| `woods` | `much` of the land is wood, `wide` a grove, `rim` trees on the edge, `reach` how far a tree keeps its fine shape, `far` which trees stand on the hills beyond | meadow 0.40; dark forest 0.78 with `reach` 0.55, or the card cannot |
| `colours` | each kind of ground, two to four colours that lie mixed | near each other: the mixing makes the life, not the contrast |
| `grass` | `much`, `high`, `flowers` | |
| `lakes` | `at`, `r`, `deep`, `turn` (its shape) | deeper than 1.4 m he swims |
| `roads` | `from`, `to` a place's name or `[x, z]`, `by` on the way, `wide`, `kind`: `earth`, `gravel`, `cobbles` | 2.6 to 3.4 m; they bend by themselves round hills and lakes |
| `zones`, `gates`, `pieces` | below | |
| `sow` | what grows: rows of `what` (names and how often), `every` metres, `where` (`wood`, `edge`, `open`, `shore`, `water`, `lake`, `any`), `share`, `clump` (in patches), `size`, `tint`, `steep` (0.8: gentle slopes only) | a tree every 6.4 m in a wood, bushes at the edges, one great tree in the open every 74 m |
| `light` | below | |
| `season`, `sun_high`, `weather`, `water`, `stone`, `leaf`, `beach` | `sun_high` under 1 for the north; `weather` a list of chances, or one list for each season | |
| `start`, `start_turn` | where he stands first, and which way he looks | **choose it by looking.** The first picture of a game is this one: something great in it, a way into it, no trunk before the eye |

A mistake in a row is said in words when the game starts. The land is kept in `user://world` after the first time and made anew when its numbers change.

## Zones, gates, and going from land to land

```json
"zones": [{"name": "amber", "say": "Amber Rise", "at": [198, -22], "r": 84, "level": [8, 12],
           "look": {"trees": 1.15, "autumn": 1.0, "tint": [1.1, 0.98, 0.8], "light": {"sun": [1.06, 0.98, 0.86], "mist": 0.1}}}],
"gates": [{"name": "sand gate", "say": "To the Dunes", "at": [306, 16], "to": "desert", "spot": "vale gate", "colour": "#ffcf8a"}]
```

- `look` changes the ground, trees (`trees` 0.3 a field, 1.9 a deep wood) and the air inside a zone; it goes over softly at an edge torn by noise.
- **Each zone needs one thing of its own that is seen from its border.** With the colours alone two green fields are one field.
- `World.zone(x, z)` gives the zone or `{}`; `World.spot("amber")` its middle; `World.room(near, r, reach)` level empty ground for a camp of beasts.
- A gate is an arch at the end of a road. `World.gate_at(hero.at)` says whether he stands in one; `World.go(g.to, g.spot)` builds the other land and gives the place where he
  comes out. The hour and the day go on. Both lands need a gate that names the other.
- Who wants to know that a new land stands: `World.on_built.append(callable)`. Who reads the land in a thread: `World.on_leave`, and wait there for the thread.
- Tried: 26 lands one after the other, nodes and memory the same at the end as at the beginning.

## A town, a camp, a house

A zone of `"kind": "town"` with `"town": {"houses": 24, "rings": [20, 37], "stalls": 4, "lamps": 7, "wall": "palisade", "wall_at": 60}` is built by `game/src/world/town.gd`: a
square of flagstones, a well, stalls, houses in rings with their doors to the middle, each on ground made level, none on a road. Named places come with it, each with a
spot before it and the way one looks out from it: `smith tailor herbs warehouse forge board gate` (`names` in the row changes them). `World.spots("house")` lists them.

`pieces` sets down one thing or a group anywhere: `{"what": "camp", "at": [22, 62], "turn": 200, "name": "camp"}`. Groups are in `GROUPS` in `town.gd` (`camp`, `store`): a list
of shape, x, z, turn. `"pad": [4, 3]` makes that much ground level under a piece. Something solid that is not in the row: `World.box(...)`, `World.wall(...)`, and `World.gone(it)`.

## Another tree, stone, house

1. **From the library, the quickest:** look at the sheets in `library/models/`, copy `spruce.glb` into `game/world/shapes/`, run `sh tools/check.sh` once (it takes new files in), and name
   it in `sow` or `pieces`. What it is made of, how far it is seen and what is solid are guessed (`game/src/world/taken.gd`). Tried with an oak, a spruce, a stone, a fern, flowers,
   a table and a house. What it guesses wrong is said by a line in `game/world/shapes.json`: `"table": {"solid": [[-0.9, -0.4, 0.9, 0.4]]}`.
2. **In code, for what is simple:** `game/src/world/grown.gd` makes the palms, cacti, dead trees, the palisade and the arch out of tubes and blades. A name ending `_1`, `_2` is
   another throw of the dice: four cacti for the work of one.
3. **From Blender:** `library/tools/sculpt/README.md`, then as 1.

Fields of a shape: `mat` (`tree`, `fir`, `palm`, `plant`, `bush`, `rock`, `thing`), `full` and `end` (metres: the fine shape, the last of it), `r` and `top` (solid round, how high) or `solid`
(boxes), `dome` (he can stand on it), `leafy` (it bends for him), `shade` (a crown's shade on the ground), `foot`, `lamp`, `doors`, `panes`, `smoke`.

## Light

The sun, the shade, the sky and the mist go by the hour (`DAY` in `sky.gd`, with the noon and the night above it). A row's `light` is **laid over** that, as factors: `sun`, `top` and `hor` (the sky
above and at the horizon), `fog`, `sky` (what falls into the shade), `ground` (what comes up from below), `air` (how thick: 1 clear, 3 a deep wood), `mist`, `shafts`,
`clouds`, `night`, `wind`, `lie` (snow on everything). Keep factors between 0.75 and 1.25: beyond that it is a filter over the picture, not light.

What this code taught us:

- **Shade is a colour, not less light.** The shaders add the sky's blue-violet to the shaded side; multiplying everything darker gave grey mud.
- **Light comes through leaves, never through snow or needles laden with it.** One switch for all trees made the snow trees yellow.
- **Stones take the land's colour**, near and far alike (`stone` in the row). Grey stones in a red desert look pasted in.
- **Under dark clouds the far hills must be darker than the gap at the horizon.** With the same colour for both, mountains stood white against a slate sky (`weather.gd`).
- **A mirror made from the picture does not know what a trunk hides.** The bright sky came in there as a white patch in the trunk's shape; the water now takes what is
  seen beside the trunk (`water.gdshaderinc`).
- **Stones are sunk by the lowest ground round them**, not by the ground in their middle, or they hang over every slope.
- **Smoke from one roof in three.** From every roof it stood like pillars over the town.
- **Patches of ground end torn, never round**, and none begins right at a shore: there it is sand that ends the grass.
- **What comes between the eye and him thins out in dots** (`FADE`), so the eye never has to jump forward. It costs nothing.

## What it costs

At 3440 by 1440 on an RTX 5070 Ti, the full picture by day, in thousandths of a second for the card. The parts were switched off and on in turn within one run, and the card was
never surely ours alone: the runs begun with it under 25 % busy are used, and a part may still be a millisecond wrong. In other runs, with the card
busy, the same places took 14 to 29. The world's own code takes 0.3 ms a frame. Rain, snowfall and night were looked at, not measured.

| Where one stands | All of it | Shadows | Grass and small things | Drawn line, shafts, hollows | Smooth edges |
| --- | --- | --- | --- | --- | --- |
| `dark_forest`, thickest place | 10.9 (90 a second) | 2.8 | 2.9 | 1.9 | 1.8 |
| `autumn`, two spruces before the eye | 11.1 | 1.5 | 2.3 | 1.1 | 1.7 |
| `vale`, in the Ashwood | 9.2 to 10 | 2.1 | 3.2 | 1.8 | 2.0 |
| `vale`, on the square | about 7 | not measured clean | | | |
| `meadow`, at the start | 8.5 (118) | 1.5 | 2.6 | 1.2 | 1.5 |
| `coast` | 6.0 | 0.7 | 2.6 | 0.6 | 1.2 |
| `snow` | 6.5 | 1.6 | 1.4 | 1.2 | 1.3 |
| `desert` | 5.4 | 0.6 | 2.8 | 1.6 | 0.7 |
| `flat` | 4.1 | 0.3 | 2.1 | 0.6 | 0.2 |

What is left when all these are taken away is the sky, the land and above all the trees near the eye: a spruce a few metres off fills the picture with cards that lie over each other.

`game/src/world/pace.gd` draws coarser by itself when a frame takes longer than 13.5 ms, one step at a time down to two thirds, and finer again when there is room; letters and boards stay
sharp. The setting is `Save.settings.fine` (0 by itself, 1 always whole, 2 and 3 coarser). A test draws whole unless it says `pace=1`.

**When a land is too heavy, in this order:** `woods.reach` down (0.55 took about a third off the dark forest, measured on a busy card, and is hard to see), trees further apart in `sow` and a little larger, `grass.much`, then the drawn line
(`Ink`). Shadows last: they carry the picture.

Questions, in millionths of a second each: `height` 0.5, `water` 1, `push` 1, `floor_at` 1.5, `normal` 2, `ground` 4, `clear` over 6 m 6, over 30 m 23. A hundred beasts that ask
`height`, `push` and a short `clear` every frame take 0.8 ms; ask the long `clear` now and then, not each frame.

## The low picture: phones, the web, weak computers

Chosen in the settings ("Few, for a weak computer", from the next start) or by itself where Godot runs its Compatibility renderer, which is all the web has. `Shade.low` is the switch. The same land, colours, day,
weather and town. **What is lost:**

- shadows thrown by things: left are the crowns' shade on the ground and a soft dark round under whoever walks
- the drawn line, shafts of light, the darker hollows
- the mirror of the shore and seeing down into the water; it still takes the sky's colours
- all lamps and fires but the three nearest; their smoke
- three quarters of the grass, and the small things in it; the fine shape of trees (their leaves are larger and fewer); how things melt from one shape into the next

It draws 0.7 to 0.9 million triangles in 140 to 250 calls at 412 by 915, 2 million at 1600 by 900. **Not tried on a real phone or in a browser**, only in that renderer on this computer.

**The trap in it:** the Compatibility renderer reckons in the colours of the screen, the full one in linear light. The same shader came out much too dark. `Shade._lower()` rewrites every shader for it: no
engine light, our own sum, turned to screen colours at the end. So **make every material by `Shade.file(path)` or `Shade.make(...)`**, never by `load()`, and keep `NORMAL` and the name `vW` (the place in the
world) in a new shader.

## Handing it out

- An export must take `*.json` and `*.txt` with it (Export, Resources, "Filters to export non-resource files"), or there are no kinds of world and no shapes.
- A new value that all shaders share must stand in `project.godot`, `[shader_globals]`, and in `game/world/shader_globals.txt`, the list of ours.
- Shapes and pictures in `game/world/` are our own (Skargard, 2026): no credit is owed. 14 MB of shapes, 2.5 MB of pictures. Shapes no row names may be deleted, with their line in `shapes.json`.

## Not made

Caves and insides of houses (doors are shut), cliffs that hang over, rivers, a sea that freezes, several floors of land. Skargard has most of these; they were too bound to its islands.
