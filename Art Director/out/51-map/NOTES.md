# Drop 51: the map's art (Percy, AD, 2026-12-30)

Robin, 2026-12-30: "It needs updationg to look a lot better. Its better if its zones like in wow that you click on. It looks too basic now."
The page is Vera's, the painted ground Ross's; from me what lies round and on it. In the picture all three are together, taken in the running game.

**All in `out/game/ui/map/`, 63 pictures, 4.6 MB, PNG, no tint. `<land>` is each of the nine lands' ids, and `world`. The city wears `crownlands`.**

| File | Size | How it is laid |
| --- | --- | --- |
| `frame_<land>` | 512 x 512 | drawn at half size. Nine pieces: 64 points at each side are the corner, the 384 between them repeat a whole number of times (`NINE_PATCH_TILE_FIT`, or the pattern is stretched). The middle is empty. The rail is 26 units thick |
| `top_<land>` `foot_<land>` | 400 x 400 | upper left and lower left corner, a quarter of the page's height large (130 to 200 units). The right ones are the same, mirrored. The land's own plants, stones and crystals |
| `ribbon_<land>` | 640 x 176 | drawn at half size. 112 points at each end stay, the middle is drawn out. The cloth for the words lies 12 to 74 of its 88 units down |
| `town` `city` `camp` `stone` `lair`, and each with `_dark` | 96 | signs, made for 36 to 44 units. `stone` is a waystone he knows, `_dark` one he does not |
| `land_<land>` | 96 | a small sign for each land; not used yet (mine: beside the land's name on the world, or by a quest) |
| `me` | 96 | himself: points up, turned by `PI - yaw`, 38 units |
| `ring` | 256 | the ring round where a task is, for one of 60 to 160 units |
| `cloud` | 768 | **takes the place of Vera's**, in the same form (red how thick, green how lit), repeats |

**`map_page.patch`** hangs it all in Vera's page as it stood this evening (`_draw_rim`, `_stone`, the lair, `_draw_him`): about 40 lines, to take or to copy from. The name goes at 45 and 65 units instead of 21 and 41, since the ribbon hangs under the rail. Where a picture is missing it falls; Vera's own fallbacks are still there for the signs only.

**Looked at in the game:** all but Mistveil's page at 1920 x 1080, clouds on and lifted. Mistveil only laid over Ross's ground.
**Weak:** the "back" button lies on the flowers at the lower left; better at the right end of them (Vera's). The ribbon covers a strip of the land at the top; Ross leaves little there but mountains. On the world page "The Crownlands" and "Sunblossom Valley" stand close under each other.
**Not tested:** other screen sizes, the phone, `town` `city` `camp` and `ring` in the page (Ross's painted houses already do it).
Made by `tools/zite/make/ui/corners.py` (Blender, a minute and a half) and `mapart.py` (two minutes), out of our own models. Nothing from outside.
