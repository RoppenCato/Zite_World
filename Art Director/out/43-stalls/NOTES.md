# Drop 43: the stalls of the tailor and the scribe, and the sunken chest (Percy, AD, 2026-12-30)

For the new trades (`additions.md`, part 2) and the chests in the sea (part 5). Look and form are my own choice ("mine"); Robin has not judged them yet. Pictures: `sheet.jpg` (in my copy of the game), `booths.jpg` (the nine roofs in the studio).

**Nine roofs, a town's own way each**: `out/game/models/town/<hub>/booth.glb`, 3.6 wide, 2.8 deep, about 3.6 to 5 m high, made by `tools/zite/make/build_a/booths.py`. Open to the front and at the sides; one can walk under them.

| Town | Its roof |
| --- | --- |
| millbrook | green shingles, flowers in the gutter, a dovecote on the ridge |
| lanternroot | a violet mushroom with a snail on it |
| stiltmere | two leaves of the water lily, a frog on the lower |
| anvilrest | copper ribs, a dwarf's face over the way in, runes that shine |
| saffra | a striped cloth between four poles, a carpet behind |
| emberhall | a roof of coloured shingles under snow, two goats' heads |
| gullsrest | a boat turned over, a gull on its keel |
| lastlight | a night cloth with stars, a moth asleep on it, small lamps on a string |
| aurenhal | a round tent in white and turquoise with a pink pennant |

**What stands under them**: `out/game/models/props/`, made by `tools/zite/make/build_a/stalls.py`:

| File | What | Triangles |
| --- | --- | --- |
| `loom_a` | the tailor's loom, a cloth half made on it: a crystal of Zite over hills | 8,700 |
| `cloth_rolls` | rolls and folded cloth on a rack | 10,500 |
| `dress_form_a` | the dressmaker's figure with a dress half pinned (name mine) | 5,600 |
| `scribe_desk` | a slanted desk with a scroll begun, ink, a goose's feather, a lamp; the scribe sits behind it | 4,600 |
| `scroll_rack` | a shelf of rolls, each with its seal | 8,000 |
| `sign_tailor`, `sign_scribe` | signs that hang from their nought (y 0): a spool and needle, a scroll and feather | 3,400, 2,100 |
| `chest_sunken` | a chest from the bottom of the sea, with weed, shells and a starfish; gold in it (name mine) | 7,100 |

## For Roland, GD and Chuck

- **`chest_sunken` has two meshes, `body` and `lid`**, as `chest_a` has: the lid's nought is its hinge; turn it by about -104 degrees round x and it stands open. The gold is always in it and shows only then.
- **The lamp of every roof hangs at x 1.25, z .95**; a light may go there: millbrook y 2.25 `#ffb53a`, lanternroot 2.26 `#ffb53a`, anvilrest 2.25 `#ff8424`, aurenhal 2.25 `#ffc04a`, saffra 2.29 `#ff9a1e`, stiltmere 2.22 `#ffa726`, emberhall 2.24 `#ff8a2a`, gullsrest 2.33 `#ffb648`, lastlight 2.28 `#4fd8e8`. In lanternroot keep the stand-in's second, pink light under the cap (`#ff9ad8` at 0, 2.4, .2). The scribe's lamp stands on the desk.
- The front edges hang 2.3 m up or higher; the lamps' feet are at 1.9 to 2.07 m, so a tall hat may touch one.
- `dress_form_a` stands nowhere yet: beside the loom, at the front corner, she is the first thing one sees of the tailor from afar.
- The walls (what stops one): four posts at x 1.62, z 1.18, thickness .15 to .35, and the low wall behind.

## What is weak

Each roof is one mesh, so its cloth does not sway. The fence of lanternroot is thin. The lamp of lastlight is half hidden behind the hem.
