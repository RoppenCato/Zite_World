# Drop 3y: the creatures of the Dragonspine, Gorrok, Skarn and Vyrathax; 85 files mended (Percy, AD, 2026-12-30)

**What:** `out/game/models/mobs/`: kobold_digger, kobold_candler, harpy, mountain_troll, stone_golem, rare_lodestone, young_wyvern; `bosses/`: gorrok, skarn, vyrathax. Mobs at most 13,000 triangles; Gorrok 20,600, Skarn 8,100, Vyrathax 33,700.
**The ideas (mine):**
- the digger's hat is a saucepan with a candle on it; the candler's hat is one great candle, with a moth
- the harpy admires herself in a hand mirror; the troll carries a forest and a goat on his shoulders
- the golem has one foot in a barrel; the lodestone wears a magnet, and everything he pulled along sticks to him, down to a ship's anchor
- the young wyvern still wears the top of his eggshell; it slips over his eyes
- **Gorrok** has crystal fists with rings, the town clock for a buckle (stopped at ten past four), and a mine cart full of crystals on his back
- **Skarn** has organ pipes of crystal on his back and three bats asleep under his shoulder; when he falls they fly round and settle on the heap
- **Vyrathax** wears a collar of storm clouds and walks on the wrists of her wings; a weathercock on one horn turns in her wind

**When each blow lands** ("a of b": the blow at a, the movement b long, seconds). All at .45; `cast` goes round.

| Creature | attack | attack2 | specials | walk / run, m/s |
|---|---|---|---|---|
| kobold_digger | .45 of 1.00 | .50 of 1.10 | rubble .84 of 1.87 | .79 / 3.76 |
| kobold_candler | .42 of .93 | .47 of 1.03 | wax_fire .81 of 1.80 | .34 / 2.07 |
| harpy | .43 of .97 | .51 of 1.13 | swoop .72 of 1.60; windup 1.23; fly .60 goes round | in the air |
| mountain_troll | .81 of 1.80 | .90 of 2.00 | slam .91 of 2.03 | .75 / 3.05 |
| stone_golem | .81 of 1.80 | .90 of 2.00 | stomp .96 of 2.13; skin 2.40 goes round | .87 / 3.14 |
| rare_lodestone | .81 of 1.80 | .90 of 2.00 | stomp .96 of 2.13; lode draws in at 1.2 of 2.60 | .87 / 2.97 |
| young_wyvern | .45 of 1.00 | .58 of 1.27 | breath 1.35 to 2.5 of 3.00; fly .90 goes round | 1.14 / 5.63 |
| gorrok | .86 of 1.90 | 1.03 of 2.30 | king_slam 1.16 of 2.57; throw_rock .56 of 1.23; sit 12 goes round | .99 / 3.7 |
| skarn | .93 of 2.07 | 1.12 of 2.50 | colossal_stomp 1.12 of 2.50; beams: arms up from .9, fires 1.44 of 3.20; shield_crystals planted 1.3 of 2.90 | 1.10 / 3.9 |
| vyrathax | .63 of 1.40 | 1.0 of 2.20 | lightning_rings 1.2 of 2.70; storm_breath 1.55 to 3.2 of 3.40, her right to her left; fly 1.50 and dive 1.00 go round; death 3.40 | 1.71 / 8.73 |

**Also in this drop**
- **85 files of all kinds** had corners without a way they look, which can make a picture go black for a moment. Mended: `out/FOR-THE-GAME.md`, point 9.
- **`models/mobs/paces.json`:** the speed at which the feet hold still, for all 56 creatures that walk: point 8.

**For the game:** no tint on the lodestone. Gorrok's `sit` is made for a seat 2.90 m high. Vyrathax has a `mouth` for her breath.
**Weak:** the candler walks at .34 m/s; faster, and his feet slide. Gorrok's orange beard in twists is the last thing here that could remind of the north; I left it, because clock, cart and crystals say something else.
**Not tested:** nothing seen in the game, not Gorrok on his throne either; judged from still moments.
**Origin:** made here by script (`tools/zite/make/mobs_b/`); some movements partly from Mixamo (Robin, 2026-12-29: may be used).
