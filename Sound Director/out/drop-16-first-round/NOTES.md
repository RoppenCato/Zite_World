# Drop 16: after Robin's first round

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Robin's notes 3, 4, 5, 9, 22 and 25 of round 1 (`Game Developer\docs\playtests.md`); how it sounds is my choice.

**Hear it**, both from the running game:
- `the-three-mounts.mp3`, 5 dB louder than in the game: the call and then the run of each: 0:00 Moonstag, 0:05 it runs; 0:16 Emberlion, 0:20 it runs; **0:32 Starwyrm, 0:36 it glides**.
- `roll-target-map.mp3`, 6 dB louder: 0:01 ten swings into the air, 0:17 three rolls in plate, 0:26 three in cloth, 0:35 five enemies chosen, 0:39 let go, 0:40 a person, 0:41 the map opens, out, in, out, in, shut.

## New

| Sound | Takes | What | Call |
| --- | --- | --- | --- |
| `dodge_roll` | 6 | a push, cloth, the foot that catches him; soft | the magician |
| `dodge_roll_plate` | 6 | the same, small irons settle with him | the warrior |
| `target_on` | 3 | a small dark tap, a breath of ember | `Snd.play("target_on")` |
| `target_off` | 3 | the same, smaller, falling | |
| `target_folk` | 3 | wood and one warm glass | |
| `ui_map_zone_in`, `ui_map_zone_out` | 4 each | a painted leaf laid on, two glasses up; lifted off, two down | `Ui.sound("map_zone_in")` |
| `mount_moonstag_run`, `mount_emberlion_run`, `mount_starwyrm_run` | 6 each | one round of its legs, or one beat of its wings | `mounts.diff` |

**Changed:** `ui_map_open`, `ui_map_close` (four takes, at once at the key), `swing_light`, `swing_heavy` (eight takes, the first five as they were), `miss` (six), the three mounts' `_call`.

`dodge_ready`: **nothing**, mine. Every three seconds of play it would be the most heard sound in the game; a light on the icon says it.

## The questions

**Do the mounts climb? They did not; now they do.**

| | Level | The call | At a run | Loudness of the run |
| --- | --- | --- | --- | --- |
| Moonstag | 20 | its cry, a harp with two notes of the Zite's call | light hooves, two and two, a little light | -32.0 |
| Emberlion | 40 | its roar, two horns with three notes | great soft paws, the ground gives, fire off its mane | -29.6 |
| Starwyrm | 60 | two wingbeats, the ground shakes, two voices of a dragon, horns and men with the whole call, stars fall | no foot at all: a wingbeat as wide as a sail, stars behind it | -27.1 |

Found on the way: at a run the wyrm **glides .34 m over the ground** (Percy, AD's drop 07), yet the game played its claws in gravel, seven a second. The stag and the lion bound, hind feet and then fore feet, but were heard as an even patter. `mounts.diff` plays one sound for one round of the legs, so it stays with them at any speed. **Without it the new `_run` sounds are not heard.** It fits main, and Dale's branch at 83bc94da.

**Is `miss` good ten times in a row? No**, and it is not needed: into the empty air the swing alone is right, and Neil's `swing(W, null)` does just that. Only quieter there: `Heard.swing(0.7 if to else 0.5)` in `warrior.gd`; at 0.5 it lies 1 dB under the music. `miss` stays for a blow at somebody that goes by. It was plain noise, now it is the end of a real swing.

**Name for the dodge**, `hero.gd`: `Heard.play("dodge_roll_plate" if Sheet.cls == "warrior" else "dodge_roll", null, 1.0, 1.0, "dodge")`. `dodge` stays for a foe's blow that misses him.

## The three open recordings of drops 14 and 15

| | Measured in the game |
| --- | --- |
| `dawn_calls` | twice, 1.4 s apart, its best octave 11 dB over song and wind; the great one begins 1.2 s after the second |
| `swim_under` | -36, 5 dB under the music, just heard: right |
| Millbrook in the rain | the music 6.8 dB over the air, was 5.3. A finch or a lark still sings now and then (`snd.gd`'s own birds): I would leave them |

## Not tested

- The dodge, the red ring and the new map were not there yet: I played their sounds by hand in the running game, at the camp. With the real things: not heard, not measured.
- The new speeds of the mounts.
- `swing_light` in the game; only `swing_heavy` was recorded.

**Origin and licence:** nothing new from outside. Hooves, paws, cloth, leaves, irons and swings are the free recordings we had, voices soundbox's (made here), harp, horns and choir Versilian's (CC0). Name by name in `CREDITS.md`.
