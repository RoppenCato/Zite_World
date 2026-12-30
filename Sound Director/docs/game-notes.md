# The game: how it plays our files

From Roland, GD, 2026-12-30, and his code (`game\src\snd.gd`, `score.gd`, `data\airs.json`, and Curt's `src\mobs\`).

- **Budgets:** OGG, 48 kHz. Effects in one channel, under 60 KB each, two to four takes of what is heard often, the loudest moment within 20 ms. Music in stereo, 1.5 to 3 minutes, under 3 MB. Everything together under 120 MB.
- **`out\game\sounds\`** mirrors the game's `sounds\`; Roland, GD takes it whole with `sh tools/take.sh`. `index.json` and `CREDITS.md` are always the game's own with ours laid over (`python tools\pack.py`).
- **A row in `index.json`:** `f` files, `g` how loud, `far` so many metres it is at its full, beyond that it fades, `bus`, `spread`, `loop`. A name without a row is silent, and nothing breaks.
- **Near by, the row's level does not count** (measured 2026-12-30). A sound with a place is lifted by 20 log(far / distance) until it stands at `max_db`, 0 in `snd.gd`: 150 of 170 such sounds in a warrior's fight stood there, 7 to 14 dB above their rows. So a new sound with a place has its loudness in the file and `g` 1.0 (`kit.FLAT`). The older sets are weighed as the game played them, with the lift; whoever changes `max_db` must weigh them all again.
- **Spells and skills:** `<ability>_cast` (goes on until let go), `_go`, `_fly` (loop), `_hit`, `_loop`.
- **Mobs:** `<mob>_call _attack _hurt _death _idle`, a boss also `_rage`; `<mob>_<special>`, `_tell`, `_cast`, `_land`, `_out`, `_in`.
- **Music** (keys under `music`; the files are `music_<key>_0.ogg`): the zone's id, the hub's id, `hub`, `title`, `boss_1` to `boss_3`, `boss_<boss id>` (and `_2`, `_3` for its later acts), `ending`. With `loop` it goes round. Others than bosses and title play once and rest (`rest`: seconds from, to).
- **Air:** `air_<zone>`, `air_<zone>_night` (beds, in stereo, 64 s round), `air_<zone>_one`, `air_<zone>_one_night` (single ones). Moonwhisper and Evernight have one bed for always.
- **Under water** (Roland, GD, 2026-12-30): `WET` in `snd.gd` names what plays on the bus `Water`, undulled; `Effects` and `World` go to 700 Hz, the music to half. `Feel.sound` goes through `LIKE` in `combat\heard.gd`: a name without a row plays its stand-in and the log says nothing; the test `sounds` finds those written out in the code.
