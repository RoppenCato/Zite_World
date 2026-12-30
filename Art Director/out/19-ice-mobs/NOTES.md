# Drop 3o: the creatures of Frostfang (Percy, AD, 2026-12-30)

**What:** `out/game/models/mobs/`: ice_wolf, rare_snowmane, yeti, ice_elemental, frost_giant, frost_wraith.
**Why:** Robin: "There should be big variation of monster looks". A wolf whose breath curls, a snowmane with a mane like northern lights, a yeti in knitted mittens on a string, a giant who carries a house's front door on his belly and a signpost on his back, a wraith whose mask opens on a small face of light. The ideas are mine.

| Id | Triangles | Feet, walk and run (m/s) | Blow lands / clip's length (s) |
| --- | --- | --- | --- |
| ice_wolf | 9,812 | 0.97, 5.94 | attack .41/.90, attack2 .45/1.0, frost_bite .54/1.20; also windup, leap |
| rare_snowmane | 10,260 | 0.97, 5.94 (drawn 1.35 times larger: 1.31, 8.0) | as the wolf |
| yeti | 11,282 | 0.85, 4.74 | attack, attack2 .60/1.33, snowball .99/2.20 |
| ice_elemental | about 2,300 | floats, made for 1.4, 4.4 | attack, attack2 .60/1.33, ice_ring .90/2.0; cast_go |
| frost_giant | 13,413 | 1.16, 4.76 | attack, attack2 .86/1.90, cleave 1.17/2.60 |
| frost_wraith | 12,512 | floats, made for 1.4, 5.0 | attack .54/1.20, attack2 .63/1.40, wail .99/2.20; cast_go |

**For the game (Roland, GD)**
- `minds.json` has `"anim": "attack2"` for frost_bite (ice_wolf, rare_snowmane), leap (rare_snowmane), snowball (yeti) and cleave (frost_giant). Take those out and the clips with the blows' own names play.
- Every blow lands at .45 of its clip. Of the marsh creatures some do not yet (bone_archer attack, Mawgrim head_slam, latch, volley, great_hex): they are being timed again.
- `cast` loops here; in the marsh creatures it plays once until they are built again.

**Weak:** the elemental's face is small from far (being mended). The giant's axe is hidden behind him from the left while he walks. The yeti's death slides .36 m.
**Not tested:** nothing seen in the game; movements judged from still moments only.
**Origin:** made here by script (`tools/zite/make/mobs_c/`); walks and blows of the two-legged from Mixamo (Robin, 2026-12-29: may be used), the rest keyed by script.
