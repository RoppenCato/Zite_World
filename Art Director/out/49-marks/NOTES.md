# Drop 49: the ! and ? over people (Percy, AD, 2026-12-30)

Robin, 2026-12-30: "The exclamationmark and questionmark art needs updating so it looks more clear and is easier to see."

**What:** `out/game/ui/marks/`: `mark.png`, `ask.png` (gold), `mark_grey.png`, `ask_grey.png` (not yet), 256 wide, in their own colours: **draw them with white, not tinted**. And `*_small.png`, 64 wide, flat, for the small map and the great one, at 20 to 28 points.
Broad and cut like a gem, a dark edge a tenth of their width all round, a cut stone for the dot. The old ones were thin and had hardly an edge; over leaves they were gone.

**In the game:** `marks_over_heads.patch` for `src/ui/plates.gd` (from the root, fits `main` as of today; try it or write it your own way):
- 64 points instead of 38 near by, the grey ones 56, so that what he can do now is the larger;
- the smallest at a distance 0.66 instead of 0.5 (42 points at 40 m and on);
- lifted 12 points, with as much more room kept over the name.
The small ones are not wired: `src/ui/map.gd` `draw_mark` and `SIGN` draw white signs tinted; these want `Color.WHITE`.

**Looked at in the game** at 1920 x 1080: in Millbrook's square and from 40 m through the orchard, before and after (`marks.jpg`). The grey ones and the "?" only laid over pictures of eight places, not over a person in the game.
Made by `tools/zite/make/ui/marks.py`. Nothing from outside.
