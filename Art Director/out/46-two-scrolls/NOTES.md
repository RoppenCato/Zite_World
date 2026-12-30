# Drop 46: two more scrolls and an elixir (Percy, AD, 2026-12-30)

Asked for by Roland, GD: `ui/icons/scroll_intellect.png` and `scroll_blade.png`. Colour and form are my own choice ("mine"); Robin has not judged them. `sheet.png`: all nine scrolls side by side, and under each its picture at 48 pixels.

- **`scroll_intellect`**: the star with five points from the magician's sheet (`ui/signs/star`), in violet, the one colour no other scroll had.
- **`scroll_blade`**: a broad blade of dark iron with a glowing edge and a gold guard. It is the only dark sign and the only one that lies aslant, so a weapon's scroll is told from an armour's at 48 pixels.
- **`elixir_intellect`** (asked for a little later): the Elixir of Might as a magician sees it. The same bottle and light as the other four, violet, with the star of her scroll in its window. `elixirs.png`: beside the other four, and at 48 pixels.
- 128 pixels, as all the scrolls of drop 42 are (the request said 512; all icons in the folder are 128). The lower right corner is free for the game's mark of size, as on the others.

Made by `tools/zite/make/icons/bags.py`: `python tools/zite/make/icons/make.py scroll_intellect scroll_blade elixir_intellect`; the bottle is `flask_violet` in `things_bags.py`.

Not tested: in the game's own bag window.
