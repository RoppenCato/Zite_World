# Drop 3h: the creatures of Mistveil Marshes, the warrior's armour, and a cure for stuck bones (Percy, AD, 2026-12-30)

**What:**
- `mobs/`: `giant_leech lizardman_warrior lizardman_shaman drowned_dead bone_archer bog_troll rare_auntie swamp_witch`; `bosses/`: `mother_murkroot mawgrim`.
- `armor/warrior_00` to `warrior_12`, finished but for small patches (see weak).
- **`armor/heads.json`**: which hats and helmets hide the hair or the beard; `hero.gd` asks for it. It was missing until now: hair stuck through closed helmets.
- **All creatures and mounts made before: take them again.** Godot's import throws away the track of a bone that lies at rest in a movement; the bone then stays where the movement before left it (a mouth open, a hat in the air). Every such bone now has a track. Tried in Godot 4.8 with the goblin slinger: 1 to 4 bones were missing in each movement, now none.
**Why so:** the marsh is where the game is strangest and funniest: a leech with somebody's boot on its tail, a troll aunt in a sun hat, a mushroom witch whose cauldron walks on legs, one in a striped sock. Mine.
**When things happen** (seconds from the start):

| Creature | `attack` | `attack2` | `cast` | Special |
| --- | --- | --- | --- | --- |
| giant_leech | .48 | .69 | spits .72 | `latch` (3.0): springs .60, hangs on from .8, drinks till 2.6 |
| lizardman_warrior | .45 | .62 | .46 | `dash` (1.23): spear out .45 to .95 |
| lizardman_shaman | .54 | .51 | .65 | `rain` (2.23): staff up .8 to 1.6 |
| drowned_dead | .58 | .47 | .75 | `rise` (2.27): begins where `death` ends |
| bone_archer | looses 1.02 | .58 | .75 | `volley` (2.43): looses .82, 1.30, 1.78 |
| bog_troll, rare_auntie | .72 | .61 | roars (1.63) | `heal` (2.43): works .4 to 1.5, well at 1.6 |
| swamp_witch | .54 | .45 | .67 | `hex` (2.1): stirs till 1.45 (break it before), points 1.55 |
| mother_murkroot | .72 | stomps .75 | .78 | `great_hex` goes off 2.3; `cauldron_splash` .94; `bog_pools` .54 left, 1.24 before her, 1.94 right; `false_images` fades from .75, gone .95 |
| mawgrim | fire head .77 | frost .57, venom 1.0 | roars (1.8) | `head_slam` 1.37; `fire_breath`, `frost_breath`, `venom_breath` 1.05 to 2.40, from its right to its left; `fourth` (4.23): the egg cracks 1.1, the head is out 2.2, all roar 2.9 to 3.6 |

- **After `fourth`, play Mawgrim's movements that end in `_4`** (`idle_4`, `attack_4` ...): the plain ones show three heads and a closed egg.
- Places to hang effects on: Murkroot `brew`, `hand`; Mawgrim `mouth_a` fire, `mouth_b` frost, `mouth_c` venom, `mouth_d` the newborn.
- Four names differ from `mobs.json`: `dash` is `spear_dash`, `rain` is `healing_rain`, `rise` is `rise_again`, `heal` is `regrow`.
- Speeds at which the feet hold still (m/s, walk and run): trolls 1.04, 5.84; Murkroot 1.34, 4.26; Mawgrim 1.34, 4.67; leech .19, .62 (it will slide at the game's speed). The others are not measured.
**What is weak:** on some of the warrior's sets (05, 10, 12) small dark patches of the cloth beneath come through the plate: being mended. Sets 03 to 08 and 10 are up to 4k over the 24k for both bodies in one file. The trolls stand 2.8 m bent, not 3; shaman, archer and witch are taller than their data because of plume, hood and hat. Mawgrim's fourth head hides behind the king's from some sides.
**Not tested:** not seen in the game, judged in still moments. The cure was tried on one creature in Godot, and run over all.
**Origin:** made here by script (`tools\zite\make\mobs_c\`, `armor_w\`); movements of those on two legs partly lent (Mixamo, may be used: Robin, 2026-12-29).
