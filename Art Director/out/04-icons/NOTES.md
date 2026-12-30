# Drop 2b: the icons (Percy, AD, 2026-12-30)

**What:** 598 pictures, 128 x 128, in `out\game\ui\icons\<id>.png`: 50 abilities (24 warrior, 26 magician), 83 talents, 185 goods and marks (coins, potions, food, drink, mounts, homeward charm, 28 trinkets, 70 junk, 23 quest things, class, tree and element marks), 99 auras, all 130 weapons, the first 40 armour pieces, 11 plain ones for the boards. About a hundred are the same picture under a second name. The five sheets show each at 128 and at 40 pixels.
**Why so:** each is one thing, large, on a ground whose colour says its kind: red blood, gold might, blue guard, orange fire, cyan ice, violet storm, green nature. The pictures are mine.
**How the game uses it:** the id is the file's name. A monster's lasting effect lies under `<monster>_<skill>` and under the aura's own id.
**What is weak:** axe, mace, staff and wand of the tiers 11 and 12 look alike at 40 pixels; `axe_08` and `greataxe_08` too; single scales look a little like shields; `static_5` to `static_8` are hard to count small. The signs on the dwarves' tier (04) look like Latin letters here and there: the shared signs are changed, the weapons of tier 04 are still to be made again.
**Open:** the rest of the armour pieces (about 116) come when the armour is done.
**Not tested:** not seen in the game's own bars and bags.
**Origin:** all painted here by script (`tools\zite\make\icons\`), from our own models or from shapes made for them.

**Added in drop 3j (2026-12-30):** the armour's 156 icons (`<class>_<place>_<tier>`, `armour.jpg`): both classes, six places, thirteen tiers, photographed from the finished models. The tenfold of tier 04's weapons was photographed anew. In all 714 icons; `checkids.py` finds none missing that the game's data ask for. 100 pairs show one picture under two names on purpose (`bleed` and `bleeding`).
**What is weak:** trousers and gloves look alike from tier to tier when small (the colour tells them apart); `mace_12` and `wand_12`, `axe_11` and `greataxe_11` are close.
