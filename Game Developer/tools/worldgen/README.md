# The land, baked

```
python tools/worldgen/bake.py            everything into game/world/land/, about three minutes (four with look); numpy and pillow, no more
python tools/worldgen/bake.py look       and pictures for our own eyes into tools/worldgen/out/ (not in git)      quick: without rain on the mountains      dry: writes nothing into the game
```

It ends with 1 and says what is wrong when a place or a way cannot be walked to, an area is not level and dry enough, a lair's floor is not level, a hub or an area reaches over its zone's border, or one could walk out of the world. Owner: Ross.
**Order:** `plan.py` (the land as thought out: heights, roads, trails, rivers, coast, masses) → `land.py` (the shape) → `stair.py` (the Dawn Stair; by itself, after `bake.py dry keep`, it takes only its own circle, its trail and the rows of `SUNKEN` in `plan.py` into the game's land, and nothing else moves: the way to change one place in a finished land) → `spots.py` (who can walk where; level places) → `plants.py` → `marsh.py` (the pools of the Mistveil, banks for the rivers' ends; by itself `python tools/worldgen/marsh.py [dry]` on the land that `bake.py keep` left in `out/`, and nobody else's plants move) → `paint.py` (kinds of ground, colour, grass) → `picture.py` (the map). The little houses, castles, ships and peaks on it are drawn in `little.py`; the ten hubs in `roofs.py`, from what stands in `world/places/<hub>.json`: after a town is changed its map is the old one, until `python tools/worldgen/bake.py dry keep` and `python tools/worldgen/towns.py <the last commit that changed map.png>` draw only the towns anew; no plant, chest or height moves. **After every bake that changes the plants**: `python tools/places/overlap.py` (Chuck's; the game warns "cut.json is for another land" and leaves trees in houses until then).
`road.py`, by itself: the first road, Hearthglade to Millbrook, a cart with a chest, a bench where the valley opens; it writes `world/places/road_millbrook.json` and the row of its chest, and `spots.py` asks it for that row, so that a bake keeps it. After it `python tools/places/overlap.py`.
**The painted maps**, by themselves, after a bake or when a town or a great thing has changed: `sheets.py` (what every page shows, and the outline of every zone, into `maps/maps.json`) → `stamps.py` (the list of what is to be photographed) → `T=900 MOST=880 sh tools/play.sh stamps "$(pwd -W)/tools/worldgen/out/stamps"` (the game's own trees, houses, castles and the whole city, eight hundred small pictures, not in git) → `maps.py [sunblossom world ...] [quick]` (paints; a minute a page; `quick` half as fine and only into `out/maps/`). Peaks, hills, dunes and clouds are drawn in `brush.py`. The colours of a zone are the row `PAL` in `maps.py`.
After the hills and before the rivers it works in Chuck's `tools/places/flat.json`. After a change there or in `game/data/zones.json`: bake again.

## The files, `game/world/land/`

x east, z south, y up, metres, sea level 0. A grid is **1537 x 1537** points, 2 m apart, row after row: row 0 is the north edge (z = -1536), column 0 the west (x = -1536). Point (column i, row j) lies at x = i * 2 - 1536, z = j * 2 - 1536.

| File | Bytes | What |
| --- | --- | --- |
| `height.bin` | float32, little end first, 1537 x 1537 | the ground; under water its bottom |
| `water.bin` | the same | the water's face, there where water is or lies within 6 m; else -1000; not where it would come out of dry ground behind the bank (`shore.py`; run by itself it counts such places). There is water where it is above `height`. The round lake 40, rivers fall with the land, sea and marsh 0. Outside the map: sea in the north-east, east and south |
| `flow.png` | RGB8 | R: how fast it goes east, G: how fast south, (value - 128) / 127 * 4 m/s; still water 128, 128 |
| `ground.png` | RGBA8 | how much of it is grass, path, rock, sand |
| `ground2.png` | RGBA8 | how much is snow, moss or mud, paving, special. **All eight together are 1 (255).** `special` by zone: sunblossom and crownlands fallen blossom; moonwhisper glowing veins of moss; dragonspine crystal ground (rose and blue); goldsands old tiles; mistveil glowing algae; frostfang clear ice (the lake, ice walls); stormcoast foam and shells; evernight the glowing edges of the chasms |
| `tint.png` | RGBA8 | RGB (sRGB): the painted colour of the ground as a whole, every kind of ground in it already; light is in it only a little. A: how thick the grass grows |
| `maps/<id>.webp` | 2048 x 1365 | the painted map of a zone, of the city (`aurenhal`), of the `world`; no names, no people. North is up; a point of the page lies true to the metre at the foot of a sign |
| `maps/maps.json` | | `size`; `maps.<id>.box` = the metres it shows [x west, z north, x east, z south]; `zones.<id>` = `outline` (points x, z), `mid`, `sign` (a quiet place for its name) |
| `grass.png` | RGBA8 | R / 24: kind of grass (0 none, 1 meadow, 2 tall, 3 fern, 4 alpine, 5 dune, 6 reed, 7 frost, 8 sea, 9 violet, 10 glow). G: how high. B / 14: which flower (0 none, 1 daisy, 2 poppy, 3 bluebell, 4 buttercup, 5 tulip, 6 clover, 7 moonflower, 8 gleamcap, 9 heather, 10 alpine, 11 rose, 12 desertrose, 13 marshlight, 14 frostflower, 15 thrift, 16 nightrose, 17 starflower). A: how many flowers. **R and B are numbers: read the nearest point, never between two** |
| `zone.png` | L8 | the zone's number in `zones.json` (0 sunblossom ... 8 evernight). Nearest point |
| `edge.png` | L8 | metres to the nearest border between zones, at most 255 |
| `plants.bin` | float32 x 6 a plant | x, y, z, yaw (radians), scale, tint (0..1, a shade of its own, 0.5 plain, neighbours alike) |
| `plants.json` | | `models`: id (`nature/<zone>/<name>`, Percy, AD's names) → `far` (metres it is worth drawing), `solid` (radius of what stops a walker at scale 1; 0: nothing), `count`, `blocks`: `"bx_bz": [first plant, how many]`, bx = floor((x + 1536) / 64), 0..47 |
| `roads.json` | | `roads`: id, kind `road` or `trail`, `wide` (half, m), `pts` [x, y, z]. `rivers`: `pts` [x, face, z, half width]. `bridges`: x, z, `yaw` (degrees, 0 = along z, 90 = along x), `face`, `deck` (height one walks at), `half` (half the length over water), `kind`: `bridge` (a road over a river, a shallow ford beneath), `ford` (a trail wades), `gorge` (a real gap, 24 m), `city` (two of 40 m) |
| `spots.json` | | `spots`: id, `kind`, x, y, z, yaw (radians), r. Kinds: `hub` (`hub_<hub>`), `lair` (its id; yaw: towards the way in), `camp` (`<area>_<n>`, `area`; 20 and more an area, level, dry, off the ways, no plant in them), `herb` (`herb_<zone>_1` to 14), `chest` (`chest_<zone>_1` to 6, one by each lair), with `chest_goldsands_7` on the Dawn Stair; `sunken` (`sunken_<zone>_<n>`, sixteen on the bottom of lakes and sea: y is the bottom, `depth` metres of water over it, `face` the water's height), `waystone` (the hub's id), `view` (a place to stand still) |
| `map.png` | 2048 x 2048, a palette of 256 colours | the storybook map, the same square as the world, no words |

`water.bin` and `height.bin` are rounded to 1/128 m, so that git packs them small. **A committed bake adds about 20 MB to the repo for ever**: try things with `dry look`, commit the scripts often and the baked files only when the land is really better. **Paint for one place only** (the sand of Wreckers' Beach came so): bake, keep of `ground`, `ground2`, `tint`, `grass` and `map` (those that changed there) only what lies round the place, put the rest back with `git checkout`; heights, plants and spots stay as they are, and it adds 10 MB. A whole bake would now also move 24 spots, 16 of them chests, some by a kilometre, and sow every plant a little otherwise. The pictures are data: imported without compression (lossless), without mipmaps for `zone`, `grass`, `flow`.

## Ways to change it

A place higher or lower: `HIGH` in `plan.py`. Another way for a road, a new trail: `ROADS`, `TRAILS`. A mountain: `MASSIF`. A zone's own shape: "each zone's own unevenness" in `land.py`. A colour: `PAL` in `paint.py`. More or fewer trees: a row of `grow` in `plants.py`.

- **Borders between zones:** `BORDER` in `plan.py` (how far and in how large waves they wander), `TONGUES` (one zone reaches into the next), `BORDER_RIVERS` (a river that is the border). Hubs, areas, lairs and their trails hold their ground; the bake says so when one is not whole in its own zone.
- **Lairs:** `RIMS` in `plan.py`, a line for each zone: how high the rim, how much of it rock. The inner `FLOOR` = 29 m is level and mine stays out of it up to 37 m; two horns stand at the way in, the back behind the throne is highest.
- **The coast:** `CRAGS` in `plan.py`, the bluffs and skerries under "the coast" in `land.py`, `L.pools` the tide pools.
- **Places that stay:** `kept.json` holds where every camp, herb, chest, view and waystone stood. A place that is still good stays to the metre, the others are sought anew and named at the end of the bake. A place that shall move: take its line out.

## Is it walked?

`game/tests/ways.gd` walks every road and trail (29 km) with the hero's own legs, through all that is built, and says where he sticks, must swim, or finds no bridge; then to which hubs and lairs an unbroken way leads from Hearthglade. Two halves at once take some four minutes:

```
for p in 1 2; do FLAGS="--headless" PLACES=2 T=1700 MOST=1680 sh tools/play.sh ways C:/folder/$p part=$p/2 & done; wait
FLAGS="--headless" sh tools/play.sh ways C:/folder/sum sum=C:/folder/1,C:/folder/2          only=troll,gorrok: these alone      jump=1: he may jump      trace=1: every step
```

**After a new bake** Chuck's scripts in `tools/places/` are run again (his `docs/state/places.md`): the heights go into the bridges and the hubs by themselves.
