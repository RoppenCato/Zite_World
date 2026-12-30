# Drop 3i: the creatures of Evernight (Percy, AD, 2026-12-30)

**What:** `mobs/`: `shadow_beast rare_palehound corrupted_mage dark_knight fallen_guardian ancient_dragon`; `bosses/`: `morvane nyxaroth zithrael`.
**Why so:** the last land is night that has come alive, beautiful and wrong. The Archmage is an empty hood with stars for eyes and hands that fly by themselves; the dragon of night carries a moon between her horns; the last lord has an eclipse behind his head and his heart burns behind his ribs. Mine.
**Built again (later the same night):** the old dragon is copper and amber, the dark knight black iron with fire, the corrupted mage pale grey turning to crystal, so that not everything is violet on violet ground. Each of Morvane's six hands has a light of its own. The knight and Morvane carry the world's own signs. The specials now have the game's own names. This table replaces the first one.

**When each blow lands**, seconds [length of the movement]

| Creature | attack | attack2 | cast | specials |
|---|---|---|---|---|
| shadow_beast, rare_palehound | .42 [.93] | .55 [1.10] | .77 to 1.33 [1.70] | fade 1.22 [1.70], leap .80 [1.0], howl [2.40] |
| corrupted_mage | .45 [1.0] | .58 [1.2] | 1.12 [1.8] | void_orbs 1.45 [2.2] |
| dark_knight | .59 [1.30] | .62 [1.33] | .92 to 1.5 [2.0] | three_swings .61, 1.28, 2.24 [3.2] |
| fallen_guardian | .91 [1.9] | .89 [1.9] | 1.82 [2.4] | sweeping_beam 1.0 to 3.2 [4.0], sweeping_beam_loop [2.0] |
| ancient_dragon | .74 [1.6] | .85 [1.7] | .86 to 1.78 [2.4] | dragon_breath .82 to 2.72 [3.4], dragon_breath_loop [1.2], tail_sweep .8 to 1.4 [2.0], wing_gust .95 and 1.68 [2.8] |
| morvane | .70 [1.5] | .74 [1.6] | 1.73 [2.4] | fire_turn 1.66, frost_turn 1.51, thunder_turn 1.64 [2.6 each], six_hands goes round [4.0] |
| nyxaroth | .75 [1.7] | .90 [1.8] | 1.0 to 2.1 [2.8] | breath 1.0 to 3.0 [3.8], breath_lanes 1.36 to 3.78 [4.4], tail_sweep .9 to 1.5 [2.2], wing_gust 1.02 and 1.80 [3.0], darkness wrapped 1.0, flung open 2.0 [4.0] |
| zithrael | .90 [2.0] | .81 to .97 [2.1] | 1.87 [2.6] | sword_wave 1.74 [3.0], falling_sky 3.22 [4.6], heartbeat 2.29 [4.4]; death [6]: the heart leaves him from 1.9, the crown falls 4.3 |

**Places to hang effects on:** guardian `beam`; ancient_dragon `mouth`; Morvane `orb_fire orb_frost orb_thunder heart`; Nyxaroth `mouth star`; Zithrael `heart_light tip`.
**Speeds at which the feet hold still** (m/s, walk / run): shadow_beast 1.32 / 6.96 (trot 2.74); rare_palehound 1.58 / 8.34 (trot 2.86); corrupted_mage .85 / floats; dark_knight 1.50 / 5.14; fallen_guardian 1.28 / 3.32; ancient_dragon 1.74 / 6.6; nyxaroth 2.59 / 9.7; zithrael 1.83 / floats.
**What is weak:** the guardian's pillar goes half into the ground at its blow (dust would hide it); the knight hangs a hand above the ground for a moment as he dies; Zithrael's sword is thin seen from the edge, and upright it reaches twice his height; the dragons have no movement for taking off or landing (`gust` into `fly`). Nyxaroth is 36 m wide with her wings spread: her place must be large.
**Not tested:** not seen in the game, judged in still moments. The seconds were drawn for every first attack and one or two specials each; the rest is read from the scripts.
**Origin:** made here by script (`tools\zite\make\mobs_d\`); movements of those on two legs partly lent (Mixamo, may be used: Robin, 2026-12-29).
