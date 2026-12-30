# Drop 9: what falls and flies

By Melvin, SD, 2026-12-30. **Nobody has heard it.** Measured; the choices are mine.

**Why:** "Weapons and armor should drop from the mobs with a flashy glow thats their rarity. So that you get surprised and happy when it happens. Maybe even add a little sound to it as well." (Robin, 2026-12-30)

**Hear it:** `one-by-one.mp3` (each of the five: it springs out, lands, is taken) and `over-a-fight.mp3` (laid over a recording of the level 5 fight, as loud as in the game). `when.txt` says what comes when.
**The game's files:** all in `out/game/sounds/`; `index.json` and `CREDITS.md` whole.

| Sound | Takes | Seconds | What | Over a fight, usually |
| --- | --- | --- | --- | --- |
| `drop_common` | 6 | 0.1 | a small tick of wood, no tune | 6 dB under: heard only when it is quiet |
| `drop_uncommon` | 4 | 1.9 | two warm notes up, harp and wood | 5 to 7 over |
| `drop_rare` | 3 | 2.4 | a glitter that runs up and hangs in the air | 14 to 15 over |
| `drop_epic` | 2 | 3.5 | the whole call leaps up, strings and voices open under it | 15 to 20 over |
| `drop_legendary` | 1 | 5.8 | 0.56 s of drawn breath, then bell, harps, horns, voices, falling light | 21 to 25 over |
| `drop_land` | 4 | 0.2 | set down softly | 2 to 4 over |

**The idea:** a drop is the Zite's call thrown upward and left open; whoever takes the piece hears it come home. So the `loot_<rarity>` are new too: the same notes downward, shorter and
1 to 3 dB softer than before. Before this drop they were the great joy themselves, and it would have come twice.

**How the game uses it:** `drop_<rarity>` where the piece leaves the body, as it leaves. The legendary one opens 0.56 s after its start: if the light bursts, let it burst then.
Pieces that never fly (a quest's reward, a chest): `drop_<rarity>` as they are shown, `loot_<rarity>` as they are taken, else a legendary reward is only the small answer.

**Their rows say `g` 1.0, and that is right:** the loudness is in the files. Near by, the game lifts a sound with a place until it is at full scale (`max_db` 0 in `snd.gd`), and then rare, epic and legendary were all equally loud, louder than any blow. Take the files and the rows together.

**Tested in the running game** with the sounds called by a test of mine (`tools\mix\mixbot.gd`, scene `news`): near by each was 3 dB under its table, for the placing left and right takes that much; the 3 dB were then given back by reckoning, without another recording. **Not tested:** with the real drops as they fly; a boss's ring of five at once.
**Origin and licence:** Kenney (CC0), Versilian's instruments (CC0), our own reckoned voices, celesta and glass; name by name in `CREDITS.md`.
