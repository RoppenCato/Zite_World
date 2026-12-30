# Effects

Owner: Stan. `game/src/fx/`, `game/data/fx.json` (368 rows), `game/shaders/`. Everything that flashes, burns, freezes, thunders or marks the ground.

## How it works

- One door: `Fx.play(id, {"at": where, ...})`. An id is a row in `fx.json` (school, colours, sizes, seconds) and a drawing in `book_*.gd`: the hero's, the mobs', the bosses', the plain ones, the joys.
- An id nobody has drawn gets a plain burst and says so once.
- Places call `crystal_hum`, `portal_evernight`, `fire_camp`, `fire_torch`, `fire_brazier`, `magic_lamp`, `chimney`, each with `{"at"}`.

## Rules that hold

- **The foe is read through it.** Of wards, pillars, whirling wind and standing fire the half between the eye and whoever stands inside is thin (mine and Stan's).
- **Nothing solid stands between the eye and her, or whom she has chosen.** Crystals and tongues of fire there grow to a third or half their height and are thin; smoke and bursts thin out too, and so does whatever is so large and near that it would fill the glass. The shaders do it by themselves (`way` and `fills` in `fx.gdshaderinc`; `fx.gd` tells them whom she has chosen). A recipe says `"round": true` for ice that grows about somebody.
- **What a boss lays over the ground never hides what is painted on it, nor him** (Ross's find 38). Smoke, dust, pollen, mist and breath are thin near the eye, thin under knee height, and give way before him and whom he fights; warnings are drawn above them. One place says so for all: `shaders/fx/seen.gdshaderinc` (`way`, `fills`, `low`), and whatever is new and cloudy asks it too, the motes left behind in the air as well: those of Queen Honeymaw's sting had never been told, and were the find.
- **A blade's blow on a small foe is small, and beside him** (the half of find 12 that is mine). Less than half the size and at the side the blow comes from, for whoever is under 1.4 m; as large as ever from 1.8 m on, and between the two it grows. Not 1.3 m sharp: goblins are 1.30 to 1.35 m tall, and two of a camp would have been struck in two ways.
- **Ice is glass** (`glass.gdshader`): seen through, bright at its rim and edges. What has a paint of its own, steel and earth stay solid (`ice.gdshader`).
- **What a blow leaves standing is gone within a second.** A light in the middle of a body burns it white: it hangs at the feet, small.
- **A boss's entrance** lies on the ground: rings outward from his feet, sparks below his knee, an arc of light behind him; over in 1.2 seconds.
- **A warning on the ground** is red with a pale rim, whatever the boss's colour; it fills as the blow comes near.
- Never a flash over the whole picture, never a shake of the eye (Robin's rule of old). Signs are our own: nobody's letters, nobody's emblem.

## The land's crystals (`shaders/crystal.gdshaderinc`; Roland, GD gave them to Stan on 2026-12-30)

- They burnt white near the eye because of their own light from within; the glow of the picture then carried it over whole faces. Now a face is never brighter than sunlit snow (`most`, 0.68); only the thin pale edges are, and those of a crystal close by less. The Zite over the city has a `most` of its own and shines as brightly as before.
- **They thin out as trees do**: before her, before whom she fights (`fx.gd` tells them), and within 3 m of the eye. A dotted outline and the snow at the foot stay.
- **The eye goes past them** as it goes past trunks (`places.gd`, `plants.gd`): it was pressed against her back by them, and that hid more than the crystals did. So a bolt too flies past a big crystal, as past a trunk.
- How to look: `sh tools/play.sh crystals C:/folder`, then `python tools/fx/crystals.py C:/folder [C:/older] sheet.jpg`: twelve fights, how much is burnt, how much of both is seen. `terms=a1` leaves each part of the light out in turn; `cost=1 old=C:/old.gdshaderinc` measures beside an older shader.
- Twelve fights on 2026-12-30, before and after: burnt 5.2 % of the picture on the mean (16 % at worst), now 0.1 %; hero and foe both seen in 6 of 12, now in 12 of 12.
- Cost at 3440x1440: 0.1 ms more than before; up to 1 ms more where a giant one used to fill the picture, for what stood hidden behind it is drawn now (0 to 0.5 ms more than with no crystals at all).
- Big ones (over 3 m) in Frostfang: 115. Four stand within 6 m of a road (-888,-1109; -898,-1114; -1134,-1190; -869,-1083), two within 5 m of a place where mobs live (-1085,-880; -834,-1110). Moving them is the bake's (`tools/places/wilds_lay.py`).

## What it costs

At 3440x1440 with 60 effects alive: 0.5 to 0.6 ms on the card spread before the hero, 1.8 to 2.2 ms all close to the eye; 0.6 to 1.0 ms of our own code. Measured in the gallery on 2026-12-30.

## How it is tested

- `sh tools/play.sh fx C:/folder only=m_meteor_hit,enrage` (pictures, evening and day), `cost=1` or `cost=near` with `W=3440 H=1440`.
- Every spell from her own eye, three foes round her: `cls=magician play="lvl 60; gear 60 epic; learn all; dummy 1.2 2.9 60; dummy 1 -2.9 60; target dummy 3.6; use m_meteor target; secs 1.2; strip meteor 12,6"`; `act nearer` six times: the eye close behind her.
- What bosses lay over the ground, and a blow on a small foe: `sh tools/play.sh clouds C:/folder [who=queen_honeymaw,mawgrim|blows] [clock=0]`, then `python tools/fx/clouds.py C:/folder [C:/older] sheet.jpg`: how much is seen of the ground, of a mark's rim, of what lies there, of him and of the foe, with the clouds beside without. `!!` stands where less than a third of the ground, half of him or of the foe, or six tenths of a rim is left. Not faults: beams that are themselves the danger (Morvane's six hands, the lines of frost), and a rim that is just going out.
- In the game: `play="secs 2; fx m_meteor_hit 9; secs 0.3; snap a"`; the signs too (`mark_circle`, `mark_ring`).

## Weak, and not looked at

- Circles of signs under a caster are thin on sunlit grass, the gold ones most. Glacier Orb and Ball Lightning are small by day at 9 metres. Warnings are weakest on sand.
- A sign on the ground also paints the feet of who stands on it.
- Not seen in the real game: King Zithrael's third act; the new entrance on 15 of the 19 bosses; every effect by day.
