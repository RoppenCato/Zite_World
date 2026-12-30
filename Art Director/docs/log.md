# What was done, by date

**2026-12-30** (Percy, AD)
- The look decided and written down (`direction.md`), the names of all nature, props and buildings fixed (`names.md`).
- The studio's hand made: `tools\zite\` (colour, shapes, plants, stone, cloth, the last layer of paint; bones and movements; a body on two legs with the hero's movements lent; a body on four; pictures; a checker). Grown from Baldr's sculpt kit.
- For Baldr: a pipe whose rings run the wrong way looks merely "too dark", for its shade is reckoned inside out: test a shape's volume (it must be over nought). Movements lent as turns against the rest pose fit any proportions; only the feet need setting again.
- Delivered so far, each with its notes in `out\`: first look, weapons (130), icons (598, without the armour's), nature of the first four lands, the towns Hearthglade, Millbrook, Lanternroot, Aurenhal, the land with the Zite, props, the hero with 95 movements, three mounts, armour of both classes (26 sets), the creatures of Sunblossom Valley, Moonwhisper Woods, Mistveil Marshes, Evernight.
- For Baldr: Godot's import (`remove_immutable_tracks`) throws away the track of a bone that lies at rest in a movement, and the bone then keeps the pose of the movement before: a mouth open, a hat in the air. Give every bone that moves at all a track in every movement, a hair off its rest (`rig.py`, `whole`; for finished files `see\whole.py`). Tried in Godot 4.8.
- For Baldr: a weight that adds up to nothing, or a leaf made too wide, becomes a number that is none, and Godot hangs on the file without a word. `check.py` looks for them.
- For Baldr: the starter hero's `hit` walks 1.2 m backwards; a movement that is lent should be looked at for that (`see\drift.py`).
- For Baldr: `look.py` hides meshes whose names end in `_1` or `_2` (it takes them for far shapes).
- For Baldr: with a dozen helpers and three places for Blender, a queue ordered by who has waited longest, with a head start for what others wait for, kept everybody moving (`tools\zite\bl.py`).
- Evernight taught: a violet creature on a violet land by night cannot be seen, however good its shape. Of each land's creatures at most a third may wear the land's own colour.
- 2026-12-30, night: the lands (nine), the far towns, Stiltmere, the ice creatures, the second half of the townspeople. **An alphabet of our own** (`zw.SIGNS`: moon, star, spiral, leaf, drop, sun, wave, eye, flame, seed) instead of runes, everywhere.
- **What looks Viking, and is not used here** (Robin: the game should not look like his survival game): runes, round shields (worst in a row), horned or winged helmets, dragon heads on gables, grey timber. A door, a table top, a kite, a painted sun do the same job. Found late on six things; look for it first.
- For Baldr: a body turned on a lathe closes its ends, so a flat ring gets a lid (`turned()`); a sign drawn as flat ribbons costs a sixth of one drawn as pipes; count and look without Blender first, it saves most of the waiting.
- For Baldr: before a piece of work is moved from one helper to another, ask the first whether it is begun: Gullsrest was finished before the message came.
- 2026-12-30, late night: the last townspeople (57 of 57), the mountains' creatures with Gorrok, Skarn and Vyrathax. With the castle's pieces every name on the list has its model (958 of 958).
- For Baldr: **a corner whose normal has no length** is no number to the shader, and with the glow it can make the whole picture black for a moment. 85 of 959 files had some, from faces with no width. A check that reads only float normals misses those stored in bytes. `tools\zite\normals.py` finds and mends them; `glb.py` calls it for every file it writes. That this was the cause of the black picture seen once is likely, not proven.
- For Baldr: a shot judged from a slanting view hid guns that aimed forty degrees beside the target: look at every aim from straight above.
- For Baldr: when one file holds his and her mesh, a photograph for an icon must choose one, or both lie on top of each other and look like a blur in the shape.
- For Baldr: measure the speed at which planted feet hold still for every creature and give the game the table (`models\mobs\paces.json`), or everything slides.
