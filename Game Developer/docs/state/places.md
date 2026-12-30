# Places: the hubs, the city, the lairs, the wild

Owner: Chuck. How everything built stands on the land, and how it is changed. The names of the models: `docs/town-ids.md`.

## What there is

- `game/world/places/<id>.json`, 40 files: ten hubs, nineteen lairs (named as in the design), `dawn_stair`, `ways` (bridges, signposts, milestones, shrines along the roads), `wild_<zone>` (camps of those who live there, two castles, the city of the dead, the abbey, small wonders).
- `game/src/world/places.gd` (`Places`): reads all of it at the start, gives `World` every solid and every floor one can step on, draws many of one thing in one go, near ones finer, lights the lamps that are near, moves what turns or floats.
- `main.gd` starts it (`Places.start`) and tells it the time (`Places.tick`).
- **Footpaths:** a hub's `"trod"` says where the grass is worn away and the road's own earth lies (`"earth"`: where it is taken from). `Places` changes the land's maps in the memory alone; under tents, rugs and stalls no grass grows either (`OPEN`). The map has a point every 2 m, so nothing finer shows.
- **The squares** (Roland, GD: "the squares are bare"): `tools/places/squares.py` sets small groups about the middle of nine hubs (Hearthglade has its fire) that tell something (a cart being unloaded, a game of chess left standing, nets and fish, a cat on the crates), tubs of flowers round the lamps, green in the joints of the paving; round Aurenhal's Zite a ring of stalls, seats and banners. A new group: one line in `STORIES`; where it goes: one `S.tell(...)` in the hub's layout, which finds the room by itself.
- **Aurenhal's market** (by the south gate) holds what a hero needs every day, all within 40 m of the waystone: messenger, bounty board, both smiths, apothecary; tailor and stables 46 and 56 m (Roland, GD). Teachers, library and castle stay up on the hill. The round of the five was 1864 m, now 216 m.
- Who stands where: `"spots"` in a hub's file; `Places.spot(hub, word)` and `Places.turn(hub, word)`.

## How a place is changed

Never by hand in the JSON: it is written by the scripts in `tools/places/`.

```
python tools/places/hubs1.py millbrook        hearthglade, millbrook         hubs2.py: the seven others      aurenhal.py: the city (9 s)
python tools/places/lairs.py gloop_grotto     the lairs                      wilds_lay.py sunblossom: the wild of a zone (4 s)
python tools/places/dawn_lay.py               the Dawn Stair                 stalls.py millbrook: where in a town a stall has room
python tools/places/ways.py                   bridges and signposts          make.py <word>: builds stand-in models again
python tools/places/walk.py                   walks all 80 ways of the land through all that stands and says where he is stopped
python tools/places/his.py [folder]           after every drop of Percy, AD: walls, floors, size and chimneys of his models, read from their shapes, into kit.json; then the layouts again
python tools/places/fit.py C:/sheet.png stiltmere [folder]    draws where a shape (red) and its walls (blue) do not agree
python tools/places/compare.py [folder]       how his sizes differ from the stand-ins'
python tools/places/overlap.py                which of the land's plants stand inside a thing of mine: writes cut.json, and Plants leaves them out. After every bake and every new layout, last
python tools/places/eye.py                    what hangs or stands before the eye that follows him: along every written way, by the roads into a hub, and before every person
python tools/places/make.py props/cat         makes my own small pieces again (small.py: cats, chess table, mugs, snow folk, ice lantern, fruit crates, flower tubs); then his.py
```

Each layout prints what floats, what sinks, whose door is blocked and which spot cannot be reached on foot, and draws a picture from above into `tools/places/out/`.
**When the land is baked anew, run all of them again** (three minutes): the heights go in by themselves.

## A line of a file

