# Drop 3i: the creatures of Evernight (Percy, AD, 2026-12-30)

**What:** `mobs/`: `shadow_beast rare_palehound corrupted_mage dark_knight fallen_guardian ancient_dragon`; `bosses/`: `morvane nyxaroth zithrael`.
**Why so:** the last land is night that has come alive, beautiful and wrong. The Archmage is an empty hood with stars for eyes and hands that fly by themselves; the dragon of night carries a moon between her horns; the last lord has an eclipse behind his head and his heart burns behind his ribs. Mine.
**Being changed:** the old dragon, the dark knight and the corrupted mage come once more in warmer and lighter colours, because almost everything here is violet on violet ground. Shapes and moments stay.
**When things happen** (seconds from the start):

| Creature | `attack` | `attack2` | `cast` | Special |
| --- | --- | --- | --- | --- |
| shadow_beast, rare_palehound | .42 | .55 | howls .77 to 1.33 | `fade` (1.7): in the ground .51 to .88 (the game moves it then), blow 1.22; `leap` about .80; `trot` |
| corrupted_mage | .45 | .58 | 1.12 | `orbs` 1.45 |
| dark_knight | .59 | .62 | .92 to 1.5 | `combo` .61, 1.28, 2.24 (the last one wide) |
| fallen_guardian | .91 | .89 | 1.82 | `beam` 1.0 to 3.2, from its left to its right |
| ancient_dragon | .74 | .85 | roars .86 to 1.78 | `breath` .82 to 2.72, from its right to its left; `tail` .8 to 1.4, straight behind at 1.05; `gust` .95 to 1.23, 1.68 to 1.96; `fly`, `glide` |
| morvane | .70 | claps .74 | 1.73 | `fire` 1.66, `frost` 1.51, `thunder` 1.64 |
| nyxaroth | .75 | .90 | 1.0 to 2.1 | `breath` 1.0 to 3.0; `tail` .9 to 1.5; `gust` 1.02 to 1.32, 1.80 to 2.10; `lanes` (breath from the air) 1.36 to 3.78; `darkness`: wings round her from 1.0, flung open 2.0; `fly`, `glide` |
| zithrael | .90 | .81 to .97 | 1.87 | first act `sword` 1.74; second `night`: sword to the sky 1.3 to 2.8, into the ground 3.22; third `heart`: hangs in the air 1.5 to 3.3, bursts 2.29; `death` (6 s): the heart leaves him from 1.9, the crown falls 4.3 to 4.9 |

**Places to hang effects on:** guardian `beam`; ancient_dragon `mouth`; Morvane `orb_fire orb_frost orb_thunder heart`; Nyxaroth `mouth star`; Zithrael `heart_light tip`.
**Speeds at which the feet hold still** (m/s, walk and run): ancient_dragon 1.74, 6.63; Nyxaroth 2.59, 9.74. The others are not measured.
**What is weak:** the guardian's pillar goes half into the ground at its blow (dust would hide it); the knight hangs a hand above the ground for a moment as he dies; Zithrael's sword is thin seen from the edge, and upright it reaches twice his height; the dragons have no movement for taking off or landing (`gust` into `fly`). Nyxaroth is 36 m wide with her wings spread: her place must be large.
**Not tested:** not seen in the game, judged in still moments. The seconds were drawn for every first attack and one or two specials each; the rest is read from the scripts.
**Origin:** made here by script (`tools\zite\make\mobs_d\`); movements of those on two legs partly lent (Mixamo, may be used: Robin, 2026-12-29).
