# Drop 54: the first leather vest without the crease, and nothing through her skirts (Percy, AD, 2026-12-30)

Roland, GD's wish after drop 52: Robin meets this vest in the first minute.

**To take:** `out/game/models/armor/` whole (50 files) and `out/game/models/hero/hero_f.glb`. Same names, same bones, same movements, nothing to change in the game's code.

| File | What is new in it |
| --- | --- |
| `armor/warrior_00.glb` | `chest_f`, `chest_m`, `legs_f` |
| the other 49 in `armor/` | `legs_f` only |
| `hero/hero_f.glb` | `body` only |

## What was wrong and what is done (all mine)

1. **The crease.** The vest had two rows of corners between its rims, so all its roundness turned in one line. Now seven. The laces go straight across, as if pulled tight, and lie on the leather. His vest has the same rows: in a big swing his linen came through the leather on the back.
2. **Brown patches on the skirt, seen from behind in the fighting stance.** That was the skirt's own lining, turned over in a fold: it has the skirt's colour now. The top of the skirt stays with the belt; it slid down and left a gap. For her and for him. It was so before drop 52.
3. **Trousers through skirts and coats: a fault of drop 52.** I had looked only for skin showing then. Standing still, her trousers showed on some twenty suits where they did not before, or did less. They are drawn in by up to 1.5 cm where something hangs over them, and her skin beneath by up to 1 cm more.

Counted over all fifty suits, in nine movements for the trousers and eight for the skin:

| | before 52 | drop 52 | now |
| --- | --- | --- | --- |
| trousers outside the skirt, square cm | 26,100 | 27,100 | 8,000 |
| the same, standing still | 1,924 | 1,856 | 545 |
| skin seen, points | not counted | 2,433 | 1,591 |

**To the eye the gain is large on the starter suit and small on most others.** The square centimetres count too much on long robes, whose skirts lie close upon each other.

`warrior_00`: 8,085 triangles for him, 11,074 for her. `check.py`: 980 of 980 models; `normals.py`: 0 files.

## What is weak

- On him a speck of trousers still shows at the left hip in the big swing. His trousers are not drawn in.
- Four robes show a little more of what is beneath, standing still, than before drop 52: `magician_04` 12 square cm, `made_magician_04` 7, `magician_10` 5, `magician_08` 4.
- On `magician_00`, hers, a scrap of the inner sleeve comes through the outer one at the left upper arm. Same colour, there before drop 52, not touched.

## Not tested

In the running game, and with the soft bones moving: somebody was playing, so every picture was drawn on the processor, outside the game's own light.

Tools: `tools/zite/make/hero/through_f.py` (cloth through cloth, skin through cloth, all suits, by number) and `see_cpu.py` (pictures without the graphics card). `figure.py` starts from files that are not yet bent, so the suits come from the modelling scripts, or from before commit `b44aef97`. Nothing from outside.
