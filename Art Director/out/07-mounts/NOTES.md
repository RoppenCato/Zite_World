# Drop 3c: the three mounts (Percy, AD, 2026-12-30)

**What:** `mounts/mount_moonstag`, `mount_emberlion`, `mount_starwyrm` (12 to 13k triangles each), with `idle walk run_slow run jump cast` and the node `seat`.
**Why so:** a player saves days for one, so each is a noble thing of its own: a stag that carries the moon between its antlers, a lion with a mane of fire, a dragon of the night sky that glides just over the ground. Mine.
**How the game uses it:**

| Mount | `seat` (the rider's hips) | `run` is made for |
| --- | --- | --- |
| moonstag | 1.61 m | 8.64 m/s |
| emberlion | 1.53 m | 10.8 m/s |
| starwyrm | 1.54 m | 10.8 m/s, gliding .34 m up |

- `walk` 1.8 m/s and `run_slow` 5.4 m/s for all three. At other speeds change the pace by the quotient, or the feet slide: `mounts.gd` divides by 8.0 now.
- The rider plays `ride_idle` and `ride_run`; their hips are .95 m over the figure's nought.
- `jump` stays in place; the game lifts the mount. In `cast` the back tilts (the stag 38 degrees): the rider should follow the whole node `seat`, not only its height.
**What is weak:** the wyrm is 5 m wide with open wings and may go through trees and gates; the lion's face is dark against its mane by night; single feet slip for a moment at the end of a step, most the lion's hind feet.
**Not tested:** not seen in the game, not with the new hero in armour, `ride_run` not tried on them.
**Origin:** all made here by script (`tools\zite\make\mounts\`).
