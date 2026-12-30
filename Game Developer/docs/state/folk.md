# The people, the quests, and all that is done in a hub

Owner: Dale. Code `game/src/folk/`, tables `game/data/npcs.json passers.json quests.json shops.json`. What others are handed, and the models, props and effects asked for: `docs/folk-ids.md`. Whoever wants something of a person asks `Folk`, of a quest `Quests`, of a stall `Trade`.

## The parts

| File | What it does |
| --- | --- |
| `folk.gd` | the door: who is near (`Folk.near`), who is there (`Folk.list`), speaking, marks over heads, where he has come (`Bus.zone area hub`), the prompt of E. **Easy to choose** (Robin, round 1): E from 4.6 m, a click from 6; whom he looks at, and above all whom the pointer is on, comes before chests, herbs and bodies; outside a fight E is for him even with a piece at his feet. `Folk.under`: wide round him (.6 m, more farther off), his name and his mark too; `Folk.rather`: a beast beside him takes the click only if the pointer is nearer its middle, or if there is a fight. Whom E would speak to looks up and turns to him |
| `person.gd` | one of them: his figure, his day (`way`: stand work sit walk child guard), turning to the hero, a line in passing. Whoever lives within 200 m is read beside the game (`Models.ahead`); a figure is made within 85 m once it is read, one a frame, and let go beyond 120 |
| `passer.gd` | a passer-by (`way` errand): his round, what he does at each place, two who walk and talk, home at dusk and out again in the morning. Who they are: `passers.json` |
| `streets.gd` | the ways of a town, found by themselves on a thread beside the game: what can be walked on, what there is to go to, each one's round and the ways between |
| `lent.gd` | every movement for every one of Percy's townspeople, and those put together out of two (walk and talk) |
| `carried.gd` | the yoke with two baskets, the broom |
| `speech.gd` | what is said and what may be chosen. Until the glass has the boards "quest" and "trainer" all of it is a talk |
| `quests.gd` | taken, counted, told, marks for the maps. Its head says every field of `quests.json` |
| `bounties.gd` | from level 20, without end, by rule: three to fell and a boss a day in every hub that has a board; in Aurenhal of the whole land at his level. An id is all of it: `b.<hub>.<place>.<turn>.<level>` |
| `trade.gd` | stalls, what a scribe lays out, buying back all that he sold until he leaves the town (`Bus.hub`). Prices are Norm's |
| `stones.gd` | waystones, the Homeward Charm (5 s, sleeps 10 min), rising at the nearest stone he knows (by himself after 8 s) |
| `mounts.gd` | the animal and its sounds (`<mount>_call _step _idle`, `mount_starwyrm_wing`; at a run `<mount>_run`, one for each round of the legs, so that it stays with the feet: Melvin, SD); how he goes on it is `Hero.ride`. Percy's paces: the feet hold still at walk 1.8, run_slow 5.4, run 8.64 (stag) or 10.8 m/s; it rears (`cast`) as it calls, and he leans with the whole `seat`. Figures brought in by Godot's own way are moved by the game's time (`advance`), and their loops are set here: the import does not know them; potions and elixirs are drunk in the saddle, for bread and water he gets down |
| `waits.gd` | **the mounts come to him** (20, 40, 60; +60, +100, +150 %: Roland, GD; none is bought, mine): 2.5 quiet seconds after the level a letter comes, with its quest (a row with `brings`, `waits`, `letter`) and the animal's call; it stands where the letter leads (`places`: `stag_rise lion_rise wyrm_hill`) under a shaft of light, wants nothing, or three Spiced Lamb, or five bits of its light; E held out for 2 s, and he sits on it. The Starwyrm no longer hangs on Zithrael, who drops the heart of the Zite the first time for certain. A letter comes once; whoever lets the quest go gets it from its giver. Beforehand: a new level's board 10, 5, 2 and 1 before (`Mounts.news`), the trainer's board (`Mounts.next`), and the quests `cr_moon` (18) and `cr_paws` (38). Z calls the fastest, or the one he chose in the spellbook (page Mounts) or with Winifred (`Mounts.pick`); a new one comes first again |
| `finds.gd` | what a quest asks him to pick up, chests on land and under water, herbs |
| `dawn.gd` | the top of the Dawn Stair: the three small crystals, the great one, and what falls out of it. `pet_name.gd`: the board that asks for its name |
| `glow.gd` | their light, and plain turned shapes for what has no model |

