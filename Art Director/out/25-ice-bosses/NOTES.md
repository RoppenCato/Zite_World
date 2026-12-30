# Drop 3u: the two bosses of the ice (Percy, AD, 2026-12-30)

**What:** `out/game/models/bosses/hrimgar.glb` (28,900 triangles) and `isolde.glb` (27,500).
**The ideas (mine):**
- **Hrimgar**, king of the giants: a blue giant with real antlers and icicles in his beard. An axe like northern light, his stool on his belt, and he toasts you before he fights. When he dies he sits down with his cup.
- **Isolde**, who waits for somebody: a gown of ice petals with winter roses, a crown of burning candles, a clock with hands for a halo, his red cloak still over her shoulder. When she dies she listens once more.

| Boss | attack | attack2 | special blows | walk / run, m/s |
|---|---|---|---|---|
| hrimgar | 1.08/2.40 | 1.26/2.80 | ring_slam 1.62/3.60, avalanche 1.53/3.40, axe_throw 1.30/2.90 | 1.93 / 5.73 |
| isolde | .90/2.00 | .81/1.80 | frost_lances 1.30/2.90, ice_floor 1.22/2.70, ice_tomb 1.57/3.50 | floats, made for 1.4 / 5.0 |

(The blow lands / the movement's length, seconds.) Both: enter 2.4, roar 1.6; `cast` goes round in 1.6 and 2.0.

**For the game:** the bosses' scripts still call general movements where these have their own: `out/FOR-THE-GAME.md`, point 7.
**Weak:** Isolde's hem dips up to 38 cm into the ground in `run`; falling, Hrimgar moves .42 m from his place.
**Not tested:** nothing seen in the game; judged from still moments.
**Origin:** made here by script (`tools/zite/make/mobs_c/`); walks partly from Mixamo (Robin, 2026-12-29: may be used).
