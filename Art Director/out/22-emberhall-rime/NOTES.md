# Drop 3r: Emberhall and Rime (Percy, AD, 2026-12-30)

**What**, in `out/game/models/`: `town/emberhall` (14) and `town/rime` (10). Also newer: Mistveil's `bell_tower` (its windows stand out from the wall), Stiltmere's `deck` (plain, so that it can repeat).

**Emberhall (the idea is mine):** roofs like knitted caps under snow, each with an animal asleep on it: a red bear whose paws are the great hall's door posts, a fox with his tail along the eave, a ram and a lamb, an owl in a nightcap on the watchtower, a blue mammoth on the giants' hall. Lamps are snow globes with a lit house inside. The giant's tent is a quilt over his spoon and fork. On purpose no dragon heads, round shields or grey timber, so that it does not look like Robin's Viking game.

**Rime (mine):** frosted glass in pale blue and rose, its walls glow a little at night; frozen fountains for towers, two swans making a heart over the gate, two frozen dancers with something still warm between them, an empty shell for a throne with a rose left on it.

**Solids** (the file's x and z, metres)

| Piece | Where |
| --- | --- |
| great_hall | paws x ±3.85, z 8.1 (half 1.0 x 1.3); stove (0, -5.1), 2 x 1.5; benches by the back wall x ±4.6 and ±9.4, by the front wall x ±9 |
| giants_hall | tusks down at x ±6.9, z 13, curling in to x ±4.7, z 15.2, from 0.7 to 1.9 high; bed (-4.5, -5), 9 x 3.2; stove (5.6, -5.4); pillars x ±5.7, z 4.6, radius 0.95 |
| giant_tent | poles at (-1.75, 0.45) and (1.85, 0.15) |

**Taller than the game's list:** Rime's tower 30.6 (26 to 28), keep 37.3 (34.6), wall 12.7 (about 11). The extra is only points of ice.

**Weak:** Rime is very pale in full sun: the snow under it should be bluer than white. The great hall is dim inside without the game's hearth light. Ice hangs over the tower's lowest windows. The shared quest_board has green tufts that look odd on snow.
**Not tested:** nothing seen in the game: doors, solids, joints, the camera inside the halls. The backs of the houses were not looked at.
**Origin:** made here by script (`tools/zite/make/build_a/emberhall.py`, `rime.py`, `scene.py`).
