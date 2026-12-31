# How everything in Zite World is made

By Percy, AD, 2026-12-30. For every helper who makes a part of it: read this whole page, then the docstrings at the top of `zw.py` (always), `rig.py` (what moves), `man.py` (two legs), `four.py` (four legs), and the example nearest to your work in `make/examples/`. Everything is made by script and can be made again.

```
python tools/zite/bl.py tools/zite/make/<yours>/<script>.py args...      runs in Blender, unseen (it waits its turn: three at once in the whole studio; LIMIT=600 before it for more than 300 s)
python tools/zite/look.py pieces <folder or files> out.png cols=6 cell=300x300       many things on one sheet        (weapons: view=-15:6 lift=1; their edge is along x)
python tools/zite/look.py turn x.glb out.png clip=idle cell=420x460                   one figure from six sides
python tools/zite/look.py clips x.glb out.png cell=230x200 n=6 views=side             every movement, moments in a row (views=three too)
python tools/zite/look.py time x.glb attack out.png n=8                               one movement from two sides
python tools/zite/look.py one x.glb out.png w=900 h=900 view=-35:14 [night=1] [clear=1: see-through, for icons] [hold=R:sword.glb] [over=armour.glb wear=...]
python tools/zite/check.py mobs                                                       what is missing, what breaks a budget
```
Run them from `C:/dev/Zite World/Art Director`. Then LOOK at the picture with the Read tool. Nothing counts as made until you have looked at it.

## Where things go
- Scripts: `tools/zite/make/<your folder>/`. Pictures and trials: `work/<your folder>/` (not in git). Finished: `out/game/models/<path as the name says>.glb`, icons `out/game/ui/icons/<id>.png`. Put a thing there as soon as it is good: the game takes it at once.
- Touch only your own folders. `zw.py rig.py man.py four.py` are shared: do not change what is there. A fault in them, or something all need: write it in your report, or, if it is new, small and yours, put it in a module of your own beside them.
- Never touch `C:/dev/Zite World/Game Developer`, `Sound Director`, `C:/dev/Baldr` (read and copy from them freely). No git commands (Percy, AD commits). No download, no install, no window. The repo is public: nothing private, no name or shape out of another game or film.
- Names are fixed: `docs/names.md`, the game's `docs/town-ids.md`, `docs/design.md`. Never another name.

## The look
**A painted storybook of light.** Saturated luminous colour, big soft shapes with a clear outline, warm sun and violet-blue shade, glowing plants, crystals and runes. No ink line, no grey-brown realism. Magic and wonderful (Robin, 2026-12-29), and nothing like his Viking survival game.
1. **Shape first.** Seen from 6 to 20 metres: a mob is 100 to 200 pixels high on the screen. In black alone one must know who it is, and which way it faces. Exaggerate: a large head, large hands, large eyes (an eye less than 1/10 of the head's height is lost), thick thick and thin thin. Nothing symmetrical to the hair, nothing ruler-straight, never a plain box or cylinder.
2. **Three sizes of form.** One or two great masses, a few middle ones that overlap the outline (hood, sack, horns, ruff, shoulders), few small. 70 parts plain, 25 middle, 5 small. A thing with only small parts is noise; with only large ones it is a toy.
3. **Colour.** Two neighbouring colours and one opposite accent. Shade goes to violet, light to warm: `finish()` does this, once, last. Nothing grey, nothing black, nothing muddy. The zone's own light and colours are in `design.md`, 2.
4. **Something shines** on most things: eyes, a rune, sap, a lantern, a crystal (`glow`, alpha .1 to .4). Not everything.
5. **Variety.** Two things in one row on a sheet must not share an outline. A tree `_b` is another tree, not `_a` turned round.
6. **Story.** Each thing has one detail one smiles at: a leaf on the slime, a stolen spoon on the goblin's belt, a snail on the stone.

## What is easily got wrong
- Colours are named in `PAL`. `finish(..., ground=0.0)` darkens near the ground; `ground=None` for what hangs, flies or is held.
- Thin things (stems, ropes, bars) want at least 4 cm at town scale; under that they flicker.
- Parts may simply run into each other; do not try to cut and weld. But nothing may float: look from behind and from below.
- A skin from `blob` is smooth; call `crisp(s, 50)` for edges. Boxes, blades and stones come crisp.
- What is worn on a moving body: weigh it like the body beneath (`m.wear`, `W[:, tuft.root]`), or give it wholly to one bone (helmets, belts, buckles). After the first picture look at the walk and the blows: a shoulder plate that goes through the head is the usual fault.
- Bones move and turn, never scale. A loop has no closing pose. The blow of `attack` lands between 40 and 55 % of the clip, and the notes say when (seconds).
- Triangles (at most): hero 14k with hair, armour 10k a set, weapons 1.5 to 4k, mobs 6 to 12k, bosses 15 to 40k, folk and mounts 10k, trees 2 to 6k, rocks .3 to 1.5k, small plants 50 to 300, houses and props 1 to 12k, land 5 to 40k. What stands by the hundred (grass, flowers, small stones, fences, lamps): as few as you can.
- One mesh, one draw. A second mesh only where the names ask for it (a lid, sails, a ring that turns, `cloth`).
- Everything standing on land goes on 0.3 to 1.6 m below y = 0. Doors and faces to the front (-y while modelling, +z in the file). A man is 1.8 m high, a door 2.4 x 1.3, a step .2, a storey 3 to 3.5.
- Wind: `s.w` 0 (trunk, stone) to 1 (a leaf's tip); `s.k` a clump's own number. leaves, crown, tufts, petals, banner set it themselves.

## How to work
Make the first thing all the way, look at it large and at the game's size, mend what is weak, twice or three times; only then the next. Reuse your own functions, but change proportion, stance and outline every time. Look at your sheet as a stranger: what is the ugliest thing on it? Mend that one. Stop when each is good, not when each is perfect: there are nine hundred things to make.
**Report** (short): what is delivered, what is weak or not looked at, the path of one sheet for each group (`work/<yours>/sheet_*.png`, at most 1900 pixels wide), blow times for movements.
- `four.py`: in `tail_` (and `tup` of the gaits) a POSITIVE `up` lowers the tail. It stays so, for finished beasts were judged with it: give a negative number to lift it, and look at the run from the side.
- `fall_dead` and `rise` lent to a body much larger or smaller than a man go into the earth: call `m.ground('fall_dead')` after lending.

**Movements**: `make/moves/more.py` makes them (its top says how), `make/hero/add_clips.py` puts new ones into the finished heroes without touching anything else, `make/moves/blow.py` and `plate.py` measure a blow and what the weapon goes through, `make/moves/film.py` makes a film for Robin's phone.

**Checks for figures** (`see/`): `drift.py file.glb` shows movements that walk away from their place; `whole.py file.glb` gives every bone that moves at all a track in every movement (rig.py's `save` does it by itself now): Godot's import throws away tracks that lie at rest, and the bone keeps the pose of the movement before. `dress.py` pictures the hero in his armour.
