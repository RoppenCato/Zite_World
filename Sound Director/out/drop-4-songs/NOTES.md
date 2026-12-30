# Drop 4: the songs of the title, the zones and the hubs

By Melvin, SD, 2026-12-30. **Nobody has heard any of this yet.** The pieces are written, played and measured by machine; the choices are mine. No rounds of three this time, for Robin wanted no questions asked.

**Hear it:** `lands.mp3` (6 min) in this folder: from each piece the start of its tune and its greatest place; `lands.txt` says what comes when. `hubs.mp3`: the same for the hubs. The whole pieces came to Robin in the chat, and lie in `out/game/sounds/music_<name>_0.ogg`.

**Why it sounds so.** "Wonder. Harp, wooden flute, strings, soft choir, celesta, hand drums; each zone has an instrument of its own and a tune one can hum; the same four-note call of the Zite is hidden in every piece" (Roland, GD). The call is D A E F#, and it lies on celesta or harp in each.

**How the game uses them.** The key in `index.json` under `music` is the zone's or the hub's id; `rest` says how many seconds of quiet follow. The title goes round (`loop`). A hub asks its own song first, then `hub`, then its zone's.

| Name in the game | The piece | Length | What it is |
| --- | --- | --- | --- |
| `title` | The Zite | 2:28 | D, 78. The four-note call on celesta, then the tune on flute, then violins, horns and choir: it grows to the full band |
| `sunblossom` | Sunblossom Valley | 2:12 | G, 104. A wooden flute walks over a harp; clarinet answers |
| `hearthglade` | Hearthglade | 2:02 | C, 96, in three. Tenor recorder, ocarina, kalimba: by the fire |
| `moonwhisper` | Moonwhisper Woods | 1:58 | E Dorian, six eighths. Ocarina and celesta sway, half in the dark |
| `dragonspine` | Dragonspine Mountains | 2:05 | C minor, 92. Horns over a cello that marches |
| `crownlands` | The Crownlands | 1:41 | B flat, in three. The city's tune out in the fields: oboe, flute, harp |
| `aurenhal` | Aurenhal | 2:55 | B flat, 88. The great theme: cellos, violins, horns, choir |
| `goldsands` | Golden Sands | 2:24 | D with a flat second and a sharp third, 108. Oboe, strumstick, hand drums: a caravan |
| `mistveil` | Mistveil Marshes | 2:30 | B minor, in five. Low clarinet and kalimba, limping |
| `frostfang` | Frostfang Peaks | 2:48 | F sharp minor, 80. Psaltery, chimes, rubbed glasses, a far horn |
| `stormcoast` | Stormbreaker Coast | 1:51 | A minor, six eighths, quick. A fiddle, then all under sail |
| `evernight` | Evernight Kingdom | 2:25 | B flat minor, 66. A cello, a soft piano, a choir; the call of the Zite broken in two |
| `hub` | A Lamp in the Window | 1:46 | F, in three. Clarinet, fiddle, strumstick: a small dance, for any place without a song of its own |

**The hubs' own songs**, smaller, played by the few who sit there of an evening:

| Name in the game | The piece | Length | What it is |
| --- | --- | --- | --- |
| `millbrook` | Millbrook | 1:36 | G, six quick beats. Clarinet, then fiddle, a dulcimer turning like the mill |
| `lanternroot` | Lanternroot | 1:55 | E minor, in three. Tenor recorder and flute over harp and kalimba |
| `anvilrest` | Anvilrest | 2:09 | C minor, 104. Bassoon and a men's choir over a hammered dulcimer and drums |
| `saffra` | Saffra Oasis | 2:26 | D with a flat second, 92. Flute and oboe in the shade |
| `stiltmere` | Stiltmere | 1:31 | B minor, in three. Clarinet, bassoon, plucked strings: crooked and kind |
| `emberhall` | Emberhall | 1:47 | A, in three. Fiddle and horn, a hall that sings |
| `gullsrest` | Gull's Rest | 1:40 | C, six quick beats. Whistle and fiddle, a harbour |
| `lastlight` | Last Light | 2:57 | D flat, 76. Cello, recorder, piano; Zithrael's tune turned to major, for some still hope |

**Measured:** each piece equally loud (about -20 before its row's `g`), nothing over full, left and right within 1.3 dB, no click at the join, the leading voice 5 to 8 dB over the rest.
**Open:** whether the tunes are good. That only Robin's ear can tell: a name and "too slow", "too sad", "another instrument" is enough.
**Not tested:** in the game.

**Origin and licence.** Every tune is written here for this game; none is taken from a real game or a known song. Played by recorded instruments that are free to use and pass on (Versilian Studios: VSCO 2 Community Edition and the Versilian Community Sample Library, CC0) and by a celesta, a choir and rubbed glasses reckoned here. All of it stands in `out/game/sounds/CREDITS.md`.
