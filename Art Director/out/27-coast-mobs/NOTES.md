# Drop 3w: the creatures of the Stormcoast, Dreadmoor and Thalassor (Percy, AD, 2026-12-30)

**What:** `out/game/models/mobs/`: pirate_cutthroat, pirate_gunner, rare_nell, siren, water_elemental, storm_harpy, sea_serpent; `bosses/`: dreadmoor, thalassor. Mobs at most 13,000 triangles, Dreadmoor 27,100, Thalassor 35,900.
**The ideas (mine):**
- the cutthroat is the ship's cook with a crab's claw for a hand
- the gunner's parrot shouts louder than his gun
- Nell's hat is a piece of sea with a ship on it, and her gun is a fish
- the siren has hair like golden coral and a ribbon of sea round her
- the water elemental is a wave that stands up, with fish swimming in it
- the harpy has four wings and stands on a bolt of lightning
- the serpent's coils roll through the ground
- **Dreadmoor** wears his ship: the bow with three guns on his shoulder, ribs, mast and sail, the anchor on a chain
- **Thalassor** is 9 m to the brow, 14.5 m to the antlers, with a reef and a burning lighthouse on his back

**When each blow lands**, seconds [length of the movement]

| Creature | attack | attack2 | cast | specials |
|---|---|---|---|---|
| pirate_cutthroat | .52 [1.15] | .585 [1.3] | .77 [1.7] | flurry .45, .93, 1.42, 2.05 [3.0] |
| pirate_gunner | .54 [1.2] | powder_keg 1.35 [3.0] | .90 [2.0] | shoot .68 [1.5] |
| rare_nell | .54 [1.2] | powder_keg 1.26 [2.8] | .99 [2.2] | shoot .72 [1.6] |
| siren | .54 [1.2] | tail .63 [1.5] | 1.33 [1.9] | song goes round [3.2] |
| water_elemental | .54 [1.2] | wave .99 [2.2] | 1.26 [1.8] | |
| storm_harpy | .50 [1.1] | .585 [1.3] | storm_mark 1.32 [2.2] | |
| sea_serpent | .54 [1.2] | .72 [1.6] | 1.33 [1.9] | water_jet goes round [1.2] |
| dreadmoor | pistol .95 [2.1] | anchor 1.08 [2.4] | .99 [2.2] | cannon_rows 1.44, 1.71, 1.98 [3.2], ghost_crew 1.17 [2.6] |
| thalassor | 1.17 [2.6] | 1.26 [2.8] | 1.44 [3.2] | tidal_wave 1.89 [4.2], whirlpool 1.71 [3.8], sea_breath goes round [2.4], death [7] |

Most blows lie at .45 of the movement. Not so: the cast of siren, elemental and serpent (.70), storm_mark (.60) and the movements with several blows.

**Speeds at which the feet hold still** (m/s, walk / run): pirate_cutthroat 1.22 / 4.19; pirate_gunner 1.63 / 5.18; rare_nell 1.04 / 3.75 (before she is drawn 1.35 times larger); dreadmoor 1.43 / 4.99. The others float or glide. Thalassor never leaves his place.
**Places to hang effects on:** `mouth` on siren, elemental, harpy, serpent, Thalassor (in sea_breath 3.5 to 4 m up, 7 m before him, 12 degrees down); `tip` is the muzzle of the gunner, Nell and Dreadmoor; Dreadmoor's `hand_r` is the anchor.
**Weak:** the harpy is more thunderbird than woman. The serpent's coils turn below the ground, which would show on a steep slope. Dreadmoor's lantern is half hidden behind his ribs.
**Not tested:** nothing seen in the game; judged from still moments. The aim of 32 blows of 16 creatures was looked at from above, after three guns had been found pointing 40 degrees beside the target.
**Origin:** made here by script (`tools/zite/make/mobs_d/`); walks partly from Mixamo (Robin, 2026-12-29: may be used).
