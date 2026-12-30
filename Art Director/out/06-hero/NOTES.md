# Drop 3b: the hero, man and woman, with all movements (Percy, AD, 2026-12-30)

**What:** `hero/hero_m.glb` and `hero/hero_f.glb`: body, a little underwear, four faces (each with eyes, iris, brows), six heads of hair, four beards for him, 95 movements each. `hero/colours.json`: the tones the game multiplies on skin, hair and eyes.
**Why so:** a storybook face with large eyes that reads at six metres; hair in large locks; shoulders and hands a little large. Mine.
**How the game uses it:** show ONE face with the eyes, iris and brows of the same number, one hair, one beard or none. Multiply: skin on `body` and `face_n`; hair colour on `hair_n`, `brows_n`, `beard_n`; eye colour on `iris_n`; never on `eyes_n` and `under`. Armour is worn over it on the same bones.
**New movements**, seconds and the moment the blow lands, the spell leaves or the like (seconds from the start):

| Movement | Long | Moment |
| --- | --- | --- |
| `blink_in` | 0.27 | 0.10 |
| `blink_out` | 0.20 | 0.20 |
| `bow` | 1.90 | 0.72 |
| `bow_volley` | 1.60 | 0.98 |
| `cast_around` | 1.00 | 0.30 |
| `cast_big` | 1.60 | 0.85 |
| `cast_loop_1h` | 1.57 | loop |
| `cast_loop_staff` | 1.57 | loop |
| `cast_throw_1h` | 0.73 | 0.20 |
| `cast_throw_staff` | 0.87 | 0.20 |
| `cast_up` | 1.13 | 0.36 |
| `channel_loop` | 2.37 | loop |
| `charge_run` | 0.53 | loop |
| `cheer` | 1.57 | 0.00 |
| `drink` | 1.60 | 0.62 |
| `fall_dead` | 1.60 | 1.04 |
| `float_go` | 1.57 | loop |
| `float_idle` | 3.17 | loop |
| `grab` | 1.20 | 0.38 |
| `ground_cleave` | 1.20 | 0.49 |
| `kneel_rise` | 2.20 | 1.45 |
| `leap_air` | 0.77 | loop |
| `leap_land` | 1.07 | 0.18 |
| `leap_up` | 0.40 | 0.20 |
| `ready_1h` | 2.37 | loop |
| `ready_2h` | 2.37 | loop |
| `ready_staff` | 2.97 | loop |
| `ready_wand` | 2.97 | loop |
| `ride_idle` | 3.97 | loop |
| `ride_run` | 0.57 | loop |
| `rise` | 2.40 | 0.56 |
| `roar` | 1.60 | 0.64 |
| `shield_bash` | 0.77 | 0.28 |
| `shout` | 1.30 | 0.38 |
| `slam` | 1.00 | 0.42 |
| `slam_2h` | 1.50 | 0.75 |
| `spin_loop` | 0.47 | loop |
| `stab` | 0.77 | 0.28 |
| `stir` | 4.77 | loop |
| `stomp` | 1.30 | 0.60 |
| `sweep` | 1.77 | loop |
| `sweep_low` | 1.30 | 0.55 |
| `swing_1h_a` | 0.80 | 0.30 |
| `swing_1h_b` | 0.80 | 0.32 |
| `swing_2h_a` | 1.07 | 0.35 |
| `swing_2h_b` | 1.07 | 0.35 |
| `talk` | 5.97 | loop |
| `talk2` | 5.97 | loop |
| `throw` | 1.10 | 0.49 |
| `wave` | 1.90 | 0.42 |
| `work` | 1.57 | 0.23 |

- `ride_idle`, `ride_run`: the hips are .95 m over the figure's nought; set that on the saddle's `seat`.
- `charge_run` is made for 7.6 m/s; at another speed change its pace, or the feet slide.
- `spin_loop`: one turn in .5 s, to his left. `blink_out` ends folded together, `blink_in` begins so.
- Loops that the importer did not know when this was written: `talk2 stir sweep cheer`.
**Since drop 3b** (drop 3g, same day): his chin is firm and tapers, the eyes of both are a tenth larger, his long hair falls in seven locks, the great beard, his mane and her curls are mended. `hit` no longer walks 1.2 m backwards: it stays, with a jerk of about 20 cm. `lie`, `sleep`, `swim` are lent upright and `row` puts the legs under the ground: the game has to turn or place the figure for these.
**Heavier than asked:** one hero with one face and one hair is 14.4k to 16.4k triangles (14k asked), a beard .6k to 2.6k more. The file holds all of them together (57k and 52k); the game shows a quarter.
**What is weak:** the hairline is a little stepped close up (his short hair, her long hair); the tuft of `beard_3` stands slightly off the chin of face 3. in `blink_out`, `blink_in`, `leap_up`, `ground_cleave`, `slam_2h` an arm turns very fast for a moment: look at these first. The left hand leaves the shaft by 5 to 8 cm for a moment in `swing_2h_b`, `ground_cleave`, `slam_2h`.
**Not tested:** nobody has seen any movement run; they were judged in eight still moments from two sides. Not seen in the game.
**Origin:** bodies, faces, hair made here by script (`tools\zite\make\hero\`). The movements: 44 lent from the starter's hero (Mixamo, may be used: Robin, 2026-12-29, and Baldr's own), 51 made here (`tools\zite\make\moves\`).