`m` model, `x z` where, `yaw` radians, `y` over the ground or `Y` over the sea, `s` size, `sx` width, `spin` [axis, speed], `bob` metres, `say` words on it, `lean` how much it rises for each metre towards its front (bridges between uneven banks), `beam` the lighthouse, `solid` "no".

## Is everybody reached?

`W=640 H=360 T=1300 MOST=1260 sh tools/play.sh errands C:/folder hubs=saffra,gullsrest` walks him by the real keys from the start of a hub to everybody who stands there; `to=inn` one alone, `see=1` a picture of each, `trace=1` every step.
`plain=1` goes as a person does: W held from start to end, the look turned gently towards a point ahead, no leap; three times, on the line and 0.35 m to each side of it. For every new stair: `hubs=hearthglade to=nest plain=1`.
The ways it walks are written by the layouts into `tools/places/ways/<hub>.json` (in the repo, with a mark of the layout they belong to; round the land's own trunks and rocks too). No ways, ways of an older layout, a place no way leads to, a hub where he reached nobody: each is a fault. At its end stands how many of how many he reached. `play.sh` shows the first 60 lines only: the numbers of each town and the sum stand in `<folder>/errands.txt` (`grep reached`).

## Rules that hold

- Behind him who arrives (`hub <id>`: 9 m south of the middle, looking north) no lamp, post or trunk stands within 6 m to each side: `Square` moves the lamps aside by itself.
- Between somebody and the eye of him who stands before him there is no lamp, tree or flag: `Lay.open_eyes` sees to it for every hub; flags over a street hang higher than 5 m.
- **A ruin made again** (six by Percy, AD, drop 37): copy the file, run `his.py`. Its walls are new, but the dice of the layouts go on falling by the footprint it was laid out with (`LAID` in `lay.py`), or half a coast moves for one wider rib. What hides something goes last of all (`gone` in `lairs.py`, `hide` in `overlap.py`). In the hollow tree the wall runs along the fronts of the roots (24.1 to 25.2 m from the middle, the floor ends at 24): nobody gets behind one.
- **Straight to whom he sees**: `python tools/places/straight.py millbrook [x,z]` goes from the waystone, the square and every person straight to every other and tells where he sticks, and on what. A corner of a fence catches, a straight fence lets him slide along: so the corners of Millbrook's gardens and of the sunflower field are open (`Lay.away`, last of all, so that the dice of the others stay). The barn there is shut with a hurdle: open, it caught whoever went to the Humming Meadow.
- **The tailor and the scribe** (Robin's additions, 2): spots `tailor` and `scribe` in the nine towns from Millbrook on, set by `tools/places/stalls.py` last of all, so that nothing else in a town moves. `python tools/places/stalls.py millbrook` seeks room for such a stall: level, off the roads and written ways, 5 m free before it, nobody's straight way through it, seen from the waystone. Lanternroot's and Aurenhal's tailor keep their houses and have a loom beside them. The roof is the town's own (`town/<hub>/booth`).
- **The Dawn Stair** (Robin's additions, 6): place `dawn_stair`, laid by `tools/places/dawn_lay.py` along Ross's way of that name and on his heights: run it again when he has moved either. Every step leans with the ground across the way and lies with its whole top above it (it moves aside or is a smaller one where it could not); the last four and the landing carry him, the others are only seen. A place's `paved` ([x, z, r], `L.paved` in its script) makes the land there paving and bare: no loose stone and no blade comes up through a slab. Spots: `foot`, `rest_1` to `rest_4` (the shrines), `top`, and before each crystal `great`, `fire`, `frost`, `thunder` (one stands there and looks at it). `Places.where("ruins/goldsands/dawn_great")` tells where a crystal itself stands. All four stand there dead; `Places.wake(id)` puts the whole model in its place, lit, with its lamp, marks and movements, and gives it back (`wake(id, false)`: the whole, still dead); `Places.doze(id)` undoes it. Dead, the round sign at a small one's foot has pale strokes with a little light (`Places._signed`, so that one reads from the gate what it wants), and each is turned towards him who comes up. Who has lit them is the quest's to know.
- **Frame time** (2026-12-30, 3440x1440, high, `frames` eight ways round; ms on the card, budget 12). The card was never quite free; the first number is the run with only one tiny window beside it at the end, the others had two small games beside them: Dawn Stair 4.9 (5.8, 5.9), Millbrook 7.8 (8.9, 9.1), Aurenhal 7.6 (8.7, 8.9), **Lanternroot 12.0 (13.9, 14.0): on the budget**. In one run there, one part after another left out: all 14.5, without the sun's shadows 7.0, without the plants 9.6, without what is built 12.9, without the grass 13.3, without the lamps 14.2. So the town is not what is dear there but the wood in the sun's shadow (Keith).
- **Boards over water**: the solid of a board, a deck or a jetty is 2 cm longer than its picture at each end, so that one lies over the next; edge to edge, who stood still on the seam fell through. A way of boards ends in line with its last piece, so that who rides straight on stays dry.
- **Words on signs** come up within 70 m of the eye, looked at every twentieth step of the game (not every twentieth drawn frame: a bot takes thirty steps a frame and saw bare posts).
- **Out of the water**: nobody in a town swims more than 15 s to a way out (`tests/swim.gd`). At Gull's Rest three stairs in the quay and one at the end of each jetty, each with two red and white posts and lamps (`town/gullsrest/sea_stair`, `jetty_stair`, my own shapes). The foot of such a stair is a flat shelf one metre under the water, 1.4 m long: a swimmer's feet hang at -1.18 m, and without the shelf the second step stops him before he stands on the first.
- What hangs over his head (a roof, a bell, the rock over a mine's mouth) has a solid too, or the eye goes into it: `MORE` in `his.py`. A wall thinner than 0.4 m does not stop the eye.
- One or two real lights a thing: seven on a lantern string burnt a patch into the ground.
- 4 m stay free to everybody who stands there, 5 m before him, and 10 m of what is higher than 1.35 m, for the eye behind the hero (`squares.py` says so when somebody loses it).
- Treads: two of them together stay under 0.35 m, heights in millimetres (rounded to centimetres they stopped his foot on the tree house's stair).
- A floor whose lower edge is said to lie over its top (`y0 > y1`) carries him and never stops the head of him who climbs under it: decks over winding stairs.
- A step of 0.35 m can be taken; stairs and slopes are steps of 0.16 m to `World`, whatever they look like.
- The floor of a fight stays free; what the boss himself needs (Bristleback's stones, Skarn's crystals, Nyxaroth's lights) his own script sets (Curt).
- A creature's camp, a chest, a herb and a view (Ross's `spots.json`) keep a free round; Ross's ways stay free.
- Percy, AD's model of the same name takes the stand-in's place by itself as soon as it lies in `game/models/...`, with its own walls and floors (`"his"` in `kit.json`, written by `his.py`).
- `make.py` without a word writes `kit.json` anew without `"his"`: run `his.py` after it.
- Great things at the lairs go down until no corner floats (`seat`); a gate may stand deep in the slopes beside the way, for the way itself is free (`walk.py`).
- Along the foot of Aurenhal's terrace walls runs a bench (`wall_foot`): it covers the teeth where the land's 2 m points climb to the wall.

## Wanted from others

- Keith, `moods.json`: the paving of each land in a colour of its own, the seventh colour of `ground` (tried in a copy, seen in all ten towns): sunblossom `#d2b48c` honey, moonwhisper `#8c84c4`, dragonspine `#b48cb0` rose, crownlands `#ecc4bc`, goldsands `#f6d8a0` cream, mistveil `#8e9c62`, frostfang `#90b0e4`, stormcoast `#6c90b8` slate, evernight `#a49cd8`. The plaza of Aurenhal is a model and keeps its colours; Stiltmere stands on boards.
