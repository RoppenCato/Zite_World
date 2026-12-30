# Drop 9: what falls and flies

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Measured; the choices are mine.

**Why:** "Weapons and armor should drop from the mobs with a flashy glow thats their rarity. So that you get surprised and happy when it happens. Maybe even add a little sound to it as well." (Robin, 2026-12-30)

**Hear it:** `one-by-one.mp3` (each of the five: it springs out, lands, is taken) and `over-a-fight.mp3` (laid over a recording of the level 5 fight, as loud as in the game). `when.txt` says what comes when.
**The game's files:** all in `out/game/sounds/`; `index.json` and `CREDITS.md` whole.

Set to the flight (Roland, GD: 0.62, 0.74, 0.94, 1.18 and 1.60 s in the air; the arc is a parabola, so its top is at half of that, where the piece is drawn largest). The start of the sound is the spring out of the body.

| Sound | Takes | Rings for | On its way | At the top | Over a fight, usually |
| --- | --- | --- | --- | --- | --- |
| `drop_common` | 6 | 0.1 s | a small tick of wood as it springs out, no tune | nothing | 6 to 9 dB under: heard only when it is quiet |
| `drop_uncommon` | 4 | 2.2 s | a warm note as it leaps | the second, higher one, at 0.37 | 4 to 7 over |
| `drop_rare` | 3 | 2.5 s | two notes up | the third, and a glitter that bursts and hangs, at 0.47 | 13 over |
| `drop_epic` | 2 | 3.8 s | three notes of the call climb | the fourth, strings and voices open under it, at 0.59 | 20 to 23 over |
| `drop_legendary` | 1 | 6.2 s | a breath drawn, and nothing for a blink | **it opens at 0.80**: bells, harps, voices. The call goes on in the horns, and **its last note falls as the piece touches the ground, at 1.60** | 22 to 25 over |
| `drop_land` | 4 | 0.2 s | | set down softly, at the landing | 2 to 4 over |

**The idea:** a drop is the Zite's call thrown upward and left open; whoever takes the piece hears it come home. So the `loot_<rarity>` are new too: the same notes downward, shorter and
1 to 3 dB softer than before. Before this drop they were the great joy themselves, and it would have come twice.

**How the game uses it:** `drop_<rarity>` where the piece leaves the body, as it leaves. If the light bursts at the legendary one, let it burst at the top, 0.80 s after the start, not as it leaves the body. Should the flight times change, tell me: they stand in one line (`FLY` in `sfx\zw\finds.py`).
Pieces that never fly (a quest's reward, a chest): `drop_<rarity>` as they are shown, `loot_<rarity>` as they are taken, else a legendary reward is only the small answer.

**Their rows say `g` 1.0, and that is right:** the loudness is in the files. Near by, the game lifts a sound with a place until it is at full scale (`max_db` 0 in `snd.gd`), and then rare, epic and legendary were all equally loud, louder than any blow. Take the files and the rows together.

**Tested in the running game, before they were set to the flight,** with the sounds called by a test of mine (`tools\mix\mixbot.gd`, scene `news`): near by each was 3 dB under its table, for the placing left and right takes that much; the 3 dB were then given back by reckoning, without another recording. **Not tested:** with the real drops as they fly (`drops.gd` was read, not run); a boss's ring of five at once.
**Origin and licence:** Kenney (CC0), Versilian's instruments (CC0), our own reckoned voices, celesta and glass; name by name in `CREDITS.md`.