## How a quest goes

`Quests.take(id)` -> counted from `Bus.felled learned worn talents_changed mounted`, from where he stands, whom he speaks with, what he picks up -> `ready` -> `Quests.finish(id, pick)` with its ender. Told by `Bus.quest(id, "taken" "step" "ready" "done" "dropped")`.
It can be taken two levels before its own (or from `from`; a boss's from its own, `Quests.hard`), and is seen in grey five before that. A thing that falls by chance is never long in coming: each fall without it adds a fifth.
`xp` is a share of its level's own (all quests of a level together 0.25 to 0.75 of it, 0.46 in the middle), `coins` are kills of its level. The eight pieces of the Zite hang on each other in order, boss after boss; nothing else hangs on a boss but the end of the story and `cr_half`.
**Two rules, both checked by `folk.sh`:** no way onward (a quest that sends him to a land of higher level) has a boss behind it, however deep; and a hero who does each quest as it comes, the easiest first, and never goes to a boss, has two open at once at every level from 1 to 60. So each level from 8 on needs two plain quests that open there (`level` two above it), and whoever takes one away hears of it.
With the 62 plain quests of 2026-12-30 the levels' experience was shared out anew: all levels together 28.6 levels' worth instead of 26.7, no level below 60 changed by more than 0.28; levels 12, 29, 35, 43, 46 and 50 had none before and have 0.28 now; a boss's quest gives a fifth less experience than it did, and up to twice the coins. Coins of all quests together 650 kills' worth instead of 476. Played by `first_hour from=6`: a warrior was 7 after 20 minutes, a magician after 15, both with two goes at King Gloop between; the book was never empty.
**One trip to the Goblin Tors** (Ross's find 35): the spoons and the stones (Hettie) and the lanterns (Ellery) are all given on Millbrook's square to who comes with Odrin's word; Bergit's cutlass goes to Nils, who stands on the way there. "Lanterns Gone Dim" is not given before 7, the ducks from 6.
A thing to pick up has its own model (`props/quest/<id>`; all 23 that lie in the land have one), or another's that will do (`model` in its row, `size` times as large: also of its own), or a turned shape (`looks`). Its icon is seen only in the line of what he got: it is counted and never lies in his bag; `Quests.card` tells it for each task (`icon`), the page does not draw it yet. Where he may look at a lair without waking who lives there is a row in `places` (`snore_spot`, `palace_view`).
A new quest is a row in `quests.json`; a new person a row in `npcs.json`. Then `sh tools/folk.sh`.

**What he is to have in his bag** is a task `have` (`of` a material): counted from the bag as it is, and no longer when he sells it. With `"take": true` he hands it over at the end; without, it goes into the deed (`do`) of the same quest: `craft` (`Bus.crafted`; `what` names the piece, and no other counts) or `scroll` (`Bus.scrolled`), `by` whom the map shows him.

## A town is a place with things to do (Robin's additions, 2026-12-30; the people and what each sells: mine)

In each of the nine towns from Millbrook on there are a **smith**, a **tailor** and a **scribe**: `"craft"` in `npcs.json` and the deed `craft`. "Can you make me something?" opens Glenn's board `craft` (`{"who", "npc"}`); whoever has nothing for the hero's class (`Craft.list` empty) does not say it. Their trade stands first in their `words` ("Tailor, Robes and Remarks"). A stall shows nothing that his class can never use, and what he can use now on top. "I have something to sell" is said to everybody at every stall, also where nothing is laid out for his class. A scribe who is asked to read begins with what he gave himself (`with` of his quest), then what stays for certain, the mad ones last. Smiths sell arms and armour of the town's levels as before; tailors sell a magician's robes (`for`: a warrior is not offered them, but has his bags made there); scribes sell scrolls (`scrolls`: the sizes of the town; laid out is the largest he can use, six kinds, three strengths; the Clean one is never sold) and read one over what he wears, gloves first ("Read one of my scrolls for me").
**Elixirs** are with whoever sells potions: the strong ones of the town's size from Lanternroot on, and two or three odd ones each, not the same: Gillwater only at Stiltmere and Gull's Rest. All of it at Mirabel's in Aurenhal, but no Gillwater.
**Learning it**, at level 5 on Millbrook's square: *Made to Measure* (Bergit, warriors) and *Hold Still* (Tibby Loom, magicians): bring what gloves are made of and have them made; then *It Sparkles or It Sulks* (Quentin Blot): two scrolls, one that always takes and one that takes three times of five.

## The little dragon (Robin's additions, 6; the words and the times: mine)

A magician of 20 to 29 may ask Emrys what it is that hums, and hears when to come back (`Speech.HUM`). Three quests of Emrys' at 30, only for magicians: *gs_sparks* (twelve Sand Spirits), *gs_made* (3 Old Linen from the mummies, 3 Singing Sand, 3 Lapis Shells, handed over: about ten fells for each, all of it in the Golden Sands; the scales of wyverns it had before lay 2,200 m away and far under her), *gs_dawn* (three deeds `light`, one `dawn`).
On the Dawn Stair (`DawnScene`) the three small crystals can be struck while he has the last one; each is lit by any spell of its own school and says what it wants when it gets another; her staff's own bolts only tickle it, and it says that once. A crystal is no fight: each blow on it ends the fight it began with the next breath (`_struck`). When all three shine the great one glows faintly at once (`_warms`: a soft round light, sparks and a lamp, whole after 3.2 s, gone again as Stan's light begins). Whoever lit the last one has his back to it: 1.9 and 3.3 s after that a ring of light goes out from it over the floor and under his feet (`_calls`, `Glow.ring`), its sound comes from behind him (`dawn_calls` once Melvin, SD has made it; until then the frost's bell, deep), with the second one Dawnling's first word; the eye stays his own. When he has stood up there for 4.5 s without a fight, a spell or a board, the great one opens: `Fx.play("dawn_light")` (Stan) and `Voices.once("dawn_opens")` (Melvin, SD) begin in one moment; it opens at 4.0 s, the dragon falls at 26.7, its name is asked at 41, all is over at 46. The effect calls these times; should it not be there or be silent, `dawn.gd` has them itself half a second later.
**He never loses it and never gets two.** Nothing is given before it falls; then the spell (`Sheet.gain_skill("m_dragon")`) and the quest's last step come in one moment. If he goes, falls, dies, gives the quest back or opens another save before that, the crystal closes and begins anew when he stands there again; the small ones go on shining. Whoever has the spell and takes the quest again has it done at once. While it lasts nobody minds him (`Mobs.peace`).
The board that asks stands at the left edge, or at the right one if the little one is on the left itself: never over it. The name that stands in the field when he shuts the board is its name; Emrys changes it whenever he likes.
Where the crystals stand is asked of Chuck's place (`Places.where`, `Places.wake`, `Places.doze`); as long as it is not there, places of my own (`DawnScene.ELSE`), without anything to be seen.

## Chests

`spots.json` (Ross): `chest`, six a land, and `sunken`, sixteen in lakes and the sea. Each is full again on the third day after. The lid goes up, it stands open for 14 s and is gone. A weapon or a piece of armour springs out of it as out of a body (`Drops.lay`), so nothing is lost when the bags are full; with fewer than two free places a chest stays shut and says so.
**Sunken ones** (what is in them: mine) lie at the height of their row and are reached from 1.7 m, also from above, so not by who only swims over them. Bubbles rise from each while he is within 25 m of it along the water, not farther (Roland, GD). The lock is rusty and takes 2.5 s (a cast `lock` of my own, `Finds._turns`): whoever swims off or must go up begins anew. In it are the coins of 10 to 16 kills of that land, three and two of what one of his makers works with there (`Finds._works_with`: Norm's recipes; enough for gloves or shoes), and a piece that is rare at least: 26 in a hundred at 3 m, 40 at 10, 70 at 25 (`Finds.rare`).
From straight above the way down takes 0.1 s (3 m) to 8.0 s (25.8 m, the deepest): all sixteen can be had with the 12 s of one breath. Gillwater is for looking about and for those he has not seen from above.
Where he is under water a piece has nowhere to lie: it springs up and flies to him.

## The passers-by

Six in each town, ten on the plaza of Aurenhal and six in its market; two of them always together. They have a name of what they are, seen only within 7.5 m, three lines, no quest and no key: E and the prompt pass them by, a click gets a word.
**Nothing about their ways is written by hand.** `Streets.open` looks at the town as it lies in `world/places/<hub>.json` and `Solid` when the hero comes within 320 m (0.1 to 0.5 s on a thread, nothing of it in a frame): cells of 0.8 m, flooded from where the people stand, 0.42 m from every wall, no step over 0.6 m, no water, no flower bed, paved ground before grass. Whoever lays out a square anew has nothing to do here.
What there is to go to is known by the names of the models (`Streets.KINDS`: stall well bench cushions warm board gaze tend work door, and `person`, `stone`). A new model that somebody should go to: a word there. A row's `goes` names two to four kinds; each takes one near the middle that few others go to.
At night (20:00 to 21:24, each at his own time) whoever has not `stays` goes in at a door; from 5:36 they come out. When the hero is 260 m off, the town is let go, and begun anew when he comes back.
A seller with `"stall": true` in `npcs.json` stands behind the next free stall of his place (the market of Aurenhal).
Whoever is far beside the picture or behind the eye is moved only every fourth frame, and his limbs not at all (`Person.spares`; a test with an eye of its own puts it off).

## Trying it

| Command | What |
| --- | --- |
| `sh tools/folk.sh` | without the game, seconds: everybody and everything a quest names is there; a warrior and a magician do every quest of theirs in order (159 and 162) by events alone; the two rules above; bounties, stalls, saving; the first compass word of each "wait" points where it should; what is to be brought is had in the quest's own land, not far under him, in some ten fells |
| `sh tools/play.sh dawn C:/folder [pics=1]` | three minutes: the dragon's three quests, the crystals by the right spell and the wrong one, the scene broken off by going, by loading and by falling, then the whole of it, its name, one dragon after loading |
| `sh tools/play.sh sunken C:/folder [of=sunken_goldsands_1,...] [pics=1]` | a minute: three sunken chests (or those named): seen from above, dived to, with full bags, the lock, what was in them, a save, the third day; and how long the way down is |
| `sh tools/play.sh people C:/folder [cls=magician]` | the first six quests by the keys, one slime fought for real (the others felled by word), a save in the middle, trainer, stall, inn, bounty, waystone, charm, the three mounts and what is heard of them, falling, the nearest chest and herb |
| `sh tools/play.sh people C:/folder quests=sunblossom` | every quest of a land that is no boss's (or `quests=sb_ducks,sb_snore`), each by itself, by the keys: asked for, gone to, picked up, looked at, brought and told; whether its beasts live there is looked at, they fall by word. Pictures `<id>_a` the page, `_b` the place, `_c` the thanks. Some 20 s of play each: `T=900 MOST=880` |
| `sh tools/play.sh people C:/folder only=mounts` | half a minute: the three mounts alone, how they rear, run, leap and sound (`course=1` says each step) |
| `sh tools/play.sh people C:/folder only=waits` | two minutes: the three letters, the animals, the hand, the first ride back, the page of the mounts |
| `sh tools/play.sh people C:/folder only=fast` | seven minutes (`T=600 MOST=580`): the Starwyrm at 13.5 m/s over roads, up slopes, along the coast and into the water, into Aurenhal by all four gates: the land is there, he is never under it, the eye stays within 14 m. How the towns come in at 14 m/s: Keith's `towns` |
| `sh tools/play.sh people C:/folder see=aurenhal lvl=20 from=20` | a picture of a hub and of twenty of its people, and what a frame of them costs |
| `sh tools/play.sh people C:/folder looks_of=all` | three minutes: every one of `models/folk` alone in a field: beside the hero, talking, working (or names with commas instead of `all`) |
| `sh tools/play.sh people C:/folder passers=all` | ten minutes (`T=900 MOST=880` before it; or `passers=saffra`): the passers-by of every town by day and by night: their ways are found, everybody gets about, nobody in a wall or in water or stuck, half at home at night, and what a frame of the people costs (under 0.6 ms). `near=1`: each of them from close by |
| `sh tools/play.sh people C:/folder squares=all` | two minutes: a sheet of the squares without the glass, each from where most people are seen (`hour=22`); `squares=millbrook one=by_millbrook_4 until=sweep`: one of them alone, fifteen moments |
| `sh tools/play.sh people C:/folder moves_of=villager_m_2` | every movement there is, two moments of each |
| `sh tools/play.sh people C:/folder comes=millbrook` | he rides in from 240 m and each frame of Folk is timed: nothing may hitch |
| `sh tools/play.sh people C:/folder rises=all` | he falls in every hub (or one: `rises=saffra`) and rises: what he sees then; and the sailor, the chest and the herbs by the first road |
| `play="hub hearthglade; hub maela; quest sb_drops ready; snap a"` | in `tools/run.sh`: he stands in a hub, or before somebody; a quest taken (with all before it done), made ready, done, or one step on |

## The people's movements

`idle walk talk talk2 work tend sit stir sweep cheer`: a figure of its own (`models/folk/`) uses those it has, takes the rest from `hero/hero_m`, then from `people.glb`; what nobody has is replaced by `Person.ELSE`. One who speaks takes `talk` or `talk2`; one whose quest is done cheers once. The starter's people in other clothes speak with their hands as before.
Percy's townspeople come by Godot's own import: his first sixteen have five movements, the later ones fifteen, the hero ninety-five, all on the same bones and the same rest. `Lent` gives everybody all of them, with the hips at his own height, and `sweep stir cheer talk2 carry wave interact pickup channel_loop` of the hero's; `Lent.MIX` puts new ones together: the legs of one, the arms of another, the head turned. The feet hold still on the ground at any pace (`Lent.pace`).
Colours: `tint` of the person, else `dyes` in `npcs.json` (Percy's four). Children are built as tall as grown people: every child needs its `tall` (.56 to .74).
A person on a deck: `y` in `world/places/<hub>.json` is the height over the sea.

## What stands in for something

Clothes of the starter's people (`npcs.json`, `stand_ins`) until `models/folk/<id>.glb`; its deer until `models/mounts/<id>.glb` (a node `seat`); turned shapes until `models/props/quest/<thing>.glb`, `props/chest props/herb_1..3 props/waystone` (a node `core` that turns).

## Small rules worth knowing

- **At a lair** (its round and 40 m more) he rises outside it: on the nearest of the last 24 quiet places he walked over himself (`Stones._calm`: dry, firm, 12 m clear of every lair, nobody within 20 m, then and now). `Folk.rises().near` names the lair; the board of the fallen then has two buttons, and by itself he rises at the lair. No quiet place left: the town.
- Else he rises at the nearest hub he has **been in** (`Stones.been`); to travel by a stone he must have touched it (`Stones.known`).
- `Stones.stand(hub)`: where he stands on coming to a stone and which way he looks: the town before him, the stone beside him, nothing behind him where the eye is.
- A key in a quest's words is written `(<bag>)` and said with the key it lies on, "(B)" (`Quests.keyed`; the names are those of `Ui.KEYS` and `Hands.KEYS`).
- A quest marks on the map only the areas where its mobs are no stronger than the quest.
- Nothing to pick up stands in a bush (`Finds._good`); a chest or herb of the land steps aside. More of them beside a road: `npcs.json`, `wayside`.
