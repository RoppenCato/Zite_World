# The people, the quests, and all that is done in a hub

Owner: Dale. Code `game/src/folk/`, tables `game/data/npcs.json quests.json shops.json`. What others are handed, and the models, props and effects asked for: `docs/folk-ids.md`. Whoever wants something of a person asks `Folk`, of a quest `Quests`, of a stall `Trade`.

## The parts

| File | What it does |
| --- | --- |
| `folk.gd` | the door: who is near (`Folk.near`), who is there (`Folk.list`), speaking, marks over heads, where he has come (`Bus.zone area hub`), the prompt of E |
| `person.gd` | one of them: his figure, his day (`way`: stand work sit walk child guard), turning to the hero, a line in passing. A figure is made within 85 m, one a frame, and let go beyond 120 |
| `speech.gd` | what is said and what may be chosen. Until the glass has the boards "quest" and "trainer" all of it is a talk |
| `quests.gd` | taken, counted, told, marks for the maps. Its head says every field of `quests.json` |
| `bounties.gd` | from level 20, without end, by rule: three to fell and a boss a day in every hub that has a board; in Aurenhal of the whole land at his level. An id is all of it: `b.<hub>.<place>.<turn>.<level>` |
| `trade.gd` | stalls, buying back the last eight, the stables. Prices are Norm's |
| `stones.gd` | waystones, the Homeward Charm (5 s, sleeps 10 min), rising at the nearest stone he knows (by himself after 8 s) |
| `mounts.gd` | the animal and its sounds (`<mount>_call _step _idle`, `mount_starwyrm_wing`: Melvin, SD); how he goes on it is `Hero.ride` |
| `finds.gd` | what a quest asks him to pick up, chests, herbs |
| `glow.gd` | their light, and plain turned shapes for what has no model |

## How a quest goes

`Quests.take(id)` -> counted from `Bus.felled learned worn talents_changed mounted`, from where he stands, whom he speaks with, what he picks up -> `ready` -> `Quests.finish(id, pick)` with its ender. Told by `Bus.quest(id, "taken" "step" "ready" "done" "dropped")`.
It can be taken two levels before its own (or from `from`), and is seen in grey five before that. A thing that falls by chance is never long in coming: each fall without it adds a fifth.
`xp` is a share of its level's own (all quests of a level together 0.42 to 0.5 of it), `coins` are kills of its level. The eight pieces of the Zite hang on each other in order.
A new quest is a row in `quests.json`; a new person a row in `npcs.json`. Then `sh tools/folk.sh`.

## Trying it

| Command | What |
| --- | --- |
| `sh tools/folk.sh` | without the game, seconds: everybody and everything a quest names is there; a warrior and a magician do all 89 in order by events alone; bounties, stalls, saving |
| `sh tools/play.sh people C:/folder [cls=magician]` | the first six quests by the keys, one slime fought for real (the others felled by word), a save in the middle, trainer, stall, inn, bounty, waystone, charm, the three mounts and what is heard of them, falling, the nearest chest and herb |
| `sh tools/play.sh people C:/folder see=aurenhal lvl=20 from=20` | a picture of a hub and of twenty of its people, and what a frame of them costs |
| `play="hub hearthglade; hub maela; quest sb_drops ready; snap a"` | in `tools/run.sh`: he stands in a hub, or before somebody; a quest taken (with all before it done), made ready, done, or one step on |

## What stands in for something

Clothes of the starter's people (`npcs.json`, `stand_ins`) until `models/folk/<id>.glb`; its deer until `models/mounts/<id>.glb` (a node `seat`); turned shapes until `models/quest/<thing>.glb`, `props/chest props/herb_1..3 props/waystone` (a node `core` that turns).
