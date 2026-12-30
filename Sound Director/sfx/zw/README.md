# The effects of Zite World

`kit.py` lays recordings, notes and reckoned sounds in layers, renders the takes, makes them equally loud and writes them to `out\game\sounds\` with a row each in `work\meta\`. Then `python tools\pack.py` puts the rows into `index.json` and the origins into `CREDITS.md`.

| File | What | 
| --- | --- |
| `spells.py` | the magician: every ability, what fire, frost, thunder do to a body |
| `steel.py` | the warrior: swings, what the blade meets, every ability; the hero's voices |
| `glass.py` | the boards, finds, quests, levels, waystones, chests |
| `mobs.py`, `specials.py` | 47 mobs and 19 bosses: voices; the mobs' specials with their tells |
| `lairs.py` | the bosses' own moves |
| `airs.py` | the air of each zone, by day and by night |
| `mounts.py` | the mounts: steps, calls, wings |
| `names.py` | the list of a set for its notes |

One of them again: `python sfx\zw\spells.py m_fireball_hit "m_frost.*"`. Where the raw recordings lie stands at the top of `kit.py`; they belong to older games of Robin's, are read only and are not in this repo.
