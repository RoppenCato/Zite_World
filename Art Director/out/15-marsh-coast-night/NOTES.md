# Drop 3l: the plants and rocks of the marsh, the coast and the night (Percy, AD, 2026-12-30)

**What:** `out/game/models/nature/mistveil` (32), `stormcoast` (25), `evernight` (35): every id the lists ask for.
**Why:** each land has its own light and its own small jokes, as in a painted storybook. The marsh: a stone face asleep, frogs, pitcher plants, stumps with candles. The coast: pines bent by the wind, nesting gulls, corals and a pearl shell. The Evernight: blue trees hung with lights, a dragon's skull among roses, constellations in the rocks, a star asleep on a stone. The ideas are mine.

**How the game uses them**
- The coast's wind pines and sea grass all lean to +x. Turn them only about 25 degrees either way, or the wind seems to blow two ways.
- The Evernight's `floating_rock_*` have their middle at y = 0: lift them as high as you like.
- The signs on graves and arches are our own alphabet (moon, star, spiral, leaf, drop, sun, wave, eye, flame, seed), no runes.
- The Evernight wants a dark blue path and ground: the plants carry the light (moon white, turquoise, rose, amber).

**Triangles:** all under the check's 6,500, but over the wish: mistveil boulder_a 1,690, mound_a 2,413; stormcoast seastack_c 3,189, barnacle_rock_a 1,957, boulder_a 1,691, bush_a 982; evernight ruin_wall_a 3,190, floating_rock_c 3,170, boulder_a 2,370. The small marsh pieces that stand by the thousand (mushrooms, reeds_b, cattail_a: 346 to 375, lily_b 531) are being made lighter now.

**Weak:** mistveil's grave_b looks like a wheel cross, a real faith's sign: being replaced. mound_a from behind, fern_a and evernight's ruin_column_c are plain. The violet grass lies close to the ground's colour: being mended.
**Not tested:** nothing seen in the game. The wind has not been seen moving. In the scenes the sky, haze, moon and ground are painted by the studio's script, so the game will look different.
**Origin:** made here by script (`tools/zite/make/nature/`: grow2.py, mistveil.py, stormcoast.py, evernight.py, scene2.py).
