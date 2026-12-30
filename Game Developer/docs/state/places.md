# Places: the hubs, the city, the lairs, the wild

Owner: Chuck. How everything built stands on the land, and how it is changed. The names of the models: `docs/town-ids.md`.

## What there is

- `game/world/places/<id>.json`, 39 files: ten hubs, nineteen lairs (named as in the design), `ways` (bridges, signposts, milestones, shrines along the roads), `wild_<zone>` (camps of those who live there, two castles, the city of the dead, the abbey, small wonders).
- `game/src/world/places.gd` (`Places`): reads all of it at the start, gives `World` every solid and every floor one can step on, draws many of one thing in one go, near ones finer, lights the lamps that are near, moves what turns or floats.
- **It needs two lines in `game/src/main.gd`**: `Places.start(self)` before `Combat.start(self)`, and `Places.tick(dt, view.cam.global_position)` after `World.step(...)`.
- Who stands where: `"spots"` in a hub's file; `Places.spot(hub, word)` and `Places.turn(hub, word)`.

## How a place is changed

Never by hand in the JSON: it is written by the scripts in `tools/places/`.

```
python tools/places/hubs1.py millbrook        hearthglade, millbrook         hubs2.py: the seven others      aurenhal.py: the city (9 s)
python tools/places/lairs.py gloop_grotto     the lairs                      wilds_lay.py sunblossom: the wild of a zone (4 s)
python tools/places/ways.py                   bridges and signposts          make.py <word>: builds stand-in models again
python tools/places/walk.py                   walks all 79 ways of the land through all that stands and says where he is stopped
python tools/places/overlap.py                which of the land's plants stand inside a thing of mine
```

Each layout prints what floats, what sinks, whose door is blocked and which spot cannot be reached on foot, and draws a picture from above into `tools/places/out/`.
**When the land is baked anew, run all of them again** (a minute and a half): the heights go in by themselves.

## A line of a file

`m` model, `x z` where, `yaw` radians, `y` over the ground or `Y` over the sea, `s` size, `sx` width, `spin` [axis, speed], `bob` metres, `say` words on it, `lean` how much it rises for each metre towards its front (bridges between uneven banks), `beam` the lighthouse, `solid` "no".

## Rules that hold

- A step of 0.35 m can be taken; stairs and slopes are steps of 0.16 m to `World`, whatever they look like.
- The floor of a fight stays free; what the boss himself needs (Bristleback's stones, Skarn's crystals, Nyxaroth's lights) his own script sets (Curt).
- A creature's camp, a chest, a herb and a view (Ross's `spots.json`) keep a free round; Ross's ways stay free.
- Percy, AD's model of the same name takes the stand-in's place by itself as soon as it lies in `game/models/town/...`; the solids stay those of `kit.json`.

## Wanted from others

- Keith, `Plants`: leave out what stands inside a building. `python tools/places/overlap.py` names them; nearly all are in Hollow Heart (155).
- Keith, `Lamps.add`: a colour of one's own (`color`), for green, violet and blue lamps.
- Keith, `Solid`: a slope as a kind of its own would save some 2000 boxes.
