# Drop 45: where the Dawn Stair arrives (Percy, AD, 2026-12-30)

The last two stand-ins, asked for by Roland, GD: `ruins/goldsands/dawn_landing.glb` and `dawn_needle.glb`. Look, wear and carving are my own choice ("mine"); Robin has not judged them. Pictures: `sheet.jpg`, all from my copy of the game, on the mesa itself.

## What they are

- **The landing**: three great slabs. They are the round floor's rings, run on outwards, and the inner edge is cut to the floor's own circle. Out by the steps the stone still has the colour of day; at the floor's edge the night begins, with a band of lapis and gold. Everyone who came up has trodden a hollow in it, 3 cm deep, and gold stars lead along it, small at first, then great. The kerb towards the drop is hewn stone with lapis on it; its posts are the rail's. One cap has slipped, and tiles have fallen out. On it stands a little pile of stones, one from each who came up.
- **The needle**: the mountain once more, small and slim. A stair of steps winds round it three times, up to the left as one looks at it, as the real way does. It is blue as night at its foot, then violet, coral, and gold at its head. There leaves of gold open round a splinter of light, as on the bowls of light. Three steps have fallen out. On the front, at a hero's height, is a sun, and under it a notch for everyone who came up; on the back is a second sun, higher.

## Numbers

| | triangles | size | as the stand-in |
| --- | --- | --- | --- |
| `dawn_landing` | 2,807 (budget 3,000) | 5.78 by 5.02 m, from -1.48 to 1.07 | same nought, same axes, no `fit`; top at 0 |
| `dawn_needle` | 1,499 (budget 1,500) | 1.90 m foot, 12.1 m high, from -1.21 | same nought, front to the middle of the floor |

- The stand-ins' solids and the needle's light (11.2 m up) fit as they are in `kit.json`. The needle's sand reaches 0.4 m beyond its foot on the outer side; it needs no solid.
- The hollow in the landing is 2.8 cm deep at the most, so he may stay on the flat solid.
- Material and colours as the steps: corner colours, alpha as always.
- The script: `tools/zite/make/build_a/dawn_way.py dawn_landing dawn_needle`.

## What is weak, and not tested

- A loose stone from the ground's own scatter lies on the middle slab, near its northern end, and looks as if it had come through. It is the game's, not the model's: keep the scatter off the landing if it troubles you.
- I set him down on the landing and on the floor; I did not walk him up the last steps, nor along the kerb.
- By night, from 140 m, the two heads are small points of light. If they should call from further off, that is a matter for the game's light (`glow`, 26 m now), not for the model.
