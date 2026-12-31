# Drop 56: the icons of Robin's new talents (Percy, AD, 2026-12-31)

His words: Bladestorm "Needs a cool icon". The names and what they do are his; how they look is mine.

**To take:** these nine from `out/game/ui/icons/`, 128 px as always.

| File | In place of | What one sees |
| --- | --- | --- |
| `bladestorm.png`, `w_bladestorm.png` | new; the same picture twice | he himself from above, a great axe coming round at you, in a whirl of blade-fire |
| `warcrime.png` | new | a great sword and a great axe, crossed |
| `static_overload.png` | new | blue lightning has jumped, a golden bolt falls where it landed |
| `executioner.png` | the old one | the fallen foe's skull; what leaves it goes into the axe |
| `sunfire.png` | the old one | Dawnling in flames |
| `heart_of_the_phoenix.png` | the old one | a wild phoenix out of a fireball |
| `cold_blood.png` | the old one | a drop of blood gone to ice |
| `grounded.png` | the old one | a boot set down, the lightning runs off into the earth. The old one said "earth", not "standing still" |

`executioner`, `cold_blood` and `grounded` serve for the auras too. `red_harvest.png` and `endless_rage.png` are still in my folder; take them out of the game when the two ids go.

Painted at 512 and brought down to 128, like all the others. Need one large? `P.done(big=True)` gives it.

**Made by** `tools/zite/make/icons/round3.py` (the pictures) and `things_talents.py` (the warrior and the phoenix in them): `python tools/zite/make/icons/make.py r3`. Nothing from outside. The other icons come out of the scripts the same as before, to the last pixel.

**Not tested:** in the game. Looked at large and at 40 pixels, beside Storm of Steel, Cyclone Slash, Headsman's Due and Phoenix.
