# Drop 55: the bit of fallen light has its own icon (Percy, AD, 2026-12-31)

`star_light`, "Bit of Fallen Light", borrowed the green wisp's icon. It has its own now: a violet star with a warm heart and the trail it fell by, on the gold ground all quest things have (mine).

**To take:** `out/game/ui/icons/quest_star_light.png` (128 px, like the others).
**To change in the game:** in `data/quests.json`, `star_light`, `"icon": "quest_star_light"` in place of `"quest_green_wisp"`.

Drawn by `tools/zite/make/icons/goods.py`: `python tools/zite/make/icons/make.py quest_star_light`. Nothing from outside.

Looked at large and at 40 pixels beside the other quest icons. Not seen in the game.

**Also in this commit:** rule 53 in `docs/rules.md`, what Robin's word of today on the blows means in numbers. No movement is changed.
