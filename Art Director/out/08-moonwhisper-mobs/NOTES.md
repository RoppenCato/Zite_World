# Drop 3d: the creatures of Moonwhisper Woods (Percy, AD, 2026-12-30)

**What:** `forest_sprite giant_spider treant goblin_hunter enchanted_wolf rare_moonfang` in `mobs/`, `vexweave elderbark` in `bosses/`.
**Why so:** "There should be big variation of monster looks" (Robin, 2026-12-30): each has its own outline, and one thing to smile at: a spider's striped sock, an owl asleep on the treant, a stolen spoon in the quiver, Vexweave's children on her back, somebody who lives in Elderbark. Mine.
**When things happen** (seconds from the start of the movement; ~ means within .05):

| Creature | `attack` | `attack2` | `cast` held | Special |
| --- | --- | --- | --- | --- |
| forest_sprite | .40 | .50 | .38 to 1.31 | `pollen` 1.05 |
| giant_spider | .40 | .62 | | `web`: the thread leaves at .87 |
| treant | ~.55 | ~.68 | .70 to 1.25 | `roots` ~.95 |
| goblin_hunter | the arrow leaves at .62 | ~.35, a blow with the bow | .37 to .95 | `aim`: drawn from ~1.0, leaves at 1.88 |
| enchanted_wolf, rare_moonfang | .39 | .48 | howl .77 to 1.33 | `blink`: gone at .54, down again .66 to .84 |
| vexweave | .63 | .90 | .70 to 1.77 | `web` 1.14; `eggs` on the ground at 1.80 |
| elderbark | ~1.03, a sweep | 1.19, both hands | .95 to 2.2 | `roots`: hands down 1.30, bursts 1.73, 2.23, 2.74; `saplings`: throws 1.22, drinks light 1.95 to 3.2 |

**Speeds at which the feet hold still** (walk, run, m/s): spider .61, 2.54; wolves 1.10, 6.53; vexweave 1.35, 4.37; elderbark 1.04, 3.08. Treant and goblin_hunter are not measured.
**What the game makes itself:** the flying arrow, threads of web, eggs on the ground, bursting roots, saplings. Elderbark does not fall when he dies: his fire goes out, he sinks on his hands and stays as a dead tree; dim his glow there if you can.
**What is weak:** the treant's trunk ends in an edge over the legs seen from behind; Vexweave's face is dark by night but for eyes and jewels.
**Not tested:** judged in still moments, not moving, and not in the game.
**Origin:** made here by script (`tools\zite\make\mobs_b\`, `many.py`). The treant's and the goblin's movements are partly lent (Mixamo, may be used: Robin, 2026-12-29).
