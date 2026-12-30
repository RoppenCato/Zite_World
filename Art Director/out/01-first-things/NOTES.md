# Drop 1a: the first things (Percy, AD, 2026-12-30)

**What:** weapons of the tiers 00 to 02 in all ten kinds, the first sixteen mobs (six of them for the first valley), the Zite. Every one with its triangles, size and movements in `list.md`; pictures in the sheets.
**Why so:** "It should be magic and wonderous", "There should be big variation of monster looks" (Robin, 2026-12-30). The look itself is mine (`docs\direction.md`).
**How the game uses it:** the files lie as the game wants them in `out\game\models\` (contracts, 6). Glow is the colour's alpha (towards 0 it shines). Weapons: grip at the nought, length along +y, edge along +x, node `tip`; a shield's face looks away from the forearm. Mobs: loops have no closing pose; the special's clip has the special's name (`list.md`). The Zite is 150 m high, nought at its lower tip; `ring_a`, `ring_b` and `shards` may turn round y.
**Open:** when each blow lands comes with the notes of the whole mob drops. Some of these files will still be made better under the same name.
**Not tested:** nobody has seen any of it in the game yet, only in the studio's picture tool, whose light comes near the game's but is not the same. The movements were looked at in moments, not moving.
**Origin:** all made here by script (`tools\zite\make\`). The man-shaped mobs' movements are lent from the starter's hero: Mixamo (may be used: Robin, 2026-12-29) and Baldr's own.
