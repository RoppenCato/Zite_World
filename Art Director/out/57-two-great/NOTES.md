# Drop 57: a great weapon in each hand, Bladestorm, Second Wind (Percy, AD, 2026-12-31)

What they do and their names are Robin's (his plan of 2026-12-31). How they look is mine. The blows are built as the ones he likes in the survival game: a step of 28 to 32 cm, the hips 35 cm forward, the back heel rising, the hips first and the weapon's head last.

**To take:** `out/game/models/hero/hero_m.glb` and `hero_f.glb`. Seven new movements in each, 102 now. Every old movement and every mesh is as it was, compared piece by piece.

| Movement | Seconds | Lands | What it is |
| --- | --- | --- | --- |
| `ready_two_great` | 2.40, loop | | low, both weapons up and spread |
| `run_two_great` | 0.63, loop | | made for 5.4 m/s; both trail behind him like wings. Left foot lands at nought, as in every gait |
| `swing_two_great_r` | 1.00 | 0.35 | the right one over the top and down to his left |
| `swing_two_great_l` | 1.03 | 0.37 | the left one, down to his right |
| `heavy_two_great` | 1.33 | 0.56 | both at once, over his head, into the ground before him |
| `bladestorm_loop` | 0.60, loop | | one turn to his left, both hands on ONE great weapon, low and leaning out against it |
| `breathe_walk` | 2.40, loop | | made for 2.16 m/s (40 % of his run); one deep breath over six steps |

**How to use them**
- All three blows begin and end in `ready_two_great`, so they can follow each other in any order.
- The left weapon goes in the place `L` (not `arm`).
- `back.gd` lays its own swing of arms and back over "run". Leave `run_two_great` and `breathe_walk` out of that: theirs is in the clip.
- Bladestorm's beat is 0.5 s, the turn 0.6 s. Played 1.2 times as fast, one turn is one beat. The turning is in the clip, as in `spin_loop`. It holds one weapon: put a second one away meanwhile.
- `breathe_walk` goes with one weapon, two, or none. In 6 s he breathes two and a half times.

**Checked:** him and her, with the greatest axe, sword and mace, in the plate of tiers 10, 11, 12 and the made sets 11, 12 (210 combinations, every pose, in cells of 2 cm). Run and walk: nothing touches. The stand: clear but for one mace that brushes her skirt.

**What is weak:** in the two single blows the butt of the haft grazes the plate skirt or a pauldron for a few poses in the middle of the stroke; in the heavy blow and Bladestorm now and then a pauldron. In the pictures I looked at (300 to 640 pixels) it does not show.

**Not tested:** in the game. With a shield on the arm in `breathe_walk`. In magicians' robes.

**Made by** `tools/zite/make/moves/two.py`; nothing from outside. Again: `more.py`, then `hero/export.py clips=.. to=work/hero/two`, then `hero/add_clips.py work/hero/two`. My viewer held a left-hand weapon by the shield's grip; that is mended (`look.py`: `hold=L:` a weapon, `hold=arm:` a shield). No earlier movement had a blade in the left hand.
