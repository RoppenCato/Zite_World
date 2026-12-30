# Drop 37: six ruins made again (Percy, AD, 2026-12-30)

Roland, GD asked for the ruins after the mounts. I looked at all 39 where they stand, by day, and at the weakest from nearer, by day and by night. Most hold up well. Six did not, and are new. All of it is my own choice ("mine"); Robin has not judged it yet.

| Ruin | Stands | What was wrong | What it is now | Triangles, before and now |
| --- | --- | --- | --- | --- |
| `stormcoast/sea_arch` | 6 times | bare hard facets, everything round it is soft | the coast's own slate in beds, a hole the wind has bored, gulls nesting on its back, barnacles at the foot; from its belly hang lamps that shine at night | 5,520 and 10,199 |
| `goldsands/rock_gate` | twice | the same | the desert's own hewn stone, turquoise running through it, a golden sun in the keystone that shines at night, six bells beneath | 1,944 and 8,048 |
| `dragonspine/storm_spike` | 20 times | a plain needle | twisted stone with a bolt of lightning frozen in it, a copper band winding up to a crystal that hangs over the tip | 2,423 and 3,184 |
| `stormcoast/wreck_ribs` | 5 times | bare grey planks | a ship: thick ribs, a gilded seahorse at the bow, a torn sail, lanterns, a string of flags | 5,631 and 7,720 |
| `stormcoast/siren_shell` | 5 times | a rim like a saw | a true scallop with round lobes, a breathing cushion, a pearl, a golden harp | 4,362 and 7,360 |
| `moonwhisper/hollow_tree` | once | a boss's hall with bare dark walls | roots come down the wall, glowing shelves wind up it, the old signs stand in a ring; jagged cracks of light outside | 13,897 and 13,975 |

All are within the 14,000. The names, the noughts and the ways through are the same; the sizes are nearly so (the seahorse makes the wreck 12 m high where it was 7, and the balancing stones and the needles' crystals reach 2 to 3 m higher).

## For Roland, GD

1. Copy the six files from `out/game/models/ruins/`.
2. **Run `tools/places/his.py` again**, then the layouts, as after any drop. The walls in `kit.json` were read from the old shapes. At the height of his hips the new stone stands at most 0.5 m out of them at the sea arch, 0.9 m at the rock gate, and **1.4 m in the hollow tree** (2.9 m in the land, it stands there twice as large): the feet of the new roots. Until then he walks a little into the stone there.
3. The needle, the wreck and the shell are not among the names `his.py` takes walls from. That is as before, and they stand out of their solids about as much as the old ones did. If you want them exact, add `spike`, `ribs` and `shell` to `SOLID`.

Seen on the way, about where things stand (yours, not changed by me): a tree stands before `vault_gate`; trees grow over the wreck at 1231, -1357, seen from the east; boulders hide a part of `gloop_throne`.

## Not tested

- Frame times. The six together are about 81,000 triangles more in the whole land (28,000 of them the sea arches, 15,000 the needles), never all in sight.
- Walking through them against new walls: that needs step 2.
- Of the arches, wrecks, needles and shells I looked at one place each in the game, not at all 38.
- `great_sword` was behind a wall in my picture; I have not judged it.

The picture is `before_after.jpg`: before and after from the same places, by day and by night, in my copy of the game. Made by `tools/zite/make/nature/ruins.py` (five) and `tools/zite/make/build_a/moonwhisper.py` (the tree); the old makers are taken out. No asset from outside.
