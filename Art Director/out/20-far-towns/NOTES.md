# Drop 3p: the far towns and their ruins (Percy, AD, 2026-12-30)

**What**, all in `out/game/models/`:

| Folder | Pieces | Idea |
| --- | --- | --- |
| town/anvilrest | 15 | dwarves: copper barrel roofs, a gate with a stern bearded face, an inn with a beer mug on its roof |
| town/copperdig | 12 | the kobolds' mine: candles everywhere, a hut that is a miner's hat |
| town/saffra | 19 | striped domes, tiled walls, a bazaar, tents |
| town/tombs | 12 | the sphinx is a great sleeping cat; jars with a cat's and a bird's head |
| town/gullsrest | 17 | a lighthouse with a scarf and little houses hanging on it; a house under an upturned hull |
| town/blackwake | 11 | pirates under a fish bone; a ghost galleon; a cannon with an eye; a crab on the treasure |
| town/lastlight | 9 | star tents, a shard of the Zite with candles round it, lamps carried by moths |
| ruins/dragonspine | 6 | Gorrok's throne and gate of skulls, a storm nest, the dwarves' vault |
| ruins/goldsands | 4 | a broken colossus, a throne under a sun |
| ruins/stormcoast | 5 | a sea monster's mouth, a tower that is a barrel, a siren's shell |

Built again with the world's own signs instead of runes: `land/zite`, `land/isle_b`, all of Aurenhal's pieces with signs, all of Anvilrest. New in Aurenhal: terrace_walk, canal, canal_basin, bridge_pier. The ideas are mine.

**How the game uses them:** on the sizes, doors and joints of `docs/town-ids.md`. `terrace_walk` lies 4.1 m up on the terrace's edge. `lighthouse_light` is a piece of its own, so it can turn.

**Over the 14,000 triangles** wished for great buildings: crown_hall 24,900, galleon 19,900, Aurenhal's inn 18,100, Saffra's palace 16,400, warriors_hall 16,400, lighthouse 16,200, mages_tower 15,000, market_hall 14,300. isle_castle has 40,500 against 40,000. If a town costs frames, these come first.

**Weak:** the signs are narrower on the older pieces than on the newest. storm_nest is still low from afar.
**Mended since (same night), 30 files built again:** Gullsrest is no longer all yellow and navy (coral and turquoise houses); the quay has rungs in the wall and one bollard a piece instead of nine gulls in a row; wall boards no longer show through the windows, there and in Blackwake, Lastlight, Anvilrest, Aurenhal and pirate_tower; planks and rigging no longer come out of the ships' hulls; Lastlight's moths are rounder and paler. The mages' tower has a small porch.
**Not tested:** nothing seen in the game: no door, solid, joint or night light tried there. Saffra, the tombs and the ruins were seen only piece by piece, not as a place. The backs of the houses were not looked at.
**Origin:** made here by script (`tools/zite/make/build_b/`; `zite.py` must be run alone, the rest through `go.py`).
