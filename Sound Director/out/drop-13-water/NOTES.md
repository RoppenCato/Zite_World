# Drop 13: under the water, and the elixir

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Measured; the choices are mine.

**Why:** Robin's additions: "elixirs increasing stats/water breathing/other stuff"; diving and the sixteen sunken chests.
**Hear it:** `a-dive.mp3`, 8 dB louder than in the game: 0:04 he goes under, 0:10 a sunken chest, 0:18 his breath grows short, 0:27 he comes up and breathes, 0:32 an elixir, 0:36 another.

| Sound | Takes | What |
| --- | --- | --- |
| `water_under` | bed, 42 s | a dull weight, slow bubbles, now and then a far tone of the Zite |
| `water_dive` | 3 | the plunge, and the world above is gone |
| `water_rise` | 3 | his head breaks the surface, water runs off him |
| `water_breath` | 3 | the first breath after a long dive: in, quick and deep, and out |
| `water_low` | 3 | the heart and bubbles that get away from him (not asked for; mine) |
| `chest_sunken` | 2 | a dull lock and bubbles; its light rings clearly all the same |
| `elixir_drink` | 3 | the cork, three swallows, then it goes through him, warm, 3.4 s |

## How the game uses it (Neil, Keith)

- `Snd.bed("water_under", 1.0)` while his head is under, 0 when he is up. `water_dive` and `water_rise` as the head goes through the surface.
- `water_breath` 0.3 s after `water_rise`, only if he was under for more than about 8 s.
- `water_low` every 2 s when 6 s of breath are left; that way the ring of bubbles needs no number.
- **Everything else dulls down there.** That is half of the effect: a low-pass at 700 Hz on the buses `Effects`, `World` and `Outside`, in 0.2 s, as `walls` does in `_ambience`. The music at half. Then `water_*` and `chest_sunken` must be played on a bus of their own (`Water`, straight to the master), or they are dulled twice.
- `elixir_drink` in the place of `potion_drink`; the glow at 1.0 s.

**Tested in the running game** as sounds alone, on dry land. **Not tested:** in its water.
**Origin and licence:** dive, bed, swallows: soundbox's, made here; splashes, breath and hull water: free recordings; lock and lid Kenney's (CC0); harp, strings Versilian's (CC0). Name by name in `CREDITS.md`.
