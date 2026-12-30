# Drop 6: the air of each zone

By Melvin, SD, 2026-12-30. **Nobody has heard any of this yet.** It is measured; the choices are mine.

**Hear it:** `air.mp3` in this folder: nine seconds of each bed, then one single sound of each zone; `air.txt` says what comes when.
**The game's files:** all in `out/game/sounds/`; `sh tools/take.sh` takes them.

**What it is.** Each zone has a bed that goes round without a seam (64 s, **in stereo**, my choice: 0.4 to 1 MB each, 16 of them, 11 MB), most of them one for the day and one for the night, and single sounds that come now and then from somewhere about him. Moonwhisper and Evernight have one bed for always: there it is always dusk, always night.

**What the game must still do.** The single ones of the night, `air_<zone>_one_night`, want a row in `data/airs.json`: `{"n": "air_sunblossom_one_night", "every": [9, 28], "when": "night"}`, and `"when": "day"` on the row of `air_sunblossom_one`; the same for every zone but moonwhisper and evernight. Until then the day's birds also sing at night.

**Measured:** no click at the join of any bed; left and right within 1 dB; loud 14 to 17 dB under a sword's blow.
**Not tested:** in the game, and with the game's own wind and trees (`round` in `airs.json`) on top: if it is too much together, turn those down first.
**Known weak spot:** the owls are reckoned, not recorded.

| `airs.py` | Takes | Seconds | What it is |
| --- | --- | --- | --- |
| `air_crownlands` | 1 loop | 64.0 | The Crownlands by day: swallows, pigeons, wagtails by the lake, the city's bells far off |
| `air_crownlands_night` | 1 loop | 64.0 | The Crownlands by night: crickets in the gardens, water, a lone bell |
| `air_crownlands_one` | 6 | 12.3 | The Crownlands, single ones: pigeons, wings, a bell, a horse, a dog down the lane |
| `air_crownlands_one_night` | 3 | 11.6 | The Crownlands, single ones by night: an owl in the park, a dog, the hour struck |
| `air_dragonspine` | 1 loop | 64.0 | Dragonspine by day: wind in the pines and over stone, ravens and daws at the cliffs, a stream |
| `air_dragonspine_night` | 1 loop | 64.0 | Dragonspine by night: the wind lower, a wolf over the ridge, stone that ticks as it cools |
| `air_dragonspine_one` | 6 | 9.9 | Dragonspine, single ones: a raven, daws, stones that come loose, a hammer on an anvil deep in the hill |
| `air_dragonspine_one_night` | 4 | 8.5 | Dragonspine, single ones by night: a wolf far off, an owl, a stone |
| `air_evernight` | 1 loop | 64.0 | Evernight: a night that hums. Low stone, slow wind, broken glass of light, and nothing alive but you |
| `air_evernight_one` | 7 | 17.4 | Evernight, single ones: the Zite's call, broken; a bell no hand rings; the dragon, very far; a stone that sings |
| `air_frostfang` | 1 loop | 64.0 | Frostfang by day: wind over snow, ice that works and rings |
| `air_frostfang_night` | 1 loop | 64.0 | Frostfang by night: the wind deep, the sky's lights hum, a wolf far away |
| `air_frostfang_one` | 6 | 6.2 | Frostfang, single ones: ice that cracks under its own weight and rings away, a gust, snow that slides off a roof of rock |
| `air_frostfang_one_night` | 4 | 7.0 | Frostfang, single ones by night: a wolf, the ice, a low song in the glacier |
| `air_goldsands` | 1 loop | 64.0 | Golden Sands by day: warm wind, sand that runs, crickets in the dry grass, a caravan's bells far off |
| `air_goldsands_night` | 1 loop | 64.0 | Golden Sands by night: cool and wide, a few crickets, something that howls thinly at the moon |
| `air_goldsands_one` | 5 | 8.7 | Golden Sands, single ones: a caravan's bell, sand sliding, a raven over the dunes, a gust |
| `air_goldsands_one_night` | 4 | 6.1 | Golden Sands, single ones by night: a thin howl, sand, something scratching under a stone |
| `air_mistveil` | 1 loop | 64.0 | Mistveil by day: frogs, black water that breathes, drops, flies, a creak of old wood |
| `air_mistveil_night` | 1 loop | 64.0 | Mistveil by night: the frogs in full choir, crickets, owls, the wisps' small glass |
| `air_mistveil_one` | 7 | 4.6 | Mistveil, single ones: a frog on its own, a bubble that bursts, a splash, old wood, a drop |
| `air_mistveil_one_night` | 4 | 5.1 | Mistveil, single ones by night: an owl, a wisp that calls you off the path, a splash in the dark |
| `air_moonwhisper` | 1 loop | 64.0 | Moonwhisper: it is always dusk. The wood hums low, water drips in the glowing pools, small glass answers, owls |
| `air_moonwhisper_one` | 7 | 5.5 | Moonwhisper, single ones: an owl, old wood, the Zite's call in glass far among the trees |
| `air_stormcoast` | 1 loop | 64.0 | Stormbreaker Coast by day: surf below the cliffs, gulls and terns, wind, thunder out at sea |
| `air_stormcoast_night` | 1 loop | 64.0 | Stormbreaker Coast by night: the sea in the dark, ropes and hulls, thunder walking past |
| `air_stormcoast_one` | 7 | 13.6 | Stormbreaker Coast, single ones: a gull overhead, a great wave, thunder out at sea, a seal |
| `air_stormcoast_one_night` | 5 | 14.1 | Stormbreaker Coast, single ones by night: thunder, the bell on the skerry, a rope that works |
| `air_sunblossom` | 1 loop | 64.0 | Sunblossom by day: larks high up, small birds, bees in the flowers, a brook over the rise |
| `air_sunblossom_night` | 1 loop | 64.0 | Sunblossom by night: crickets, an owl, frogs by the brook |
| `air_sunblossom_one` | 6 | 2.4 | Sunblossom, single ones by day: a bird close by, a bee going past |
| `air_sunblossom_one_night` | 4 | 5.4 | Sunblossom, single ones by night: an owl, a frog, leaves that stir |
