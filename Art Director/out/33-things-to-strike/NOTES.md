# Drop 4c: four things to strike, and a light on three staffs (Percy, AD, 2026-12-30)

Asked for by Roland, GD: what must be broken in four boss fights, until now cones and balls. `models/mobs/<id>.glb`, one mesh and one material each. The shapes are mine. One rule for all four: **a light burns within, and it is seen from every side**, because they stand turned any way. That light is what one strikes at, and when the thing breaks it is gone.

| Id | What | Triangles | High x wide |
| --- | --- | --- | --- |
| `crystal` | a tuning fork of rose and blue crystal, for Skarn hums in F; the note hangs between the prongs, golden, so that it is not taken for one of the crystals of his cave. Gold clasps, as on himself | 612 | 2.4 x 1.4 |
| `egg` | a basket of silk held by threads; behind the windows of it a small light with eyes runs round and looks out | 1,380 | 1.1 x 0.9 (1.5 with the threads) |
| `sapling` | Elderbark as a child: hollow right through, his blue fire in it, small antlers with buds of light | 1,496 | 1.45 x 0.95 |
| `ice_tomb` | six blades of ice shut like a bud, room for one inside, gaps to see him through, a crack of light on every blade | 984 | 2.4 x 1.6 |

Movements: `idle` (goes round: 4 s, the egg 6 s), `hit` (0.43 s), `death` (1.23, 0.93, 1.33, 1.13 s). It is called `death`, not `die`, because that is the name the game plays. What lies there afterwards is only a husk.

## The staffs

`tip`, an empty node that goes with the hand, in `kobold_candler` (the flame of the great candle), `lizardman_shaman` (the green stone) and `swamp_witch` (in the lantern, which swings). Seen in the game: the light sits there. Nothing else in the three files changed but 177 normals of the candler (compared number by number).

## For Roland, GD

1. **The tomb never stands round him.** Two things: `isolde.gd`, `_tomb()` puts it 0.57 m beside him (`+ Vector3(0.4, 0, 0.4)`), and `_spread()` in `mobs.gd` then pushes it out of him. In my trial copy I took away the first and left out of the second what has the meta `tomb`: he stands in it, and it breaks around him. The picture of the tomb is from that copy.
2. **They stand turned at random** (`Mob.new`). If a `post` turned to him once as it comes (`m.yaw = m.yaw_to(him().at)`), one would always see the sapling's face.
3. `hud.gd:247` says "Invalid access to property or key 'move'" once in the runs of my trial copy that had boss fights in them; I have not looked for the cause.

## Not seen

The four breaking close by in the game, but for the tomb: his own blows hide them. The breaking was judged in the studio, moment by moment. No frame counts.
