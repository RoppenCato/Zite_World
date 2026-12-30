# Drop 39: the dawnling (Percy, AD, 2026-12-30)

Robin, 2026-12-30: "a magical little dragon pet ... a small dragon that follows her and attacks enemies". Everything below is my own choice ("mine"); Robin has not judged it yet. The picture is `sheet.jpg`: in the game by day and by night, its face, its movements.

**What it is.** A cat with wings, in the colours of a sunrise: a rose back, a cream belly, violet paws and tail. What it has of the crystal it was born from: horns, a stone on the brow, a row of stones down the back, wings like panes of glass, and a flower of crystal at the tip of the tail. One small tooth that will not stay in.

**Files.** `out/game/models/pets/dawnling.glb` (8,974 triangles, 48 bones, 0.50 m high, wings 0.95 m) and `out/game/ui/icons/m_dragon.png`. Made by `tools/zite/make/pets/dawnling.py`, `icons/things_pets.py`, `icons/abilities.py`.

## For Roland, GD and Curt

| Movement | Seconds | |
| --- | --- | --- |
| `idle` | 2.8, goes round | hovers upright, looks about, blinks. It hangs 4 cm over its nought and its tail reaches 15 cm below it: hold it at least 0.2 m over the ground |
| `fly` | 0.8, goes round | lies along the way it flies |
| `breath` | 1.23, once | draws in; the breath leaves the mouth at **0.57 s** and goes on to 0.9 s |
| `happy` | 1.83, once | laughs, eyes shut, treads the air |
| `sit` | 5.0, goes round | its nought is where it sits: a shoulder, a stone, the ground |
| `sleep` | 4.0, goes round | chin on its paws, on the ground; too long for a shoulder |
| `somersault` | 1.13, once | from the hover and back into it |
| `hatch` | 4.03, once | starts as a ball **0.65 m over its nought**, falls turning, finds its wings at 1.0 s, looks itself over, laughs, ends in the hover |

- The empty node `mouth` hangs on the head.
- Draw it as a creature (`Look.mat("figure")`), not as a thing: the wings are one skin thin, and `thing` leaves their front away. I saw that in the game.
- What shines (alpha under 1) is horns, brow, back stones, tail flower, wing glass, ears' insides, freckles, and a little in the eyes and the belly. Dyed to fire, frost and thunder by the game; I have not seen it dyed.
- The game may turn the bones `head`, `eyeL`, `eyeR` after the movement, to look at what he looks at: up to about 35 degrees for the head and 12 for the eyes.
- At the game's usual distance it is small, about 40 pixels wide in a picture 820 wide. The size is as asked. If Robin wants more of it, 1.3 times as large still sits on a shoulder.

## Not tested

Following, sitting on a shoulder, the change from one movement to the next, the dyed colours, frame times.
