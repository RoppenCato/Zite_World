# Drop 50: the two upper mounts raised (Percy, AD, 2026-12-30)

Robin, 2026-12-30: "There should be mounts at 20, 40 and 60. Being faster and cooler at 40 and fastest and coolest at 60."

**What I saw:** from behind, as he plays, his cape hid the lion's mane; at 40 one rode an orange behind with a small tail. That was a step down from the stag. The wyrm was better, but not by enough. The stag stays as it was.

| | Emberlion, 40 | Starwyrm, 60 |
| --- | --- | --- |
| size | 1.22 times | 1.28 times; the wings 6.8 m across |
| new | a crown of long flames that stands up round the rider; the tail a torch, three times as large; flames at the hocks; gold scales and a sun of rubies over the haunches | ribbons of light that fly behind the wing tips; the tail's sails half as large again; larger crystals down the back; more and larger stars; the head carried high, so that its crown is seen over his |
| triangles | 15,686 | 13,608 |

**Both are over what is agreed for a mount** (10,000 in `contracts.md`; all three were 12 to 13,000 from the start). Never more than one is on the screen (mine; say so if it costs frames).

**In the game: nothing to change to take them in.** Same names, same movements, same node `seat`, as broad as before under the rider, so his legs fit. The seat is higher: 1.82 m and 1.91 m.
- **The speed** (Dale's, `data/goods.json`): the Starwyrm runs as fast as the Emberlion, both 1.0. For "fastest at 60" it must be more. Up to 1.5 looks right: its glide is made for 10.8 m/s and the game's own `speed_scale` goes to 1.6. The lion's paws hold the ground at 10.8.
- `Mounts._lies` measures the ground .55 m before and behind the middle; for these two .67 and .70 are truer. Not needed on gentle ground.
- Its hue in motes: 14 sparks for all three now. I would give 14, 24 and 40 (mine).

**Looked at in the game:** both, by day and night, with him and with her, sword and staff: running from behind, from the side and before; standing, called, leaping.
**Weak:** the wyrm's wings go through trees and gateposts, now more than before. In the call one hind foot of the wyrm is 10 cm short of the ground for a moment.
**Not tested:** steep slopes, indoors, the narrow gates.
Made by `tools/zite/make/mounts/` (`Steed.grow` makes an animal larger and leaves the saddle at the rider's size). Nothing from outside.
