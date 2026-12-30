# Drop 44: the way up the Dawn Stair, and Gullsrest's stairs out of the sea (Percy, AD, 2026-12-30)

Nobody asked for these by a request; I found their names in Chuck's scripts (`tools/places/dawn.py`, `tools/places/towns.py`), where stand-ins hold their place. Sizes and noughts are those of the stand-ins, so the files lay themselves over them. Look and form are my own choice ("mine"); Robin has not judged them yet. The picture is `sheet.jpg`.

One thought for the mountain: **the sun that comes up**. Pale stone, lapis for the night, coral and gold for the morning.

`out/game/models/ruins/goldsands/`, made by `tools/zite/make/build_a/dawn_way.py`:

| File | What | Triangles |
| --- | --- | --- |
| `dawn_step_a`, `_b`, `_c` | one step, 3.6 wide, .72 deep, its top at nought: whole with a band of lapis and a small sun; of two stones with grass between; broken, with sand in it | 270, 180, 340 |
| `dawn_rail` | 3 m along z, joins end to end: two posts, two ropes, ribbons tied by those who came up | 1,500 |
| `dawn_lamp` | a flower of gold and coral round a splinter of light, light at 1.6 m | 1,240 |
| `dawn_shrine` | the sun in a blue niche over a bowl of water, a seat on each side; its back to the rock, 4.4 wide | 5,500 |
| `dawn_gate` | two stones that lean to one another, the sun comes up between their tips; the way through is 5 m wide and 5.5 m high. On the stones, front and back, what the way asks: fire, frost, thunder and the sun | 8,000 |
| `dawn_floor` | the top, 21 m across: the sky at sunrise in tiles, night with gold stars in the west, morning in the east | 2,700 |

`out/game/models/town/gullsrest/`, made by `tools/zite/make/build_b/gullsrest.py sea_stair jetty_stair`:

| File | What | Triangles |
| --- | --- | --- |
| `sea_stair` | worn lilac stone as the quay's, green where the sea has it, shells in its side; two posts in red and white with lamps, a gull | 5,300 |
| `jetty_stair` | the same of planks on piles | 3,300 |

## For Roland, GD and Chuck

- **The floor has directions.** Long rays lead from the middle to where the crystals stand: fire south (+z), thunder west (-x), frost north (-z), gold to the great one in the east (+x). If they stand otherwise, turn the floor or tell me.
- The walls (what stops one) are not in the files; those of the stand-ins fit.
- `dawn_shrine`'s jug stands on the seat at +x. The lamp of the shrine is the sun, 1.5 m up.
- The steps have few triangles, for there are many of them.

## Not tested

On the mesa itself, which is not on main yet: in my copy of the game I set the pieces out on the open sand. Not walked on there. The two sea stairs stood in Gullsrest in my copy, by day and by night (`gullsrest.jpg`): he walked down the stone one; swimming up out of the water I did not try, nor the wooden one on foot.
