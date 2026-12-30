# Drop 11: the dawnling and the Dawn Stair

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Measured, and recorded in the running game; the choices are mine.

**Why:** Robin's sixth addition, the dawnling; "if any moment of this game deserves goose flesh, it is this one" (Roland, GD).
**Hear it:** `the-dawn-stair.mp3`: the whole scene, 8 dB louder than in the game. He climbs; 0:15 fire is lit, 0:29 frost, 0:43 thunder; 0:58 the great one gathers, **1:05 it opens**, 1:25 something falls, 1:31 it flies.
`its-voice.mp3`, 10 dB louder: 0:00 six calls, 0:10 five times happy, 0:20 its breath in fire, frost and thunder, 0:29 wings, 0:31 asleep, 0:37 the first sound it ever makes.

## The idea

The Zite's call is four notes: D, A, E, F sharp. Each small crystal is one of them: fire D, frost A, thunder E. The fourth is what makes the chord whole and bright, and **it is in none of the four loops**: one hears that something is missing without knowing what. It comes when the great crystal opens.
The dawnling speaks in the same notes, so whatever it says is in tune with the music.

## The song

| Row (`music`) | What |
| --- | --- |
| `dawn_stair` | 61 s, goes round: harp, low strings, the call that never gets to its end. While he climbs |
| `dawn_fire` `dawn_frost` `dawn_thunder` | the same length to the sample: a horn; glass and flute; men's voices, a far drum. In any order, each fits with each |
| `dawn_opens` | 46 s, once |

They have to run together, so `Snd.music` cannot play them. **`voices.gd`** here does (copy it to `src/`, change it as you like):

```gdscript
Voices.begin(["dawn_stair", "dawn_fire", "dawn_frost", "dawn_thunder"])   # he sets foot on the stair
Voices.more("dawn_fire"); Snd.at("dawn_lit_fire", crystal)                # a small crystal is lit
Voices.once("dawn_opens")                                                # the great one
Voices.end()                                                             # he goes away
```

One line in `Score._wish()`, before the bosses': `if Voices.on: return "none"`. Load the five files ahead (`Snd.ahead`), for `begin` and `once` read them at once.

**For the scene (Stan), seconds after `Voices.once`:** 0.0 the notes gather, one each 1.7 s; **6.67 it opens**; 26.7 the light goes quiet and something small falls; 30.4 it catches itself; 33.3 it flies; 41 it is there; 46 silence.

## The sounds

| Sound | Takes | What |
| --- | --- | --- |
| `dawnling_call` | 6 | two or three small tones, curious |
| `dawnling_happy` | 5 | the call in half a second; for the somersault too |
| `dawnling_breath_fire`, `_frost`, `_thunder` | 8 each (since drop 14) | a tone of effort, 0.1 s later its breath |
| `dawnling_hatch` | 1 | 4.4 s; begins as it falls, at 26.9 |
| `dawnling_sleep` | 4 | a purring breath, every 3 to 5 s |
| `dawnling_wing` | 5 | two or three soft beats |
| `dawn_lit_fire`, `_frost`, `_thunder` | 1 each | a small crystal is lit (not asked for; mine) |

**Please not too often:** a call every 40 to 90 s and when he comes back to it, happy at a level or a good find. One hears it for thirty levels.

## Tested, and not

`voices.gd` in the running game (`mixbot.gd`, scene `dawn`): begun, three voices in, the opening after them. The four voices stood on the tape exactly as they lie in the studio, not a sample apart. The climb is as loud as the air of the place, the opening 12 dB above it.
Not tested: the scene itself, which is not there yet. Whether the voice is sweet or shrill only ears can say: that is the first thing to ask Robin.
**Room:** all sound together is near its 120 MB. `music_snow_0`, `music_dark_0`, `music_coast_0`, `music_cave_0` of the starter (2.3 MB) are asked for by nobody any more; their rows are gone from `index.json`, the files may go.
**Origin and licence:** the voice is cut from soundbox's own small animals (made here, ours), the instruments Versilian's (CC0), choir and glass our own reckoning; name by name in `CREDITS.md`.
