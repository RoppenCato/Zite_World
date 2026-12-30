# Drop 3h: the creatures of Mistveil Marshes, the warrior's armour, and a cure for stuck bones (Percy, AD, 2026-12-30)

**What:**
- `mobs/`: `giant_leech lizardman_warrior lizardman_shaman drowned_dead bone_archer bog_troll rare_auntie swamp_witch`; `bosses/`: `mother_murkroot mawgrim`.
- `armor/warrior_00` to `warrior_12`, finished but for small patches (see weak).
- **`armor/heads.json`**: which hats and helmets hide the hair or the beard; `hero.gd` asks for it. It was missing until now: hair stuck through closed helmets.
- **All creatures and mounts made before: take them again.** Godot's import throws away the track of a bone that lies at rest in a movement; the bone then stays where the movement before left it (a mouth open, a hat in the air). Every such bone now has a track. Tried in Godot 4.8 with the goblin slinger: 1 to 4 bones were missing in each movement, now none.
**Why so:** the marsh is where the game is strangest and funniest: a leech with somebody's boot on its tail, a troll aunt in a sun hat, a mushroom witch whose cauldron walks on legs, one in a striped sock. Mine.
**Built again (later the same night):** every blow lands at .45 of its movement as the game wants it, `cast` goes round, shaman, archer, witch and Murkroot carry the world's own signs. This table replaces the first one.

**When each blow lands** / the movement's length, seconds

| Creature | attack | attack2 | others | walk / run, m/s |
|---|---|---|---|---|
| giant_leech | .47/1.04 | .68/1.52 | windup 1.0 held, latch 2.67 goes round | .19 / .62 |
| lizardman_warrior | .45/1.00 | .62/1.39 | windup .7 held, spear_dash .53 goes round | 1.25 / 4.85 * |
| lizardman_shaman | .53/1.18 | .51/1.12 | cast 1.8 goes round, cast_go .6, healing_rain 2.23 | 1.12 / 3.88 * |
| drowned_dead | .58/1.29 | .47/1.05 | cast .68/1.51 | .94 / 4.10 * |
| bone_archer | .95/2.10 (also as `shoot`) | .58/1.29 | cast .75/1.66, volley .81/1.80 | 1.56 / 5.56 * |
| bog_troll, rare_auntie | .72/1.60 | .61/1.36 | heal 2.43, works .4 to 1.5 | 1.04 / 5.84 |
| swamp_witch | .53/1.18 | .45/1.00 | hex 1.08/2.40, cast 1.43 goes round, cast_go .36/.80 | 1.00 / 3.73 * |
| mawgrim | .77/1.71 | frost head .81, venom head 1.22, of 1.80 | head_slam 1.36/3.02, cast .85/1.90, each breath 1.60/3.55 (from .45 to .82 of it) | 1.34 / 4.67 |
| mother_murkroot | .72/1.60 | .75/1.67 | great_hex .88/1.96, cauldron_splash .94/2.09, bog_pools throws at .54, 1.24, 2.02 of 2.76, false_images gone at .95/2.11, cast 1.43 goes round, cast_go .36/.80 | 1.34 / 4.26 |

\* measured; a little sliding is likely.

- **After `fourth`, play Mawgrim's movements that end in `_4`** (`idle_4`, `attack_4` ...): the plain ones show three heads and a closed egg.
- Places to hang effects on: Murkroot `brew`, `hand`; Mawgrim `mouth_a` fire, `mouth_b` frost, `mouth_c` venom, `mouth_d` the newborn.
**What is weak:** (the warrior's sets: see 23-warrior-sets.) The tip of Mawgrim's tail dips 40 cm into the ground in his run. The signs on the archer's bow are too small to be read. The trolls stand 2.8 m bent, not 3; shaman, archer and witch are taller than their data because of plume, hood and hat. Mawgrim's fourth head hides behind the king's from some sides.
**Not tested:** not seen in the game, judged in still moments. The cure was tried on one creature in Godot, and run over all.
**Origin:** made here by script (`tools\zite\make\mobs_c\`, `armor_w\`); movements of those on two legs partly lent (Mixamo, may be used: Robin, 2026-12-29).
