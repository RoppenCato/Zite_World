# Drop 10: hands at work, scrolls, bags

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Measured; the choices are mine.

**Why:** "They can craft items for you if you bring the right materials." "There should be scrolls like in Maple story." "Inventory can be bags like in my survival game." (Robin, 2026-12-30)
**Hear it:** `hands-and-paper.mp3`, 8 dB louder than in the game: 0:00 the smith, 0:04 the tailor, 0:07 the scribe, 0:11 a bag is hung, 0:12 opened, 0:14 a scroll that takes, 0:18 one that does not, 0:21 takes, 0:25 does not.

| Sound | Takes | Seconds | What |
| --- | --- | --- | --- |
| `ui_craft_smith` | 3 | 2.9 | three strokes on the anvil at 0, 0.42 and 0.84 s, a hiss in the water; done at 1.36 |
| `ui_craft_tailor` | 3 | 2.8 | two snips, a cloth drawn through, a snip; done at 1.3 |
| `ui_craft_scribe` | 3 | 2.9 | a nib over paper, three lines, a seal; done at 1.36 |
| `scroll_read` | 3 | 0.9 | it unrolls, a breath held that rises until 0.8 s |
| `scroll_took` | 3 | 2.6 | the light goes in, three notes up |
| `scroll_lost` | 3 | 1.5 | a small oh on two soft notes, the page is dust |
| `bag_hang`, `bag_open` | 3, 4 | 0.5 | leather, a peg; a flap and a strap |

**The idea:** what is made is always green, so each craft ends on the two notes of the green drop (`drop_uncommon`).
**How the game uses it:** the piece should show at 1.3 to 1.4 s of a craft. `scroll_took` or `scroll_lost` 0.8 s after `scroll_read` begins. A made piece needs no `loot_uncommon` after it.
A bag shuts with the old `ui_bag_close`.

**Not tested:** in the running game.
**Origin and licence:** the anvil and the leather are Kenney's (CC0), the notes Versilian's (CC0), shears and nib are our own reckoning; name by name in `CREDITS.md`.
