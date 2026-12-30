# The people, the quests, and all that is done in a hub

Owner: Dale. Code `game/src/folk/`, tables `game/data/npcs.json quests.json shops.json`. What others are handed, and the models, props and effects asked for: `docs/folk-ids.md`. Whoever wants something of a person asks `Folk`, of a quest `Quests`, of a stall `Trade`.

## The parts

| File | What it does |
| --- | --- |
| `folk.gd` | the door: who is near (`Folk.near`), who is there (`Folk.list`), speaking, marks over heads, where he has come (`Bus.zone area hub`), the prompt of E |
| `person.gd` | one of them: his figure, his day (`way`: stand work sit walk child guard), turning to the hero, a line in passing. Whoever lives within 200 m is read beside the game (`Models.ahead`); a figure is made within 85 m once it is read, one a frame, and let go beyond 120 |
| `speech.gd` | what is said and what may be chosen. Until the glass has the boards "quest" and "trainer" all of it is a talk |
| `quests.gd` | taken, counted, told, marks for the maps. Its head says every field of `quests.json` |
| `bounties.gd` | from level 20, without end, by rule: three to fell and a boss a day in every hub that has a board; in Aurenhal of the whole land at his level. An id is all of it: `b.<hub>.<place>.<turn>.<level>` |
| `trade.gd` | stalls, buying back the last eight, the stables. Prices are Norm's |
| `stones.gd` | waystones, the Homeward Charm (5 s, sleeps 10 min), rising at the nearest stone he knows (by himself after 8 s) |
| `mounts.gd` | the animal and its sounds (`<mount>_call _step _idle`, `mount_starwyrm_wing`: Melvin, SD); how he goes on it is `Hero.ride`. Percy's paces: the feet hold still at walk 1.8, run_slow 5.4, run 8.64 (stag) or 10.8 m/s; it rears (`cast`) as it calls, and he leans with the whole `seat`. Figures brought in by Godot's own way are moved by the game's time (`advance`), and their loops are set here: the import does not know them |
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
| `sh tools/play.sh people C:/folder only=mounts` | half a minute: the three mounts alone, how they rear, run, leap and sound (`course=1` says each step) |
| `sh tools/play.sh people C:/folder see=aurenhal lvl=20 from=20` | a picture of a hub and of twenty of its people, and what a frame of them costs |
| `sh tools/play.sh people C:/folder looks_of=all` | three minutes: every one of `models/folk` alone in a field: beside the hero, talking, working (or names with commas instead of `all`) |
| `sh tools/play.sh people C:/folder comes=millbrook` | he rides in from 240 m and each frame of Folk is timed: nothing may hitch |
| `sh tools/play.sh people C:/folder rises=all` | he falls in every hub (or one: `rises=saffra`) and rises: what he sees then; and the sailor, the chest and the herbs by the first road |
| `play="hub hearthglade; hub maela; quest sb_drops ready; snap a"` | in `tools/run.sh`: he stands in a hub, or before somebody; a quest taken (with all before it done), made ready, done, or one step on |

## The people's movements

`idle walk talk talk2 work tend sit stir sweep cheer`: a figure of its own (`models/folk/`) uses those it has, takes the rest from `hero/hero_m`, then from `people.glb`; what nobody has is replaced by `Person.ELSE`. One who speaks takes `talk` or `talk2`; one whose quest is done cheers once. The starter's people in other clothes speak with their hands as before.
Percy's townspeople come by Godot's own import: his first sixteen have five movements, the later ones fifteen on the same bones, and the sixteen borrow the rest from `Person.LENDER`. No `sweep stir cheer` among them yet: `work` stands in, and who is glad does `greet`.
Colours: `tint` of the person, else `dyes` in `npcs.json` (Percy's four). Children are built as tall as grown people: every child needs its `tall` (.56 to .74).
A person on a deck: `y` in `world/places/<hub>.json` is the height over the sea.

## What stands in for something

Clothes of the starter's people (`npcs.json`, `stand_ins`) until `models/folk/<id>.glb`; its deer until `models/mounts/<id>.glb` (a node `seat`); turned shapes until `models/quest/<thing>.glb`, `props/chest props/herb_1..3 props/waystone` (a node `core` that turns).

## Small rules worth knowing

- He rises at the nearest hub he has **been in** (`Stones.been`); to travel by a stone he must have touched it (`Stones.known`).
- `Stones.stand(hub)`: where he stands on coming to a stone and which way he looks: the town before him, the stone beside him, nothing behind him where the eye is.
- A key in a quest's words is written `(<bag>)` and said with the key it lies on, "(B)" (`Quests.keyed`; the names are those of `Ui.KEYS` and `Hands.KEYS`).
- A quest marks on the map only the areas where its mobs are no stronger than the quest.
- Nothing to pick up stands in a bush (`Finds._good`); a chest or herb of the land steps aside. More of them beside a road: `npcs.json`, `wayside`.
