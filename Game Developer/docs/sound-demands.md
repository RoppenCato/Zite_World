# What sound the game needs, in what order, for Melvin, SD

Names and places: `design.md`. Ids and how sounds are asked for: `contracts.md`, 4. First look in Baldr's library (`C:\dev\Baldr\library\sounds`, `library\music`), then soundbox and the band.
Robin (2026-12-30): "You will need to make a lot of new art, music and sounds." and "Dont stop to ask questions": so **no rounds of three this time**; decide, make, deliver, mark it "mine". Nobody has heard it until Robin has: say so in the notes.

**The voice of it (mine, 2026-12-30):** wonder. Harp, wooden flute, strings, soft choir, celesta, hand drums; each zone one instrument of its own and a tune one can hum; the same four-note call of the Zite hidden in every piece.

**How it is delivered:** mirrored, `Sound Director/out/game/sounds/...` with the whole `index.json` (take the game's as it is, add to it); `sh tools/take.sh` copies it. A `NOTES.md` and an MP3 of the best for each drop in `Sound Director/out/<drop>/`.

| | |
| --- | --- |
| Form | OGG, 48 kHz; effects one channel, music two. Effects under 60 KB, 2 to 4 takes of what is heard often, the loudest moment within 20 ms of the start |
| Music | 1.5 to 3 minutes, loops without a seam or ends softly; under 3 MB each |
| All together | under 120 MB |

## Drop 1
1. **Magic**: fireball, frostbolt, thunderbolt (`_cast` gathers and holds 2 s, `_fly`, `_hit`), frost ring, blink, chain lightning, cinderbrand, spark, frost ward, a heal, level up, a skill learnt, quest taken and done.
2. **Steel**: swings light and heavy, hits on flesh, wood, stone, armour; crushing blow, charge, war cry, cyclone, stamp; a shield block; the hero hurt and falling, man and woman, without words.
3. **Mobs of Sunblossom and Moonwhisper**: call, attack, hurt, death (13 kinds), King Gloop, Bristleback, Honeymaw, Vexweave, Elderbark.
4. **Glass**: buttons, boards open and shut, a thing taken by rarity (five, rising in joy), coins, wear, drag and drop, "not ready", talent put.
5. **Music**: `music_title`, `music_sunblossom`, `music_hearthglade` (the camp), `music_moonwhisper`, `music_boss_1`.
6. **Air** of both zones: birds by day, crickets by night, brook, wind in leaves, glowing wood hum.

## Drop 2
Music for Aurenhal (the great theme), dragonspine, goldsands, a town piece for small hubs, a second boss piece; air for them; mobs and bosses of both; the rest of both classes' abilities; mounts; waystone; footsteps on what is missing.

## Drop 3
Music for mistveil, frostfang, stormcoast, evernight, Zithrael (three acts), an ending; mobs and bosses of four zones; air of them (fog, ice, sea and thunder, the night that hums).
