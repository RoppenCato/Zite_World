# Drop 3f: the creatures of Sunblossom Valley, finished (Percy, AD, 2026-12-30)

**What:** `green_slime rare_dewdrop wild_boar giant_bee meadow_wolf goblin_scavenger goblin_slinger` in `mobs/`, `king_gloop old_bristleback queen_honeymaw` in `bosses/`. They replace the versions of drop 1a.
**Why so:** the first foes one meets must be loved: a slime with a leaf and a grin, a boar with a garden and a snail on its back, a king of slime with a moustache and everything he ever swallowed, a boar so old that an apple tree grows on him. Mine.
**When things happen** (seconds from the start; the movement's length in brackets):

| Creature | `attack` | `attack2` | `cast` | Special |
| --- | --- | --- | --- | --- |
| green_slime, rare_dewdrop | .40 (.87) | .67 (1.20) | .90 (1.30) | `split`: the drop leaves .5, lands 1.0 (1.90) |
| wild_boar | .40 (.87) | .45 (.93) | squeals from 1.15 (1.60) | `windup` (1.0), then the loop `rush` |
| giant_bee | .40 (.87) | .47 (.93) | .35 to 1.05 (1.40) | `sting` .86 (1.30), `windup` (.67) |
| meadow_wolf | .39 (.87) | .47 (.93) | howls .72 to 1.25 (1.60) | `leap` .43 (.63), `windup` (.23), `trot` |
| goblin_scavenger | .25 to .30 (.90) | .58 (1.33) | | loop `flee` |
| goblin_slinger | lets go .57 (1.13) | .29 (.97) | | `bomb` leaves the hand .93 (1.50) |
| king_gloop | .61 (1.27) | bites .72 (1.43) | 1.12 (1.80) | `jump` 1.10 (1.50); `split`: put the thirds in at 1.89 (2.20); `join` (1.80); `windup` (.53) |
| old_bristleback | .62 (1.30) | .94 (1.70) | .88 to 1.76 (2.20) | `crash` .14 (1.20), `windup` (1.60), loops `charge`, `stunned` |
| queen_honeymaw | .65 (1.40) | stings .77 (1.60) | .90 (1.80) | `call`: drones at 1.2 (2.20); `honey` leaves .94 (1.80); `windup` (.60), loop `great_sting` |

**Speeds at which the feet hold still** (m/s): wolf walk .87, trot 2.06, run 5.11; boar walk .85, run 4.13, rush 5.19; Bristleback walk 1.50, run 7.18, charge 9.44.
**For the game** (read in `minds.json` and `mob.gd`, not tried):
1. The bee and the queen are made at the height where they fly, nought on the ground: with `hover` .9 and 1.3 on top they float too high. Do not set it to 0 (the code asks `hover > 0` over water); about .01.
2. The slimes hop in their own walk and run (.16 to .24 m); with `hops` on top they may hop twice.
3. Movements that are there now but not used: wolf `leap`, slinger `bomb`, bee `sting` (it holds its own warning, so without `windup`), Gloop `jump`, the queen's `windup`, `great_sting`, `call`, `honey`.
4. `leap` and `jump` hold no height: the game lifts the creature.
**What is weak:** Gloop's `split` is one skin tearing and wants a burst of slime over it; he has no spitting movement; the queen's honey staff hides part of her face when she stands; single feet and hands go .1 to .3 m into the ground in deaths and in the scavenger's chop.
**Not tested:** judged in still moments, not moving, not in the game. Some sheets were taken before the last small mends.
**Origin:** made here by script (`tools\zite\make\mobs_a\`); the goblins' movements partly lent (Mixamo, may be used: Robin, 2026-12-29).
