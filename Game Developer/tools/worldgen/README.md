# The land, baked

```
python tools/worldgen/bake.py            everything into game/world/land/, about three minutes (four with look); numpy and pillow, no more
python tools/worldgen/bake.py look       and pictures for our own eyes into tools/worldgen/out/ (not in git)      quick: without rain on the mountains      dry: writes nothing into the game
```

It ends with 1 and says what is wrong when a place or a way cannot be walked to, an area is not level and dry enough, a lair's floor is not level, or one could walk out of the world. Owner: Ross.
**Order:** `plan.py` (the land as thought out: heights, roads, trails, rivers, coast, masses) → `land.py` (the shape) → `spots.py` (who can walk where; level places) → `plants.py` → `paint.py` (kinds of ground, colour, grass) → `picture.py` (the map). The little houses, castles, ships and peaks on it are drawn in `little.py`.
After the hills and before the rivers it works in Chuck's `tools/places/flat.json`. After a change there or in `game/data/zones.json`: bake again.

## The files, `game/world/land/`

x east, z south, y up, metres, sea level 0. A grid is **1537 x 1537** points, 2 m apart, row after row: row 0 is the north edge (z = -1536), column 0 the west (x = -1536). Point (column i, row j) lies at x = i * 2 - 1536, z = j * 2 - 1536.

| File | Bytes | What |
| --- | --- | --- |
| `height.bin` | float32, little end first, 1537 x 1537 | the ground; under water its bottom |
| `water.bin` | the same | the water's face, there where water is or lies within 6 m; else -1000. There is water where it is above `height`. The round lake 40, rivers fall with the land, sea and marsh 0. Outside the map: sea in the north-east, east and south |
| `flow.png` | RGB8 | R: how fast it goes east, G: how fast south, (value - 128) / 127 * 4 m/s; still water 128, 128 |
| `ground.png` | RGBA8 | how much of it is grass, path, rock, sand |
| `ground2.png` | RGBA8 | how much is snow, moss or mud, paving, special. **All eight together are 1 (255).** `special` by zone: sunblossom and crownlands fallen blossom; moonwhisper glowing veins of moss; dragonspine crystal ground (rose and blue); goldsands old tiles; mistveil glowing algae; frostfang clear ice (the lake, ice walls); stormcoast foam and shells; evernight the glowing edges of the chasms |
| `tint.png` | RGBA8 | RGB (sRGB): the painted colour of the ground as a whole, every kind of ground in it already; light is in it only a little. A: how thick the grass grows |
| `grass.png` | RGBA8 | R / 24: kind of grass (0 none, 1 meadow, 2 tall, 3 fern, 4 alpine, 5 dune, 6 reed, 7 frost, 8 sea, 9 violet, 10 glow). G: how high. B / 14: which flower (0 none, 1 daisy, 2 poppy, 3 bluebell, 4 buttercup, 5 tulip, 6 clover, 7 moonflower, 8 gleamcap, 9 heather, 10 alpine, 11 rose, 12 desertrose, 13 marshlight, 14 frostflower, 15 thrift, 16 nightrose, 17 starflower). A: how many flowers. **R and B are numbers: read the nearest point, never between two** |
| `zone.png` | L8 | the zone's number in `zones.json` (0 sunblossom ... 8 evernight). Nearest point |
| `edge.png` | L8 | metres to the nearest border between zones, at most 255 |
| `plants.bin` | float32 x 6 a plant | x, y, z, yaw (radians), scale, tint (0..1, a shade of its own, 0.5 plain, neighbours alike) |
| `plants.json` | | `models`: id (`nature/<zone>/<name>`, Percy, AD's names) → `far` (metres it is worth drawing), `solid` (radius of what stops a walker at scale 1; 0: nothing), `count`, `blocks`: `"bx_bz": [first plant, how many]`, bx = floor((x + 1536) / 64), 0..47 |
| `roads.json` | | `roads`: id, kind `road` or `trail`, `wide` (half, m), `pts` [x, y, z]. `rivers`: `pts` [x, face, z, half width]. `bridges`: x, z, `yaw` (degrees, 0 = along z, 90 = along x), `face`, `deck` (height one walks at), `half` (half the length over water), `kind`: `bridge` (a road over a river, a shallow ford beneath), `ford` (a trail wades), `gorge` (a real gap, 24 m), `city` (two of 40 m) |
| `spots.json` | | `spots`: id, `kind`, x, y, z, yaw (radians), r. Kinds: `hub` (`hub_<hub>`), `lair` (its id; yaw: towards the way in), `camp` (`<area>_<n>`, `area`; 20 and more an area, level, dry, off the ways, no plant in them), `herb` (`herb_<zone>_1` to 14), `chest` (`chest_<zone>_1` to 6, one by each lair), `waystone` (the hub's id), `view` (a place to stand still) |
| `map.png` | 2048 x 2048, a palette of 256 colours | the storybook map, the same square as the world, no words |

`water.bin` and `height.bin` are rounded to 1/128 m, so that git packs them small. **A committed bake adds about 20 MB to the repo for ever**: try things with `dry look`, commit the scripts often and the baked files only when the land is really better. The pictures are data: imported without compression (lossless), without mipmaps for `zone`, `grass`, `flow`.

## Ways to change it

A place higher or lower: `HIGH` in `plan.py`. Another way for a road, a new trail: `ROADS`, `TRAILS`. A mountain: `MASSIF`. A zone's own shape: "each zone's own unevenness" in `land.py`. A colour: `PAL` in `paint.py`. More or fewer trees: a row of `grow` in `plants.py`.
