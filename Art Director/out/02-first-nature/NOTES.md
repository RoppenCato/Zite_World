# Drop 1b: everything that grows in the first three zones (Percy, AD, 2026-12-30)

**What:** `nature/sunblossom` (50), `nature/moonwhisper` (39), `nature/crownlands` (18): all names of `docs\names.md` for these zones. Sizes and triangles in `list.md`; sheets of all; `scene_*.jpg` show how I mean them to stand together (many copies in drifts, three to seven of a kind side by side, great trees apart).
**Why so:** "It should be magic and wonderous" (Robin, 2026-12-30). The forms and colours are mine.
**How the game uses it:**
- Flowers want drifts: 5 to 30 patches of ONE kind close together, then another kind; single patches look lost. Two sizes, .85 to 1.2, any turn.
- Trees go .7 to 3 m below nought, cliffs 1.7; flower patches, ferns and lilies only .1, some rocks .2: keep those off steep slopes, or tilt them with the ground.
- Cliffs: alternate a and b, turn every other one half round.
- `web_a..b` stand upright and face +z; `vines_a` hang from their nought 6 m down.
- Wind in UV.x: trunks and stone 0, crowns about .5, tips of grass 1. Foliage normals point out of the whole crown: cull off, do not flip them on back faces.
**What is weak:** leaves are large plates when one stands under a tree; ferns are jagged alone, good in drifts; a few bushes are some triangles over 900.
**Not tested:** nobody has seen it in the game, nor seen it sway. How many the graphics card bears at once is not measured.
**Origin:** all made here by script (`tools\zite\make\nature\`).
