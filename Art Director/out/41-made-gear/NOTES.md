# Drop 41: gear made by hand, tiers 1 to 12 (Percy, AD, 2026-12-30)

"These items should be uncommon (green) quality and look different from the other gear you find" (Robin, 2026-12-30). What is found is treasure; this is the work of people's hands: seams one can see, patches, buttons, rivets, felt, reeds, turned wood. The designs are my own choice ("mine"); Robin has not judged them yet.

Pictures: `magician.jpg` and `warrior.jpg` (all twelve sets on her and on him in my copy of the game, by day and by night), `weapons.jpg` (all 72), `icons.jpg` (all 216), `by_night.jpg` (see below).

**The makers' marks.** The smith stamps a small hammer in brass, the tailor leaves a needle with a loop of thread, the scribe a quill on a round. Whoever sees one knows: somebody made this.

What he and she wear:

| Tier | Smith's armour | Tailor's robe |
| --- | --- | --- |
| 1 | Millwright: leather apron, striped shirt, flat cap with a pencil, mallet on the back | Wheatsheaf: wheat-yellow smock, cornflower apron, a hat like a straw beehive |
| 2 | Lantern Watch: quilted midnight-blue coat, kettle hat, a lit lamp at the belt | Lantern Silk: apricot and plum, blown up in rings like a paper lantern |
| 3 | Old Bark: red bark laced with moss-green cord, a wooden pot for a helmet | Mushroom Felt: raspberry and cream, a hat as broad as a toadstool |
| 4 | Dwarf Forge: dark hide apron, beaten copper, goggles, bellows on the back | Mountain Wool: knitted from hat to shoes, a shawl, a mustard bobble |
| 5 | Caravan: coral stripes, punched tin, a broad hat, bedroll and mug | Palm Silk: sea green and sand, wide trousers, a hat of one palm leaf |
| 6 | Oasis Guard: turquoise enamel on copper, a pointed helmet with chain | Carpet Weaver: cut out of a red and blue carpet, fringes on every hem |
| 7 | Stilt Walker: rolls of reed, lacquered slats, a wide woven hat, clogs, a creel with a fish | Reed Thread: teal under a cape of rushes, a deep woven hood |
| 8 | Hearthfire: brick-red apron, a small stove for a helmet, a warming pan | Reindeer Down: fat white rolls, a woven band, trousers of hide |
| 9 | Long Winter: white and ice-blue rolls, ear flaps, snowshoes on the back | Glacier Wool: a long pale coat of cables, silver clasps |
| 10 | Shipwright: cedar planks laced with rope, a boat for a helmet, an anchor | Sailcloth: canvas cut like a sail, bell-bottoms, a flat hat with ribbons |
| 11 | Last Lamp: six-sided violet iron, a lit lamp in the breast, lantern-pane skirts | Star Thread: night blue, constellations sewn on in gold, a long nightcap |
| 12 | Zite Hammer: bright beaten steel, a plate at the belt for each of eleven lands | Zite Loom: patches of all eleven cloths, a reel of thread for a hat, one chip of Zite for a button |

What they carry is a tool of the same people, ground, painted or grown large:

| Tier | Sword | Greatsword | Shield | Staff | Wand | Orb |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | a dough cutter | a sail of the mill | the mill's wheel | a water wheel | a honey dipper | a harvest ball of straw |
| 2 | a lamplighter's blade | the key of the town's gate | a quilt with a reflector | a silk lantern | a candlestick, lit | a paper lantern |
| 3 | a leaf of steel in bark | tongues of bark | slabs of bark | a turned mushroom | a dyer's brush | a ball of felt |
| 4 | a great file | a giant's chisel | the kitchen pan | a distaff of wool | a drop spindle | a ball of yarn |
| 5 | a curved blade, stars punched in | a caravan knife with rings | the tea tray | a palm fan | a ladle of coconut | a ball within a ball |
| 6 | a palm-cutter's hook | the oasis gate | a gate in small | a carpet beater | a weaver's comb | a pincushion |
| 7 | an oar | a stilt | a fish trap | a wooden fish in the wind | reed pipes | a lidded basket |
| 8 | a poker | the bread knife | the bellows | a sleigh's bow with bells | a drumstick of down | a house in a glass |
| 9 | a snow knife | a sledge's runner | a snowshoe | a skein winder | a tuning fork | a humming top |
| 10 | a ship's cutlass | a pit saw | a boat's bottom | a block and a sail | a signal flag | a ship in a bottle |
| 11 | a lamp-house, lit | a church window, lit | the lamp itself | a spyglass | the great needle | a globe of the night |
| 12 | eleven small plates | eleven plates | eleven plates | the great shuttle | a quill of eleven patches | a ball of eleven patches |

So tier 12 is made of all the tiers before it.

## Files

- `out/game/models/armor/made_warrior_01 ... 12`, `made_magician_01 ... 12`: him and her, six pieces each, 20,000 to 23,900 triangles a file (under 12,000 a body), same meshes and bones as the found sets. `heads.json` has the 24 new ones: which hats hide the hair.
- `out/game/models/weapons/made_<sword|greatsword|shield|staff|wand|orb>_01 ... 12`: 1,300 to 3,500 triangles, same noughts and marks as the found ones.
- `out/game/ui/icons/made_<kind>_NN.png`, `made_<class>_<place>_NN.png`: 216 icons, photographed from the models. On all of them a line of stitches runs round the edge, and there are no rays: by that one tells them from the found ones in the bag.
- Made by `tools/zite/make/made_w/`, `made_m/`, `made_arms/`; icons by `tools/zite/make/icons/items.py`.

## For Roland, GD, Norm and Glenn

- **New armour must come in through your `tools/take.py`**, which writes its `.import`. Laid in by hand, Godot takes it in with its own settings and the hero stands there in his shirt. It happened in my copy.
- `Items._made` finds models and icons by itself; nothing to change.

- **By night what he carries went black** while his clothes stayed clear, found things and made things alike: `figure.gdshaderinc` gives who moves a faint cool light where it is dark, `thing.gdshaderinc` gives none to what he holds. `carried_by_night.patch` gives it the same (six lines, only for `carried.gdshader`; it fits main as of today: `git apply` from the root). `by_night.jpg`: above as it is, below with the patch, in my copy of the game. Neil owns that file; whether it goes in is yours.

## What is weak

- Warrior 08: in the deepest lunge a sliver of the knee comes through the apron. 02: riding, a little of the trousers shows at the hip.
- Her ponytail goes through the brim of warrior 05. The broad hats of 05 and 07 shade the face at noon.
- Magician 01 and 03 are dresses, on him too. 12 is busy near by; it is meant to be.
- `sword_12` and `greatsword_12` look like brothers. The staves differ mostly in their heads.
- The glass of orbs 08 and 10 is only a few lines; there is no see-through material.

## Not tested

Fighting, riding and swimming in the game itself; the helpers looked at those movements in the studio. Beards under chin straps. What hangs on the back together with a shield on the back.
