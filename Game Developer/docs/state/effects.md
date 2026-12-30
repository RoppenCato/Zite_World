# Effects

Owner: Stan. `game/src/fx/`, `game/data/fx.json` (368 rows), `game/shaders/`. Everything that flashes, burns, freezes, thunders or marks the ground.

## How it works

- One door: `Fx.play(id, {"at": where, ...})`. An id is a row in `fx.json` (school, colours, sizes, seconds) and a drawing in `book_*.gd`: the hero's, the mobs', the bosses', the plain ones, the joys.
- An id nobody has drawn gets a plain burst and says so once.
- Places call `crystal_hum`, `portal_evernight`, `fire_camp`, `fire_torch`, `fire_brazier`, `magic_lamp`, `chimney`, each with `{"at"}`.

## Rules that hold

- **The foe is read through it.** Of wards, pillars, whirling wind and standing fire the half between the eye and whoever stands inside is thin (mine and Stan's).
- **Nothing solid stands between the eye and her, or whom she has chosen.** Crystals and tongues of fire there grow to a third or half their height and are thin; smoke and bursts thin out too, and so does whatever is so large and near that it would fill the glass. The shaders do it by themselves (`way` and `fills` in `fx.gdshaderinc`; `fx.gd` tells them whom she has chosen). A recipe says `"round": true` for ice that grows about somebody.
- **Ice is glass** (`glass.gdshader`): seen through, bright at its rim and edges. What has a paint of its own, steel and earth stay solid (`ice.gdshader`).
- **What a blow leaves standing is gone within a second.** A light in the middle of a body burns it white: it hangs at the feet, small.
- **A boss's entrance** lies on the ground: rings outward from his feet, sparks below his knee, an arc of light behind him; over in 1.2 seconds.
- **A warning on the ground** is red with a pale rim, whatever the boss's colour; it fills as the blow comes near.
- Never a flash over the whole picture, never a shake of the eye (Robin's rule of old). Signs are our own: nobody's letters, nobody's emblem.

## What it costs

At 3440x1440 with 60 effects alive: 0.5 to 0.6 ms on the card spread before the hero, 1.8 to 2.2 ms all close to the eye; 0.6 to 1.0 ms of our own code. Measured in the gallery on 2026-12-30.

## How it is tested

- `sh tools/play.sh fx C:/folder only=m_meteor_hit,enrage` (pictures, evening and day), `cost=1` or `cost=near` with `W=3440 H=1440`.
- Every spell from her own eye, three foes round her: `cls=magician play="lvl 60; gear 60 epic; learn all; dummy 1.2 2.9 60; dummy 1 -2.9 60; target dummy 3.6; use m_meteor target; secs 1.2; strip meteor 12,6"`; `act nearer` six times: the eye close behind her.
- In the game: `play="secs 2; fx m_meteor_hit 9; secs 0.3; snap a"`; the signs too (`mark_circle`, `mark_ring`).

## Weak, and not looked at

- Circles of signs under a caster are thin on sunlit grass, the gold ones most. Glacier Orb and Ball Lightning are small by day at 9 metres. Warnings are weakest on sand.
- **The great pillars in Ross's pictures of the Yeti Terraces are the land's own crystals**, not hers: they stand there without any spell (-834, -1112; -820, -1128), and nothing thins them before the eye (`crystal.gdshaderinc`, Keith). Neil's `between` put into it helps a little; most of them stand beside her, not before her.
- A sign on the ground also paints the feet of who stands on it.
- Not seen in the real game: King Zithrael's third act; the new entrance on 15 of the 19 bosses; every effect by day.
