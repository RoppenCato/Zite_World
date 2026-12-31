# Drop 17: his own blows

By Melvin, SD, 2026-12-31, for version 3 (2a4f9d01). **Nobody has heard it.** Robin wants "normal world of warcraft combat" (2026-12-31): a right click, and the plain attack goes on by itself. How it sounds is my choice.

**Hear it**, all from the running game:
- **`a-long-fight.mp3`**, 2 dB louder than in the game: 0:00 one boar with the sword as it was, **0:26 the same now**, 1:07 a great axe with all he has, 1:39 a magician with a staff.
- `each-weapon-before-and-now.mp3`, 5 dB louder, each weapon first as it was and then as it is: 0:00 sword, 0:18 axe, 0:36 mace, 0:55 greatsword, 1:18 great axe, 1:42 great mace, 2:05 staff, 2:28 wand.
- `dodge-ring-map-mounts.mp3`: 0:00 dodge in plate, 0:05 in cloth, 0:10 Tab through six foes, 0:16 the map, 0:26 Moonstag, 0:39 Emberlion, 0:52 Starwyrm.

## What Roland, GD asked

**1. Is the plain swing light and varied enough for a whole fight? Now, yes; but it was not the swing that tired.** 80 seconds against one boar, counted:

| | Before | Now |
| --- | --- | --- |
| his groan | 33 times, 4 takes | 12 |
| the boar's cry of pain | 27, 3 takes | 14 |
| a bright clank each time he is struck | 33, 5 takes | a dull knock, 30, 10 takes |
| his swing, his hit | 30, 8 and 6 takes | 30, 8 and 10 takes, all new |
| all sounds together | 263 | 226 |
| the loud moments | -18 dB | -23.5 dB |

**2. Does the whoosh go with the blade?** With the sword it did. With the great axe it came .04 to .14 s too early, with the great mace .05 to .22. Now each is timed back from the landing, and is loudest a hair before the hit (.01 to .03 s; the great mace's third .07). A great axe has a slower, deeper one than a greatsword, as you thought.

**3. Staff and wand:** eight takes each (there were four), an octave lower, small and round. The staff has a shot of its own.

## New and changed

| Sound | Takes | For |
| --- | --- | --- |
| `swing_light`, `swing_heavy` (new inside), `swing_blunt`, `swing_great` (new) | 8 each | sword, greatsword; one-hand axe and mace; great axe and great mace |
| `strike_flesh`, `strike_flesh_heavy` (new inside), `strike_flesh_axe`, `_mace`, `_maul` (new) | 10 each | sword; greatsword and great axe; axe; mace; great mace |
| `struck_plate`, `struck_cloth` (new) | 10 each | he is struck himself. What he gives and what he takes sound different now |
| `m_wand`, `m_wand_hit` (new inside), `m_staff`, `m_staff_hit` (new) | 8 each | her plain shot |
| `crit` | 4 | made anew, the slap leads |
| cast, flight and leaving of Fireball and Frostbolt, cast and leaving of Thunderbolt | 3 to 5 | more takes. The Fireball's flight was louder than a blow, now 10 dB softer; the Frostbolt's lowered in the same way, by reckoning |
| the cries of 47 kinds of foe | as before | **the same cries, softer near by**: they lay 8 dB over his blow when the foe stood before him, whatever `index.json` said. Bosses are untouched |

The old hits were a bump, two thirds of them under 250 Hz. Robin has said what he wants instead: "a sharp fleshy slap" (2026-10-16, `Baldr\craft\sound.md`). So swings and hits are built on those of his survival game, whose blows these are.

## How the game uses it

**`blows.diff`**, tried in my copy of the game; it applies to `main` at 2a4f9d01. `git apply` from `C:\dev\Zite World`.
- `heard.gd`: `SWINGS` and `BITES` choose by `Hero.arms`; `swing(loud, lands)` waits so that the whoosh meets the blow; his groan at small blows at most every 7 s, at hard ones (over 12 % of his health) always.
- `warrior.gd`: `Heard.swing` is given the seconds that `Moves.play` returns. Earthshaker and Faultline get the weapon's own swing in place of their `_cast`.
- `magician.gd`: the staff's own shot.
- `mob.gd`: a foe cries at a plain blow every 4 to 7 s, at a crit or a hard one always.

**Files without lines, or lines without files: nothing breaks.** But without the lines `swing_blunt`, `swing_great`, the new hits by weapon, `struck_*` and `m_staff` are not heard, and the groans stay.

## The three open recordings

| | Measured, with the real keys | |
| --- | --- | --- |
| The dodge | once at each press, 4 to 7 dB over the rest | right |
| The ring | -39 dB, just heard at each Tab | right. Letting go plays nothing: `aim_at(null)` never calls `target_off`. I would leave it so |
| The map | open, zone in, zone out, shut: once each, none doubled | right |
| The mounts at 60, 100 and 150 % | one sound for each round of the legs, every .57, .60 and 1.10 s; -32, -30, -27 dB | right, they still climb |

## Open, and not tested

- The recordings run at 30 pictures a second. At 60 the hit should follow the whoosh a little closer: reckoned, not measured.
- Of the foes' softer cries only boar, wolf and scavenger were recorded in a fight. The other 44 kinds got the same rule, by reckoning.
- The special attacks of foes (`goblin_scavenger_stab` -17, `meadow_wolf_leap_tell` -17) are still louder than his blow (-21.5). The warnings should be; the stab need not. Not touched.
- Earthshaker and Faultline with the new swing: not listened for by themselves.

**Origin and licence:** nothing downloaded. Swings: one free recording of a sabre that we had (Still North Media, CC0) and the survival game's swings (remaxim and qubodup, free for any use). Hits: the survival game's from Baldr's library (Joseph Sardin, independent.nu, Kenney, qubodup, rubberduck: CC0; Mo'ad's wood chopping: any project, not to be sold again unaltered, here cut and layered). Staff and wand: Kenney (CC0) and our own reckoning. Name by name in `CREDITS.md`.
