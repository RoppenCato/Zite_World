# Drop 14: all of it together, measured in the running game

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Seven moments recorded from the game into files, silently; the levels and choices are mine.

**Hear it**, both from the running game:
- `the-dawn-in-the-game.mp3`, 5 dB louder than in the game: 0:09 the third crystal, 0:13 the great one begins, 0:40 the dragon falls out.
- `storm-dive-legendary.mp3`: 0:00 a storm by the sea at Gull's Rest (0:10 thunder far off), 0:22 a dive (0:27 the chest, 0:34 no breath left, 0:37 he comes up), 0:46 a legendary piece in the middle of a fight (0:51). The first two 6 dB louder than in the game, the fight as it is.

## The four questions

1. **Does the song of the dawn stand clear over wind and dunes? Yes.** 8 dB over the air in all, about 12 when the crystal opens (my rule: 6 to 7). In a sandstorm 3 to 5 on the climb and 11 at the opening. One fault: when the dragon falls out, the jingles `learn` and `quest_ready` sounded in the same instant as its first tone. And the land's own song began 1 to 4 seconds after the last note.
2. **Does anything new stand too high? Two things, both mended.** In the storm by the sea the storm and the coast's own wind lay on each other: the music was only 2 dB over them. And the waves stood up to 4 dB over the music when he swims.
3. **Does a sound come so often that it tires? One would have.** The dragon breathes every two seconds of every fight and had four takes. Now eight, a little softer, and its voice in only half of them. In peace it calls less than once a minute: right as it is. The storm had two hard gusts that came back every 42 seconds: gone. The bubbles have no sound of their own, only the slow ones in the water's bed. Rain on a roof does not exist: the game does not know that he is under one.
4. **Is anything asked for that has no sound? No.** 485 names, the test `sounds` without a fault, no "no sound" in any log, nothing without a row in 37 minutes of `first_hour`, nor in `dawnling`, `sunken`, `drops`. `m_cataclysm_go` and `_hit` play good stand-ins.

## The seven moments

dB; "over" is the music over the air of the place, then the loudest effects over the music.

| Moment | As landed | With this drop | |
| --- | --- | --- | --- |
| Dawn, third crystal to the end | +8.3 / +6.1 | +9.4 / +2.3 | the first tone of the dragon stands alone, 25 s of wind after the song |
| Storm, Gull's Rest | **+2.1** / -3.4 | **+6.7** / -4.2 | |
| Under water, sunken chest | +5.9 / +0.1 | +7.3 / +3.3 | waves -22.5, now -30.7 |
| Legendary in a fight | +6.8 / +16.9 | not touched | its light 20 dB over the fight in its best octave; the limiter takes 0.7 dB at most |
| Five scrolls | +6.0 / +6.5 | +6.4 / +6.5 | 5 in 8 s, three takes: fine |
| Millbrook in the rain | +5.3 / -5.4 | not recorded again | larks and bees went on in the rain; see the lines |
| The dawnling in a fight | breath 2 to 3 over the music | level with it | |

## What to take

**`out\game\sounds\` whole, with `index.json`.** Changed: `dawnling_breath_*` (8 takes), `weather_storm`, `water_under`, `air_stormcoast*` (1.5 dB down), `wave` (3 dB down). New: `swim_under` (8), `breath_out` (3).

**`lines.diff`**: `git apply "Sound Director/out/drop-14-together/lines.diff"`; it fits main at e9c295ce. Without it nothing breaks, but the storm is only half mended. No number in `game\data` needs to change.

| Where | Now | Better |
| --- | --- | --- |
| `score.gd` `_learned`, `_quest` | always heard | silent while `DawnScene.phase` runs |
| `score.gd` `_air`, the land's beds | full in the rain | 60 % down at full rain |
| `score.gd` `_air`, single day calls | go on in the rain | none above 0.4 rain |
| `voices.gd`, after the last note | the land's song after 1 to 4 s | after 25 s |
| `snd.gd`, `wave` | full | half while he swims |
| `snd.gd` `WET` | six names | and `swim_under`, `breath_out` |
| `heard.gd`, `breath_out` | plays `water_low` | its own sound |
| `hero.gd`, a stroke under water | `swim`, pitched down | `swim_under` |
| `bag_tools.gd:16` `hang` (not in the diff, not tried) | `ui_bag_open` | `Snd.play("bag_hang")` |

## Not done, not tested

- (Both done since, see drop 16.) `swim_under` was 10 dB under the music in the last recording, so I lifted it 5 dB afterwards. That is reckoned, not recorded (no room at the gate); in `storm-dive-legendary.mp3` the strokes are still the softer ones.
- The rain lines were recorded at Gull's Rest, not again in Millbrook.
- The old near sounds (a boar's cry, a wolf's bite) still stand at the ceiling (`max_db`): open since drop 9.
- All sounds are 120.6 MB, budget 120. Deleting the four unused starter songs (`music_snow_0`, `_dark_0`, `_coast_0`, `_cave_0`) makes it about 118.

**Origin and licence:** nothing new from outside; the new takes are made of what drops 11 and 13 were made of. Name by name in `CREDITS.md`.
