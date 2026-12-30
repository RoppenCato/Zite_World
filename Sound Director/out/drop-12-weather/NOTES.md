# Drop 12: the weather

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Measured; the choices are mine.

**Why:** "There should be weather effects" (Robin, 2026-12-30).
**Hear it:** `nine-weathers.mp3`, each at its full, 8 dB louder than in the game: 0:00 petals, 0:10 spores, 0:20 falling stars, 0:30 diamond dust, 0:40 mist, 0:50 rain, 1:00 storm with thunder far and near, 1:15 snow, 1:25 sand.
`a-fight-in-the-storm.mp3`: a storm at its full over a magician's fight, as loud as in the game.

| Bed (42 s, two channels, goes round) | What | A foe's cry over it, usually / the softest |
| --- | --- | --- |
| `weather_rain` | on leaves and earth, a drop close by | 32 / 8 dB |
| `weather_storm` | hard rain in gusts, wind that throws itself about | 15 / -1.5 |
| `weather_snow` | the wind low and soft, all else hushed | 19 / 7 |
| `weather_sand` | a dry roar, sand that hisses over stone | 17 / 3 |
| `weather_mist` | still air, drops from what one cannot see | 40 / 19 |
| `weather_petals` | a warm wind with a glint of harp, in the key of Sunblossom's song | 38 / 10 |
| `weather_spores` | small lights that wake and go out, in Moonwhisper's key | 48 / 26 |
| `weather_stars` | far threads of light that sink, in Evernight's key | 54 / 38 |
| `weather_diamond` | ice that glitters, in Frostfang's key | 30 / 17 |

`thunder_near` (4) and `thunder_far` (4): the crack and the sky falling downstairs; a walk behind the hills.

## How the game uses it (Keith)

- `Snd.bed("weather_" + kind, strength)`, strength 0 to 1; at 0 it goes by itself. Rain that becomes a storm: the one down while the other comes up.
- **In `snd.gd`** (Roland, GD): the three old rain beds in `_ambience` go (`rain_light`, `rain`, `rain_hard`), else it rains twice. Add the nine names to `OPEN_AIR`, so that walls dull them. Under a roof or in a cave: times `out`, as the old ones were.
- Thunder: `thunder_near` when the flash is nearer than about 250 m, else `thunder_far`, in the place of `thunder`. Near: at once to 0.7 s after the flash; far: 1.5 to 4 s after it.
- Diamond dust, spores, stars and petals are quiet on purpose: they are seen first.

**Tested in the running game:** the storm at its full under a warrior's fight, with both thunders. **Not tested:** the other eight there, and any of them with the real weather.
**Origin and licence:** rain, wind and snow are free recordings (BigSoundBank and others) and Baldr's; the sandstorm is soundbox's, made here; harp Versilian's (CC0); glass and stars our own reckoning. Name by name in `CREDITS.md`.
