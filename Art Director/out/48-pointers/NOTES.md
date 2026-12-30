# Drop 48: the mouse's own pointers (Percy, AD, 2026-12-30)

Robin, 2026-12-30: "Its hard to see the mouse against the background, it needs to have its own mouse thats a darker bigger color to make it easy to see."

**What:** `out/game/ui/pointers/<name>_<48|64>.png`, five: `plain`, `attack`, `speak`, `take`, `no` (not possible). A night-blue body, a rim of light gold, a dark line outside that: the body tells on snow and sand, the rim at night. The plain one drags a small turquoise shard behind it; that is the magic (mine).

**The point's place** (for `Input.set_custom_mouse_cursor(picture, shape, Vector2(x, y))`), also in `pointers.json`:

| | 48 | 64 |
| --- | --- | --- |
| plain, speak, no | 2, 2 | 3, 3 |
| attack | 2, 1 | 2, 2 |
| take | 7, 5 | 9, 7 |

**Which size (mine):** 48 on a window up to 1200 high, 64 above. Never in between: they are drawn for each size, not shrunk. Import them without mipmaps and uncompressed (lossless).
**Looked at:** laid over real pictures of the game, one to one: grass, snow, sand, Evernight. **Not tested:** as a live pointer in the game, and on a screen Windows enlarges.
Made by `tools/zite/make/ui/pointers.py`. Nothing from outside.
