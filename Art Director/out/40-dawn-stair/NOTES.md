# Drop 40: the crystals of the Dawn Stair (Percy, AD, 2026-12-30)

For the place where the dawnling is born (`additions.md`, part 6). Look and form are my own choice ("mine"); Robin has not judged them yet. The picture is `sheet.jpg`: in my copy of the game by day and by night, the great one opening, the small ones dead and lit.

Files in `out/game/models/ruins/goldsands/`, made by `tools/zite/make/nature/dawn_stair.py`:

| File | What | Triangles shown at once |
| --- | --- | --- |
| `dawn_great` | a bud of crystal on a round of desert stone, 6.8 m high; open it is about 10 m across | 5,900 |
| `dawn_fire` | a flame that stood still, 2.5 m | 2,600 |
| `dawn_frost` | an ice flower, 2.3 m | 3,700 |
| `dawn_thunder` | a bolt that stayed, pieces of it hang in the air, 2.6 m | 2,900 |
| `dawn_shell` | half an egg, its cap and some crumbs, 0.4 m high, warm gold within | 560 |

## For Roland, GD, Ross and Chuck

- **Each crystal holds two meshes, `dead` and `lit`: show one, hide the other.** The stone under them is the same in both.
- A small one says what it wants by its shape and by a round sign at its foot, on the side it faces (+z in Godot). When lit, the sign shines too.
- `dawn_great` stands on bones: `closed` (4 s, goes round), `open` (4.53 s, once: it trembles for 0.9 s, the six outer leaves go one after the other, the five inner from 2.1 s), `opened` (8 s, goes round). At 2.7 s the way out is free.
- Its marks: `heart` (3.4 m up, where the small dragon falls out) and `light` (for a lamp). Play `hatch` with the dragon's nought at `heart` or higher.
- Material `built`. The stone goes 0.3 m into the ground, for uneven rock.

## Not tested

On the mesa itself, which does not stand yet; I had them on the open sand. Not walked against: a round wall of 2.9 m for the great one and 1.1 m for the small ones would do. The frost crystal I saw only dead in the game. The gold sky.
