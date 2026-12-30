# Drop 52: her figure, all her clothes on it, and four soft bones (Percy, AD, 2026-12-30)

## FIRST: one line in the game, before these files are taken

`game/models/import.gd` stops at a bone it does not know. Add the four new names at the end of `PERSON`, after `"tailR"`:
`"bustL", "bustR", "seatL", "seatR"`. Then take `out/game/models/hero/hero_f.glb` and all of `out/game/models/armor/` **together** (51 files): the new clothes do not fit the old figure, nor the old clothes the new one.
`figure.patch` (`git apply` from the root) has that line and, for Stan, a spring that works. The line alone is enough for the new figure.

Robin, 2026-12-30: "The female character should have a thicker behind and bigger breasts. Work on the breast jiggle physics."

## What changed

Fuller bust (5.8 cm forward), fuller seat (6.6 cm back), wider hips (3.4 cm each side), the waist 1 cm in. The amounts are mine. Shoulders, arms, legs, face, height and every garment are as they were: she shows no more than before.
**Nothing was modelled anew:** the space round her was bent, and with it went everything that stands in it, so each layer keeps its distance to the next. Skirts are drawn straight across, capes fall from the shoulders over the seat and straight down.
**Her arms** are turned out by up to 4.5 degrees in all 95 movements where a hand passes the wider hip, so that hand and hip keep the distance they had.
He is untouched: his meshes in the same files are as they were.

## The soft bones, for Stan

| Bone | Hangs on | Turns about (x, y, z in the file) | Held at, at most |
| --- | --- | --- | --- |
| `bustL` `bustR` | `Spine2` | (±0.064, 1.320, 0.068), points forward | 8 degrees in cloth (2 cm at the tip), 4 in leather, 2 in plate |
| `seatL` `seatR` | `Hips` | (±0.079, 0.955, -0.063), points back | 5 degrees in cloth, 2 in leather, 1 in plate |

Their y runs along the bone, as with braids and capes. The clips do not move them: at rest they stand right.
**How far before something shows through:** nothing did at 12 degrees in any of the fifty suits, nor at 24 in the eight I tried. Cloth and skin take the same share, by where they stand. The limits above are for the look.
**The spring in the patch** (`Hang.swing_soft`): stiffness 520 and damping 15 for the bust, 640 and 19 for the seat. They feel only a change of pace (a step, a landing), 35 and 28 hundredths of it, never the pace itself, and are still within half a second. Worked out over her movements, the bust: about 1 degree walking, 3 to 4 running, 7 at the most; at a sprint, a landing or a great blow it is held at 8 for a moment.
`firm` (0 cloth, 0.5 leather, 0.8 plate) makes it stiffer and shorter. **Nobody sets it yet**: that is Stan's, from what she wears on her chest.

## Looked at

- In my copy of the game with the patch: shirt, plate, robes, made suits, capes; standing, running, leaping, riding; from behind, the side and the front. No faults seen then; see drop 54.
- Her skin in a loud colour under all fifty suits, twelve movements, four sides, against the old: nothing new comes through but a little hip in the split of `made_magician_12` when she bends.
- Her skin is drawn in 2 cm at hips and belly and 1 cm at the thighs, where cloth always lies over it. So the bare hip that showed when she sat on the ground in a robe is nearly gone, and the thigh that came through some tights in a leap is less. Behind the knees some still shows, as before.

## Weak, and not tested

- Trousers through skirts and coats were not looked at here, only skin: they showed on some twenty suits, mended in drop 54.
- The starter's leather vest had a crease across the chest: mended in drop 54.
- Her suits are 40 % heavier: about 16,000 triangles, at the most 22,400 (`made_magician_09`), against 11,500 before and 10,000 agreed. She herself is 8,400 heavier over all her parts. She is alone in wearing them, so I think it costs nothing; say so if it does, one number (`FINE`) makes them lighter.
- Nobody here can watch the spring move: the numbers are worked out, the pictures are stills. Judge it running down a hill.
- After my game pictures I only drew the hidden skin in and made the spring milder; that was looked at in my own viewer and worked out, not run in the game again: Robin was playing, and I kept off the graphics card.
- He in the new armour files, in the game (his meshes are the same to the last number). Swimming, sneaking.

**When one of her files is made anew** (`export.py`, the armour's `run.py`), run `python tools/zite/make/hero/figure.py out` after it; `check.py` says so if it was forgotten. Tools: `figure.py`, `see_f.py` (before and after, always clothed), `holes_f.py`. Nothing from outside.
