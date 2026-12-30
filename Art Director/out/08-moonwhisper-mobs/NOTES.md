# Drop 3d: the creatures of Moonwhisper Woods (Percy, AD, 2026-12-30)

**What:** `forest_sprite giant_spider treant goblin_hunter enchanted_wolf rare_moonfang` in `mobs/`, `vexweave elderbark` in `bosses/`.
**Why so:** "There should be big variation of monster looks" (Robin, 2026-12-30): each has its own outline, and one thing to smile at: a spider's striped sock, an owl asleep on the treant, a stolen spoon in the quiver, Vexweave's children on her back, somebody who lives in Elderbark. Mine.
**Built again (later the same night):** every blow lands at .45 of its movement and `cast` goes round. This table replaces the first one ("a of b": the blow at a, the movement b long, seconds).

| Creature | attack | attack2 | specials | walk / run, m/s |
|---|---|---|---|---|
| forest_sprite | .39 of .87 | .41 of .90 | pollen .53 of 1.17 | in the air |
| giant_spider | .39 of .87 | .42 of .93 | web .49 of 1.10; leap .93 | .61 / 2.52 |
| treant | .69 of 1.53 | .73 of 1.63 | roots 1.27 of 2.83 | 1.04 / 3.7 |
| goblin_hunter | arrow leaves .42 of .93 | .38 of .83 | aim: arrow leaves .87 of 1.93 | 1.13 / 4.3 |
| enchanted_wolf, rare_moonfang | .39 of .87 | .41 of .90 | blink 1.23, leap .93 | 1.09 / 6.0 |
| vexweave | .59 of 1.30 | .63 of 1.40 | web .66 of 1.47; eggs .89 of 1.97 | 1.35 / 4.39 |
| elderbark | .82 of 1.83 | .82 of 1.83 | roots, hands down 1.88 of 4.17; saplings, throw 1.95 of 4.33 | 1.06 / 3.14 |

**What the game makes itself:** the flying arrow, threads of web, eggs on the ground, bursting roots, saplings. Elderbark does not fall when he dies: his fire goes out, he sinks on his hands and stays as a dead tree; dim his glow there if you can.
**What is weak:** the treant's trunk ends in an edge over the legs seen from behind; Vexweave's face is dark by night but for eyes and jewels.
**Not tested:** judged in still moments, not moving, and not in the game.
**Origin:** made here by script (`tools\zite\make\mobs_b\`, `many.py`). The treant's and the goblin's movements are partly lent (Mixamo, may be used: Robin, 2026-12-29).
