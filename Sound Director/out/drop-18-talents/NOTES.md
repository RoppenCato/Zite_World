# Drop 18: Robin's new talents and skills

By Melvin, SD, 2026-12-31, for round 3. **Nobody has heard it.** What the skills do is Robin's (his plan of 2026-12-31); how they sound is my choice.

**Hear it**, all from the running game with the real skills, 5 dB louder than in the game:
- **`his-new-skills.mp3`**: 0:00 Storm of Steel as it was, **0:07 the same now**, **0:13 Bladestorm**, 0:24 Second Wind, he, 0:32 she, 0:40 Executioner (a kill, then the great blow), 0:46 two great weapons (axe right, mace left).
- **`her-new-talents.mp3`**: 0:00 the Dawnling takes fire, 0:12 a wild phoenix comes out of a Fireball and hunts until 0:29, 0:30 lightning with bolts of Static Overload, 0:42 Cold Blood, once, among the Frostbolts.

## A fault found on the way

**Storm of Steel blew its war horn at every beat**: on tape 11 times in one storm. A skill without a `_hit` of its own plays its whole sound again for whoever it strikes. With a storm every 10 s that would have been a horn without end. Now: `w_steelstorm_hit`, and no horn at all in `w_steelstorm`; the horn belongs to the Bladestorm, once a minute. The storm's loud moments went from -8 to -23 dB. By the code the horn stops with the files alone, without a line; I recorded it with the lines.
Faultline did the same with its whole quake, for every foe in its way: `w_faultline_foe`, needs its line.

## The sounds

112 files, 1.0 MB. Loudness as on tape; his plain blow is -21, the music about -31.

| Sound | Takes | dB | What it is |
| --- | --- | --- | --- |
| `w_bladestorm_cast` | 2 | -20 | horns, a foot set, the first great turn |
| `w_bladestorm_turn` (new name) | 8 | -27 | **one turn of the great blade for each beat**, loudest a hair before the blow |
| `w_bladestorm_loop` | 1 | | the wind round him; no beat of its own, for a loop begins anywhere |
| `w_bladestorm_hit` | 12 | -24 | 0.19 s, flat, no tail |
| `w_bladestorm_end` | 2 | -27 | the last turn slows, the weapon's head goes to the ground, one breath out |
| `w_steelstorm` (new inside), `_loop` (new inside, softer), `_hit` (new) | 3, 1, 10 | -24 | light and quick, under the Bladestorm by 4 dB |
| `w_second_wind` | 1 | -27 | the man's breath with a voice in it is out; drum and warmth stay |
| `w_second_wind_breath`, `w_second_wind_breath_f` | 6, 6 | -27 | **one** breath, in and out, 2.1 s; only air, no groan |
| `executioner_ready` | 4 | -31 | short, dark, two low notes |
| `executioner_blow` | 5 | -22 | lies under the blow that uses it: iron and a low bell |
| `static_overload_hit` | 10 | -26 | 0.2 s, dry |
| `cold_blood_on` | 8 | -35 | a breath of cool air, one soft glass |
| `wild_phoenix_cast`, `_loop`, `_hit`, `_end` | 3, 1, 8, 2 | -22 to -26 | fire that catches, hard wings, a hawk's scream; no song as `m_phoenix` has |
| `dawnling_sunfire_on` | 2 | -26 | its own voice, and flame that runs down its back |
| `dawnling_sunfire_breath` | 8 | -32 | lies on `dawnling_breath_fire` |
| `dawnling_sunfire_wing` | 6 | | lies on `dawnling_wing` |
| `w_faultline_foe` | 6 | -25 | stones against one foe |

`static_full` now rings at most once in 1.5 s: with five charges it rang at every leap of the lightning.

## Two great weapons

**Drop 17's sounds bear it; no lighter set is needed.** A great axe and a great mace, 40 s: 35 blows a minute, never nearer than 0.6 s to each other, nothing piles up. But both hands sounded alike. So the left asks for the same sounds 4 dB softer and a little higher, by its own weapon: an axe stays an axe.

## The lines

**`talents.diff`**, on Neil's branch at 214ef723; tried in my copy of it, no fault. `git apply` from the repo's root.
- `heard.gd`: the two storms play only their own short hit, four foes at the most, 0.035 s apart; the left hand softer; `_foe`.
- `warrior.gd`: `_turn` at each beat, `_end`; the breath his or hers, each calmer than the last, cut when a charge or a dodge ends it.
- `BREATHES` 2.4 instead of 2.0: Percy, AD's `breathe_walk` (drop 57) takes 2.4 s for a breath, in 0.96 s, out from 1.1 s. The sound is cut to that.
- `hero.gd`: in the Bladestorm he turns once in 0.5 s (it was 0.43), one turn to each blow.
- `extras.gd`: `executioner_ready`, `executioner_blow` once a skill, `cold_blood_on` only when it comes new.
- `called.gd`, `dawnling.gd`: the phoenix's loop and end; the three of Sunfire.

**Without the lines nothing breaks**, but the turns, the ends, her breath, Executioner, Cold Blood, the phoenix's loop and Sunfire's layers are not heard.

## Open, and not tested
- Robin's ear: is the Bladestorm grand enough, is the breathing right, is Cold Blood worth hearing at all.
- `dawnling_sunfire_wing` in its place: it flies its loops only at rest, and my scene is a fight.
- The breath begins with the key, the walk's breath when he begins to walk; if he stands first, chest and sound part.
- Twenty foes at once: I had six. More than four a beat are not heard, by the line above.
- Bladestorm with a great weapon in each hand, and the breath cut short by a dodge, were not recorded.

## Origin and licence

The breaths and the hawk's cries: soundbox (MiDashengLM-Gen, Apache 2.0), made on this computer, ours. All else from the free recordings the studio already had, and reckoned. Nothing new from outside. Which file has what: `out\game\sounds\CREDITS.md`. Recipes: `sfx\zw\talents.py`, `steel.py`.
