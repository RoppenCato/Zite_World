# Drop 42: icons for bags, scrolls and elixirs (Percy, AD, 2026-12-30)

28 icons of 128 pixels in `out/game/ui/icons/`, for `additions.md` part 3 and the scrolls and elixirs. All looks are my own choice ("mine"); Robin has not judged them yet. The picture is `sheet.png`: each large, and beside it at 40 pixels.

- **Bags** `bag_1 ... bag_6, bag_gloop, bag_vexweave, bag_ankhamet, bag_dreadmoor, bag_zithrael`: each has its own outline: flour sack with a patch, satchel with a moon, saddlebag with a horseshoe, carpet bag with a brass jaw, sailor's chest with an anchor, a bag that spills stars. The five of the bosses: a green stomach with things still in it, a purse of spider silk with its spider, wrapped linen with a winged scarab, a drowned chest with weed, a torn pocket of night with an eye.
- **Scrolls** `scroll_might, _fortune, _heart, _vigour, _stone, _wind`: one sheet of parchment, one large sign each: fist, clover, heart, tree, shield, wind. `scroll_clean` is an empty white sheet that glitters.
- **Elixirs**: `elixir_might, _vigour, _fortune, _wind` carry the same sign as their scroll, in a round window of the bottle, so what one knows from the one he knows on the other. The six merry ones each have a shape of their own: gills, wings, a bottle too big for its picture, a cup far too small for its saucer, fireflies, feathers and foam.

For strength and size the game may lay its mark in the lower right corner of the scrolls: nothing of weight is there. Six signs could serve again wherever these strengths are named; tell me if you want them alone on a clear ground.

Made by `tools/zite/make/icons/things_bags.py` and `bags.py`: `python tools/zite/make/icons/make.py bags`.

Not tested: in the game's own bag window; beside the gear icons.

**Two names differ from the game's own**: Gillwater (`elixir_gillwater`) has the picture `elixir_gills`, Tiny Tea (`elixir_tiny_tea`) the picture `elixir_tiny`. `goods.json` says so by its word `icon` (`db0635f6`), so the files keep their names; rename one only together with that line.
