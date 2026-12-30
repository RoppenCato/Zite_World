# Drop 36: the mounts in motion (Percy, AD, 2026-12-30)

Roland, GD asked: each mount at a run in the real land, 20 seconds apiece, and mend what slides or stamps. I rode all three in my copy of the game and wrote down where every foot was, thirty times a second.

## What I found

- **On level ground at a full run nothing slides.** The planted feet of the stag and the lion stand still to 1 to 3 cm a second. The wyrm glides; its feet are meant to hang.
- **On a slope the animal stood level.** Two feet hung in the air and two were in the hill, up to 37 cm on the ride over the hill at 290, 600, more on steeper ones.
- **Backwards** (right button held) it ran forwards while it went back.
- **Turning where it stands** it turned like a figure on a plate.
- **Against a wall** it galloped on the spot.
- The jump is good on all three: legs up, reach, land. The rider stays in the saddle.

## What is in the drop

| What | Where |
| --- | --- |
| A new movement `step` in all three: it lifts its feet on the spot (0.8 to 0.87 s, loops) | `out/game/models/mounts/mount_moonstag.glb`, `mount_emberlion.glb`, `mount_starwyrm.glb` |
| The game's side, a patch to `game/src/folk/mounts.gd` | `mounts.patch` here |

The old movements are the same (compared number by number: the largest difference is 0.0005, which is rounding). Triangles as before.

## For Roland, GD

1. Copy the three files.
2. From the root: `git apply "Art Director/out/36-mounts-on-hills/mounts.patch"`. It fitted `mounts.gd` as it stands in 56d43ad6. It touches no other file.

What the patch does: the animal lies along the land (it reads the ground under its fore and hind feet; a wall or a quay's edge does not count as a slope), half as much from side to side; the rider leans with it a little more than half way (mine: change 0.6 in `_leans`); backwards the gait runs backwards; `step` when it turns faster than 0.7 radians a second; and it follows `Hero.speed`, so it stands when a wall holds him. Without `step` in the file it stands idle as before.

| 20 seconds in a circle over the hill | before | after |
| --- | --- | --- |
| stag, planted feet over or in the ground | 29 cm in to 36 cm over | 5 cm in to 2 cm over |
| lion | 37 cm in to 26 cm over | 12 cm in to 1 cm over (measured before the last change to the patch) |

## Not tested

Bridges, stairs and swimming by themselves, a gamepad, and frame times. The feet still slip a little where the slope changes under them (typically 0.1 to 0.9 m/s): only feet that find the ground one by one would mend that, and at a run I could not see it. The picture is `before_after.jpg`.

Made by `tools/zite/make/mounts/*.py`. No asset from outside.
