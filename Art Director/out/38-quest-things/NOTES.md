# Drop 38: the 28 quest things (Percy, AD, 2026-12-30)

Roland, GD asked for an icon of its own for each of the 28 new things to gather, and a small model for the 14 that lie in the land. All 28 icons and all 14 models are here. The look of each follows Dale's words in `quests.json`; all of it is my own choice ("mine"), Robin has not judged it yet.

**Icons**, `out/game/ui/icons/quest_<id>.png`, 128 by 128, in the form of the other quest icons: the thing itself on a burst of gold. The flat stone alone stands on blue, over the rings it leaves on the water, so that it is not taken for the dry stone.

**Models**, `out/game/models/props/quest/<id>.glb`:

| Model | Triangles | High | What catches the eye |
| --- | --- | --- | --- |
| `truffle` | 323 | 0.98 m | a pale cut side, two golden curls of scent |
| `blushcap` | 378 | 0.65 m | pink light, a shy face |
| `sleeping_acorn` | 358 | 1.01 m | a green sprout, two shining z's |
| `runaway_barrel` | 393 | 0.66 m | golden hoops, a shining puddle, a laughing lid |
| `storm_glass` | 335 | 0.92 m | blue-white glass, small sparks |
| `stone_rose` | 277 | 0.50 m | pale rims, a golden heart |
| `dry_stone` | 316 | 0.42 m | a warm yellow stone with a shining sun on top |
| `boat_lamp` | 353 | 0.80 m | sea-green brass, a faint light |
| `snowberry` | 362 | 0.78 m | red berries that shine a little |
| `lost_parcel` | 359 | 0.64 m | a red arrow that points down, on both long sides |
| `flat_stone` | 346 | 0.38 m | a pale ring, tilted up on pebbles |
| `wreck_nails` | 324 | 0.73 m | bright nails, one with a glint |
| `abbey_candle` | 308 | 0.79 m | pale wax, violet stars, unlit |
| `dragon_ember` | 393 | 0.73 m | orange light between dark plates |

## For Roland, GD

1. Copy the 28 icons and the 14 models.
2. In `quests.json`, `things`: set `icon` to `quest_<id>` for all 28.
3. **Take `size` out of `runaway_barrel` (0.62) and `lost_parcel` (0.45).** The game multiplies by it for a thing's own model too, so they would be far too small. `model` in the rows of `blushcap`, `runaway_barrel`, `stone_rose` and `lost_parcel` is no longer used and can go.
4. The stone rose: you said the old one may stay. That is a fat desert plant with pink flowers, not a rose of stone, so I made one.

They are larger than the first nine (those are about half a metre). My first ones were as small, and the grass of Moonwhisper and Evernight swallowed them.

## Looked at

In my copy of the game with the two `size` rows taken out, weather clear: each at one of its places, beside him by day, and from eight metres by day and by night (the eye is some metres further back). `in_the_land.jpg` shows near by day above, far by night below. `icons.jpg` shows the icons large and at 40 pixels.

## Weak, or not tested

- The ember and the nails are the hardest to see from afar in high grass. The motes of light the game puts over each thing help.
- The faces (barrel, acorn, blushcap) are on one side only, and the game turns each thing at random.
- The dent in the stolen lantern can hardly be seen at 40 pixels.
- Not tested: picking them up, frame times, snow and rain, the icons in the game's own bag and quest page.

Made by `tools/zite/make/build_a/quest_things.py` (models), `tools/zite/make/icons/things_quest.py` and `goods.py` (icons). No asset from outside.
