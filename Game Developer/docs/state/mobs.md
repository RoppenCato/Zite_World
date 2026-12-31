# The mobs and the bosses

Owner: Curt. Code `game/src/mobs/`, tables `game/data/minds.json` (how each looks, thinks and what its special does), `spawns.json` (how many and which groups in each area). Health, blows, how often and how hard: Norm's `mobs.json`, `bosses.json`. Where: `zones.json` and Ross's `world/land/spots.json`, `roads.json`.

| File | What |
| --- | --- |
| `mobs.gd` | the door: `Mobs.list spawn(id, at, level, rank) clear() kind(id) corpse(at, r) take(m)`; who thinks in which frame; what lies on whom; `hurt lay throw_him` for whoever strikes him |
| `mob.gd` | one of them: feet, turning, flinch, wind-up and blow, falling, lying, melting |
| `minds.gd` | what it means to do, by its way (`melee caster archer charger ambusher healer post`): calm, notice, call the pack, stand off, strike, step back, give up beyond 45 m or when he cannot be reached, home and whole |
| `mob_move.gd mob_moves.gd` | a special under way, and the 24 kinds of them (`rush leap line volley cone circle ring bomb shot cast follow whirl blink fade beam combo drain latch heal song own` ...); the fields of each stand over it |
| `lies.gd` | what lies on the ground or rolls over it: pools, webs, fire, waves, whirlpools |
| `camps.gd` | who stands where, coming back, elites, rare ones, the lairs |
| `mob_fig.gd stand_ins.gd` | the figure: `models/mobs/<id>.glb`, `models/bosses/<id>.glb`; until it is there a shape in the right size and colour. What it can be told stands over it: `tell meets breathes through holds` |
| `data/mob_figures.json` | how tall each model stands and at what speed its feet hold still; written by `python tools/mob_figures.py` after every drop, never by hand |
| `boss.gd bosses/<id>.gd` | what all bosses have in common; each one's own moves and acts |
| `trial.gd` | for tests and pictures: `mob boss area`, and `step`: where a careful man would go |

## How it is

- **Told first.** Every special goes `MobMove.mark(shape)` (red on the ground, `Fx.mark`) or `cast(secs)` (a bar that can be broken), 0.8 to 2.2 s, then the blow in the same shape. What is hit is asked of `MobMove.in_circle in_ring in_cone in_line`: he is out as soon as his feet are.
- **Far away nobody is there.** A figure within 150 m, asleep unless he is near, gone beyond `Mobs.FAR`. At most 40 awake.
- **Blow and harm in one moment.** `when` in `minds.json` is the second of each movement at which it happens, from Percy, AD's notes ([from, to] for what is held); every tell, swing, leap and cast is timed by it. Unsaid: .45 of its length, which is where Percy, AD puts it now. `of` is how long the movement was when the moment was noted: one of another length was made anew and falls at .45 too. A movement called like the special is taken by itself; `anim` names another; a rush with `strikes` is one movement for warning and blow.
- **Feet hold still**: walk, trot or run, whichever has to be hurried least, at the pace it goes. The paces of walk and run are his (`models/mobs/paces.json`), the others measured. A slime moves only while its own hop is in the air.
- **Nothing hitches**: from 260 m on the models and the voices of an area and of a lair (with its helpers, `ahead` in `minds.json`) are read beside the game (`Models.ahead`), its places are looked for in slices of 0.7 ms, and one creature is made in a frame, when its model is there.
- **What they cost**: calm ones over 60 m live every tenth frame, over 90 m they stand; at most six rays and feelers a frame for all; minds think ten to twenty times a second, in a crowd less; the ten nearest figures move in every picture, the rest in every second or third.
- **Who has a figure of his own wears it** (`Mobs.kind`: `like` gives a rare one its cousin's mind, not its skin); `looks` and `mobs` say it when one does not.
- **From behind a stone** (Ross's find 27): once struck, each comes round it in 2 to 3.6 s. Tab always chose it. A click did not where only its flank showed: that is mended (`Does.under`), and is likely what he met. That a slime stood there for 43 s and did not come was not found again.
- **What lies on a body can be taken from the frame it falls** (Robin, 2026-12-30: "It should be able to loot instantly"). The pointer meets the body itself, limb by limb, standing yet, falling, in the air or lying (`Mobs.lies_under`, `MobFig.limbs_now`), either button, from 9 m as with a piece of gear, farther off he is told so; E takes from 4.5 m of its edge, as far as a blow throws one. Before, a click took the ground *behind* the pointer: as long as the body stood or fell that lay metres further off, and nothing came of it until it lay flat. Its light is on it at once, not after 0.9 s. If a living one is under the pointer too, whoever is nearer to the eye is meant. What springs out keeps its moment (`Drops`). Test: `loot_now`.
- **Coming back** after 60 to 100 s, never within 25 m of him, never before his eyes nearer than 85 m. Elites 4.5 % of the single ones from level 5. A rare one: the dice every 4 to 9 minutes he is about, 4 in 10, stays 15 minutes.
- **Beside the roads** between the areas somebody stands every 45 to 75 m, 15 to 24 m off, of the kind that lives nearest (`wayside` in `spawns.json`), so that no way is empty. Where a road leads through an area and nobody of it stands within 28 m for some 60 m, one of its own stands by the way, alone, 14 to 24 m off (Ross's find B11). So the longest lonely stretch outside the Crownlands is 119 m, 22 s on foot (`camps lonely=1`); the Crownlands have no beasts at all, up to 426 m from Millbrook to the city. In areas under level 8 the roads stay as they were, and the near side has only single ones.
- **Two who quarrel** (`quarrel` in `spawns.json`: two kinds with their levels, and a place; `Camps._two`, `Minds._quarrels`, Ross): a boar and a wolf of 4 about a basket by the road to Millbrook, 19 m off it. By turns one snaps or threatens and the other gives way a step; no harm to each other; when he comes near only one turns on him, and the one left behind lives on as any other. Test: `quarrel`.
- **They wait their turn to aim** (`Minds.may_aim`, Roland, GD after Ross's find B8): at most two of a kind aim at him at once, bolts too, and only one of them with a red shape. Five archers about him: one fan of three lines at a time, each gets his turn (`mobs many=5`).
- **Who shoots stands apart**: `apart` in `spawns.json` is the least way from one group to the next (24 m on Hunter's Rise, 20 m in the Sunken Graves, 13 m elsewhere), so that one can be had alone; pairs are the fewer there.
- **The first boars come one at a time** (Roland, GD after Ross's find 37): `"one": true` on an area in `spawns.json` (Bramble Run only). Who lives there leaves him alone while another is at him and 8 s after (`Minds.BREATH`), none charges while another is on him, and there are no pairs. Whom he strikes himself comes all the same.
- **Bristle Hollow** (find 34): 16 places instead of 18, 25 m from one to the next, wolves mostly single, one pair left on the far side.
- **Measured with Ross's own player** (`first_camps`: a whole errand, in what he wears for real, three small potions at 2 to 4, two at 6; how many of 20 errands felled him, before and now): first boars (7 of them) magician of 2: 12, 0; of 3: 12, 0; of 4: 0, 0; warrior of 2: now 0. Bristle Hollow (10 beasts) magician of 6: 6, 0 (1 of 20 with blows at .60); warrior of 6: 20, 4. By `feet_swing` .64 for wild boar and meadow wolf, `feet_hp` .95 for the wolf. It is a steep edge for the warrior: .60 fells him in none, .72 in 17, for this player walks to the next beast before the fight is over and never sits down.
- **The Scarab Dunes** (Roland, GD after Norm's hunt at 24): mostly pairs, a few alone; three together only 45 m off the road and where he sees them from nearly every side (`off`, `open` on a group in `spawns.json`; elsewhere another group of the area stands there). One beetle rolls at a time (`alone` on a special), and its second pass is told 0.85 s, it was 0.7. Measured with Norm's own player (`camp_falls`), falls in kills, before and now: pyromancer 9 in 97, 0 in 386; cryomancer 6 in 99, 0 in 140; stormweaver 4 in 97, 0 in 128; warlord 0 in 179, 0 in 162. The berserker (0 in 207) and the guardian (0 in 204) were measured one step earlier. Norm's 13 falls of the warlord in 252 were not found again: 1 in 357 in his own test, on the old company.
- **Into the water** (Roland, GD after Ross's find C1; `Mob.wades kept too_deep`, `Minds._at_the_edge above`): who neither `swims` nor flies (`hover`) goes no deeper than its chest (`CHEST`, .55 of its height), also in a rush, a leap or out of the ground beside him. It stands at the edge with its eyes on him, 5 s (`AT_THE_EDGE`; half of it when he has dived), then it goes home and is whole. In reach of it at the edge he is struck. Who shoots or casts goes on while it reaches and sees him. Whoever strikes it from out there gets a stone (mine). Who swims is not noticed by those who could not come to him, who has dived by nobody (mine).
- **When he has dived** (`Hero.it.under`) nobody begins a blow, a cast or a special; who swims or flies keeps above him, and goes home after 9 s. A boss waits, keeps what he has lost, does not change his act, and after 10 s (`Boss.UNDER`; what he was up counts against it) turns back and mends (Roland, GD). No lair has water in which one can dive, none within 20 m of any (2026-12-30): tried in the open sea.
- **A wall between them** (find C4): one who shoots and does not see him looks at 36 places up to 11 m round it, three a thought, for one from which it would, and goes there (`Minds._seeks`); all the while it is lost to him, and after 9 s it goes home. One who strikes from near and has come no nearer for a second behind a wall is lost too (`_no_nearer`; it ran to and fro for ever as well), home after 12 to 13 s. At twelve places of Castle Rime: 4 times they come, in at most 2.6 s, 8 times they go home; the way round is 24 to 107 m there. Nobody finds a long way round. Test: `gives_up`.
- **The ways in** (`mouths` in `spawns.json`, `Camps._mouth`; finds C2, C3): within `r` of a place at most so many single ones of one kind, well apart, of levels of their own; whoever stood there besides stands at the far end now, alone.
  - Sunken Graves, first 80 m of the road: four Drowned Dead of 34, 39 m apart; there were an archer more, two archers alone and a pair. One of 33 who runs in 90 m past everybody and then turns round, 12 times each, falls before and now: berserker 1, 0; pyromancer 10, 0; cryomancer 9, 0; at him at once 3 or 4, now one, once two. Further in at 35: 0 in 91 kills.
  - The Necropolis by the first tombs, where the tablets lie: four mummies of 27 and 28, 30 m and more apart (Roland, GD asked for two; mine: with two he soon had felled both and went on to the three of 29 at the rim: 14 falls in 80 fights, 10 of them with three at him); priests and those three are at the far end. Norm's player of 28 there (`at=1088,-172,40`): 142 fights with those of 27 and 28, 0 falls. In all, falls before and now: berserker 5 in 40 fights, 2 in 60; pyromancer 12 in 40, 4 in 60; guardian and cryomancer now 0 in 60; what still fells him are the pairs of 29 and 30 further in.
- **A rare one has ground of its own** (`Camps.OWN`, 16 m from everybody else) and roams 6 m: before, it stood 3 m beside some beast, and a fight with that one drew it in. Khepri-Gold takes no notice of him until he is quite near (`shy` in `minds.json`; only she).
- **Whoever burns wakes**: harm over time wakes a sleeping mob too. Before, one to whom Cinderbrand leapt stood there calmly and burned.
- **Nobody stands in a trunk**: a body wider than a metre keeps 0.8 of its own width from what is solid, and one that rushes into a stone is dazed by it though he strikes it off the middle.
- **A blow lights** a small one white; one over 3 m and every boss only round the edge, at most four times a second.
- **Never in a hub**, nor within 26 m of one, nor within 11 m of a road.
- **A boss** begins when he comes within 0.85 of its lair's radius or strikes it, is angry after 5 minutes (a third harder every 20 s), back 10 minutes after falling.
- **The edge of a lair** (Roland, GD; `lair_edge.gd`, `boss.gd`): while he fights, a thin broken line lies on the ground 20 m outside the lair (`LETS_GO`), hardly seen from far, plain within 16 m of it, painted on grass and stones as the red shapes are. Over it: "King Gloop will not leave the lair", four seconds of grace (`GRACE`), then "King Gloop turns back, and mends": he walks home, his bar fills over five seconds (`MENDS`), nothing reaches him and he fights nobody until he is there and whole. A tree in his way he goes straight through. If the hero has fallen or is over 90 m off, he is home and whole at once, as before. The boss's bar and his music stay until he is home.
- **Why a hero came over the edge**: not thrown (the farthest throw is Old Bristleback's rush, 7 m, and the line is 20 m from the floor), but drawn: he stepped back from a blow, the boss came after him, and so on, until both were outside. Now a boss's own feet carry him 8 m beyond his floor and no farther (`STAYS`); his leaps and rushes may.
- **For one who has feet**: `feet_hp feet_swing feet_told` in `minds.json` are what is left of the health, the plain blows and the told ones in Norm's `bosses.json`. His sums let the hero strike all the time; one who walks out of what he is told strikes less. Found with `bosses how=real hand=0.8`; change these, not his.
- **He waits**: until somebody comes a boss holds the first pose of his `enter` (Sekhar a ruin, Ankhamet a coffin); Gorrok sits on his throne and leaps down. Entrance and death last as long as the model's own.
- Helpers of a boss (`owner_`) leave nothing and go with him.

## The first five bosses, for the hero as he really comes

Roland, GD, 2026-12-30, after Ross's eleven first hours: nobody has a full suit and three potions there. Fought by Ross's own player (`first_bosses`: he heeds 85 of 100 warnings, a key in a third of a second, the helpers first) in what Ross's heroes wore: a weapon of the tier, three or four pieces of it, the rest plain ones of the tier before; two potions; the points and skills of the level. 347 and 353 health for him at 6 and 7, 261 and 268 for her. The aim, for seven of ten warnings: three of five at the boss's level, about one of five a level under, nearly always two over, 60 to 90 s.

| Boss | Level | Warrior: at it, one under, two over | mean time | Magician: at it, one under, two over | mean time |
| --- | --- | --- | --- | --- | --- |
| `king_gloop` | 6 | 5 of 8, 5 of 5, 5 of 5 | 94 s | 7 of 8, 4 of 5, 5 of 5 | 74 s |
| `old_bristleback` | 7 | 8 of 8, 3 of 5, 5 of 5 | 92 s | 8 of 8, 1 of 5, 5 of 5 | 62 s |
| `queen_honeymaw` | 7 | 4 of 8, 2 of 5, 5 of 5 | 79 s | 7 of 8, 5 of 5, 5 of 5 | 46 s |
| `vexweave` | 13 | 7 of 8, 3 of 5, 5 of 5 | 82 s | 4 of 8, 2 of 5, 5 of 5 | 91 s |
| `elderbark` | 15 | 8 of 8, 3 of 5, 5 of 5 | 89 s | 7 of 8, 1 of 5, 5 of 5 | 91 s |

Before, the same player: King Gloop 1 of 6 and 2 of 5, Old Bristleback 0 of 10 at 6 and 1 of 4 at 7, Queen Honeymaw 0 of 4 (Ross's hours). Not on the aim: one level under, King Gloop and (for her) Queen Honeymaw are still easy, for a level brings him 0 to 16 % more health and no more. "Two over" of Old Bristleback, Vexweave and Elderbark was fought on numbers a twentieth gentler. The heaviest single blow is 0.05 to 0.22 of the health; plain blows do 17 to 42 % of the harm, the told ones and the helpers the rest. Turned in `minds.json` (`feet_*`), and with them Bristleback's `root_up`, the honey (`queen_honeymaw.gd`) and her poison.

## Who wins, at seven of ten warnings

Measured on 2026-12-30 after his harm was halved, with the dodge every three seconds (Norm; `bosses how=real n=4 hand=0.7`): of the boss's level, three potions, the talent points of his level in the main tree (berserker, pyromancer); he walks out of seven of ten things he is told and dodges what comes too soon. Two players:
- **knows it** (`gear=uncommon`): all things uncommon and of his tier, his skills in the order his tree is played.
- **new to it** (`gear=real`): what he really has on who comes there by playing, a key in a third of a second, whatever is ready.

Tries won, the mean time, what it cost of his health (over 1 he drank and healed). The aim (Roland, GD): two to four minutes, beaten in two or three tries, not at the first.

| Boss | Level | Warrior, knows it | Magician, knows it | Warrior, new to it | Magician, new to it | what hurts him; her |
| --- | --- | --- | --- | --- | --- | --- |
| `king_gloop` | 6 | 8 of 8, 107 s, 0.82 | 6 of 8, 149 s, 1.14 | 9 of 16, 151 s, 1.26 | 5 of 8, 148 s, 1.45 | plain blows, jump; jump, plain blows |
| `old_bristleback` | 7 | 8 of 8, 111 s, 0.70 | 4 of 4, 116 s, 0.99 | 6 of 8, 165 s, 1.14 | 9 of 16, 112 s, 1.16 | long_rush, plain blows; long_rush, plain blows |
| `queen_honeymaw` | 7 | 4 of 4, 105 s, 0.82 | 8 of 8, 177 s, 1.32 | 10 of 12, 167 s, 1.47 | 7 of 12, 161 s, 1.52 | plain blows, great_sting; plain blows, great_sting |
| `vexweave` | 13 | 4 of 4, 116 s, 0.94 | 4 of 4, 122 s, 0.90 | 9 of 12, 154 s, 1.33 | 5 of 16, 171 s, 1.74 | plain blows, web_lines; plain blows, web_lines |
| `elderbark` | 15 | 8 of 8, 132 s, 1.00 | 4 of 4, 77 s, 0.67 | 7 of 20, 196 s, 1.70 | 4 of 8, 150 s, 1.61 | blue_fire, root_rings; blue_fire, plain blows |
| `gorrok` | 20 | 8 of 8, 127 s, 0.87 | 4 of 4, 128 s, 0.33 | 4 of 16, 180 s, 1.58 | 4 of 16, 218 s, 1.30 | king_slam, throw_rock; throw_rock, king_slam |
| `skarn` | 22 | 4 of 4, 156 s, 1.45 | 4 of 4, 272 s, 1.09 | 3 of 4, 255 s, 2.16 | 2 of 4, 300 s, 2.09 | beams, plain blows; beams, colossal_stomp |
| `vyrathax` | 23 | 8 of 8, 143 s, 1.34 | 7 of 8, 221 s, 1.38 | 3 of 4, 216 s, 2.25 | 1 of 4, 289 s, 2.02 | dive, plain blows; lightning_rings, dive |
| `sekhar` | 28 | 4 of 4, 133 s, 1.23 | 4 of 4, 163 s, 1.14 | 2 of 4, 189 s, 1.98 | 2 of 4, 257 s, 1.73 | plain blows, burrow; burrow, poison |
| `ankhamet` | 31 | 3 of 4, 164 s, 1.53 | 4 of 4, 145 s, 0.46 | 2 of 4, 240 s, 2.35 | 2 of 4, 221 s, 1.56 | sun_beams, plain blows; sun_beams, royal_curse |
| `mother_murkroot` | 37 | 4 of 4, 184 s, 1.58 | 4 of 4, 122 s, 0.80 | 2 of 4, 263 s, 2.45 | 3 of 4, 315 s, 1.96 | bog_pools, bolt; bog_pools, bolt |
| `mawgrim` | 39 | 3 of 4, 177 s, 1.87 | 4 of 4, 168 s, 1.08 | 3 of 4, 236 s, 2.46 | 4 of 4, 275 s, 1.40 | head_slam, plain blows; head_slam, plain blows |
| `hrimgar` | 45 | 3 of 4, 178 s, 1.95 | 4 of 4, 196 s, 0.84 | 3 of 4, 277 s, 3.23 | 0 of 4, 255 s, 2.56 | avalanche, axe_throw; avalanche, ring_slam |
| `isolde` | 47 | 4 of 4, 238 s, 2.10 | 4 of 4, 141 s, 0.83 | 0 of 4, 268 s, 2.76 | 3 of 4, 239 s, 1.68 | frost_lances, bolt; frost_lances, ice_floor |
| `dreadmoor` | 52 | 4 of 4, 169 s, 1.61 | 4 of 4, 167 s, 1.29 | 2 of 4, 314 s, 3.66 | 0 of 4, 205 s, 2.30 | plain blows, cannon_rows; cannon_rows, pistol |
| `thalassor` | 54 | 4 of 4, 172 s, 1.70 | 4 of 4, 191 s, 2.12 | 4 of 4, 300 s, 2.73 | 0 of 4, 275 s, 2.71 | sea_breath, tidal_wave; sea_breath, bolt |
| `morvane` | 57 | 4 of 4, 225 s, 2.45 | 4 of 4, 201 s, 1.52 | 2 of 4, 310 s, 3.60 | 4 of 4, 253 s, 1.28 | fire_turn, bolt; fire_turn, bolt |
| `nyxaroth` | 59 | 3 of 4, 215 s, 2.42 | 3 of 4, 242 s, 1.18 | 3 of 4, 302 s, 3.05 | 4 of 4, 291 s, 1.56 | breath_lanes, tail_sweep; breath_lanes, plain blows |
| `zithrael` | 60 | 8 of 8, 248 s, 2.32 | 4 of 4, 318 s, 1.17 | 0 of 8, 290 s, 3.62 | 0 of 8, 250 s, 2.32 | great_cleave, plain blows; plain blows, great_cleave |

Four tries are few: a row of 2 of 4 may be 1 or 3 the next time. "Magician, knows it" of the twelve from Skarn to Nyxaroth (and Vyrathax's warrior) is from the evening of 2026-12-31, with her weaker sparks (Curt). The seven rows with eight tries and more were measured anew on 2026-12-31, on the numbers of the next chapter.

**With Robin's new talents** (2026-12-31, on Norm's balance; four tries each, broken off half way, so the table above is still the one of before). No boss was changed. The player of the computer plays the new skills and takes the new trees (`tests/plays.gd`).

- Warrior, the nine up to Sekhar: 19 % shorter to 11 % longer for one who knows them, 15 % shorter to 1 % longer for a newcomer. Wins as before.
- Magician who knows them: the first five are quicker, King Gloop 118 s (was 149), Old Bristleback 96 (116), Honeymaw 127 (177), Vexweave 78 (122), Elderbark 63 (77). It is Quick Spark, Robin's own five points of 0.1 s: without it she is within 13 % of before. Gorrok to Mawgrim: 12 % shorter to 8 % longer. Zithrael 4 of 4 in 321 s (318).
- Magician, new to them: the first six within 14 % of before. Skarn, Ankhamet, Hrimgar and Dreadmoor 22 to 29 % longer. Fewer wins at two: Mawgrim 0 of 4 (was 4 of 4), Skarn 0 of 4 (2 of 4). Look there first if she falls too often. From Isolde on she still had the test's poorer points of the second tree.
- Ordinary mobs, fifteen fights an area: he 8.6 to 15.1 s and 27 to 38 % of his health a fight at 5, 6, 25 and 26; she 13.6 s and 19 % at 5, 9.8 s and 37 % at 6. Nobody fell.
- Not measured: the warrior from Ankhamet on, and Hrimgar to Nyxaroth for a magician who knows them.

From level 20 on every boss has more health by its level and strikes 1.1 times as hard: `boss_more` in `curves.json`, with a number of its own for nine of them, over the row and the `feet_` numbers. It grows angry after 480 s, below level 20 after 420, the King after 600.

The tables of before (his whole harm, without the dodge) are in the history of this file: 33 to 239 s.

## Why newcomers fell, and what was mended (Norm, 2026-12-31)

Roland, GD wanted a newcomer to beat the first four bosses about 6 to 8 times of 16 (magician) and 10 to 12 (warrior), Elderbark, Gorrok and Zithrael 1 to 2 times of 8. The test says now why one falls: how often each thing met him and how much it took, how long the boss was at him, how long she had no mana, how much it healed itself (the line `why:`).

| Boss | Why they fell | What was mended |
| --- | --- | --- |
| King Gloop, Old Bristleback, Vexweave (her) | the boss is at her 60 to 95 % of the time, and each plain blow takes 1.2 to 1.8 times the share it takes of him: she has neither mail nor a ward below 16 | `cloth` in `bosses.json`: that share of its plain blow meets a magician. For him the plain blows of the King and of Vexweave are two fifths harder and what they tell a tenth softer; Bristleback strikes a twelfth harder |
| Elderbark | his saplings gave him back 0.58 of his health in a try (him), 0.38 (her) | a sapling has 0.014 of his health instead of 0.02 (`elderbark.gd`, with Curt's leave). Who leaves them standing loses 20 of 20, and he gets back 1.3 to 1.4 |
| Gorrok | too long: he fell with the troll at 18 %, she had no mana for 36 % of the time | a sixth less health; his plain blow a third harder on him, less than half as hard on her; what he tells a twelfth softer |
| Zithrael (him) | his sword was reckoned as shadow, so mail did nothing against the two things that hurt most | `steel` in `bosses.json`: armour counts against his plain blow and `great_cleave`. His sword itself is a tenth softer, his sky, lances and heartbeat a seventh harder; on her his plain blow counts 1.2 |

**Then her sparks grew weaker** (Robin, 2026-12-31; `rules.md`, "Her own attack") and she fell more often to the two whose helpers keep coming: newcomers against Honeymaw and Vexweave 4 of 48, with the old sparks 13 of 36. The helpers come at a fixed beat and take their share of her harm first, so a little less of it leaves much less for the boss: Honeymaw took a practised hand 252 s instead of 143. Mended there and nowhere else:

- Honeymaw: a Royal Drone has 0.018 of her health instead of 0.022 (`queen_honeymaw.gd`, with Curt's leave; at 0.015 the warrior always won). Her plain blow is half as hard again on him, 0.41 of that on a magician.
- Vexweave: an eighth less health, what it tells a tenth softer; its plain blow half as hard again on him (or he had won 12 of 12), 0.23 of that on a magician.
- King Gloop: 0.3 of his plain blow on a magician instead of 0.4.

- The twelve from Skarn to Nyxaroth, for a magician who knows them (Curt): none has grown much longer, also not the four with helpers (Skarn, Ankhamet, Mother Murkroot, Dreadmoor). Only Vyrathax, who has none, was lost too often: 6 of 12, 227 s; what it tells is a tenth softer (`feet_told` 0.30, was 0.33), now 7 of 8, and the warrior 8 of 8 in 143 s for 1.34 (3 of 4 before). Not tried since the sparks: newcomers against these twelve.

First four bosses, newcomers: he wins about 12 of 16, she about 8 (before all this 13 and 7). The table of the evening before had said 2 of 16 for her: four tries a boss were too few.

**Zithrael is still not to be had in the first minutes of 60**, with one piece of the last tier: 0 of 8 for both. With five pieces of it, after about an hour at 60 (a guess from what falls), it is 2 of 8 for him (343 s) and 2 of 6 for her (365 s); before, 0 of 6 and 2 of 6. To let the newest win too he would have to live or strike about a third less, and then he is no fight for one who knows him: that one wins 15 of 16 already. (`gear=real pieces=5`)

## The rare ones

**Not to be tanked** (Robin, 2026-12-30: "maybe possible by kiting or something but not just tanking it"). Each has one great blow (`open` in `minds.json`) that comes also when he stands at its heels, is told on the ground, takes an eighth (each of Khepri's rolls) to a half of his health, and leaves it out of breath for two to three seconds (`Mob.out_of_breath`: it does nothing, stars go round its head, every blow on it does a quarter more). Its plain blows are weak. Why he could tank Dewdrop at level 1: she needed two metres for her leap, he gave her none, and she leapt once in four fights; Khepri never rolled at all.

| Rare | The great blow | told | open |
| --- | --- | --- | --- |
| Dewdrop (3) | leaps high and comes down where he stands | 1.4 s and .5 in the air | 2.2 s |
| Moonfang (14) | blinks behind him and bites; her ring of moonlight leaves out who is close | 1.0 | 1.8 |
| Old Lodestone (23) | turns to stone, then stamps, 6.5 m round; its song pulls him in | 1.5 | 2.4 |
| Khepri-Gold (27) | rolls through him three times | 1.3, then 1.0 | 3.0 |
| Auntie Bog (39) | sweeps before her; her stew lies about in pools | 1.2 | 2.0 |
| Snowmane (43) | leaps on him; his bite slows | 1.25 and .5 | 2.0 |
| One-Eyed Nell (53) | five shots in a fan, then she loads; her kegs fall where he stands | 1.4 | 2.4 |
| The Pale Hound (60) | melts away and comes up at his back | 1.3 | 2.0 |

By `feet_hp feet_swing feet_told` in `minds.json` (Curt); Norm's rows and `rank.rare` stay (agreed with Norm). Measured on his halved harm, uncommon things, no potion: `bosses how=real potions=0 hand=0 who=rare_...` stands and strikes with all his skills, `hand=0.7` steps out of seven of ten things he is told. Cost: of his health; over 1.0 he healed himself.

| Rare | Warrior stands | Magician stands | Warrior steps aside | Magician steps aside |
| --- | --- | --- | --- | --- |
| Dewdrop | 4 of 8, 18 s, 0.99 | 0 of 8, 13 s, 1.00 | 8 of 8, 20 s, 0.51 | 2 of 8, 21 s, 0.83 |
| Moonfang | 1 of 6, 30 s, 1.00 | 0 of 6, 25 s, 1.00 | 5 of 6, 37 s, 0.66 | 6 of 6, 31 s, 0.39 |
| Old Lodestone | 0 of 6, 41 s, 1.04 | 0 of 6, 26 s, 1.01 | 6 of 6, 58 s, 0.66 | 6 of 6, 36 s, 0.45 |
| Khepri-Gold | 0 of 6, 26 s, 1.27 | 0 of 6, 17 s, 1.00 | 6 of 6, 36 s, 0.64 | 4 of 6, 29 s, 0.60 |
| Auntie Bog | 0 of 6, 22 s, 1.30 | 0 of 6, 22 s, 1.00 | 4 of 6, 51 s, 1.20 | 5 of 6, 29 s, 0.40 |
| Snowmane | 0 of 6, 25 s, 1.30 | 0 of 6, 16 s, 1.01 | 6 of 6, 29 s, 0.72 | 3 of 6, 33 s, 0.79 |
| One-Eyed Nell | 1 of 6, 23 s, 1.30 | 1 of 6, 17 s, 1.39 | 6 of 6, 30 s, 0.77 | 6 of 6, 23 s, 0.68 |
| The Pale Hound | 2 of 8, 33 s, 1.21 | 0 of 8, 24 s, 1.31 | 6 of 8, 41 s, 0.99 | 3 of 8, 38 s, 0.71 |

These are Norm's figures of the same evening (six tries each, Dewdrop and the Hound eight, on their last numbers), after he turned their great blows up by a fifth to a half (`feet_told`), Auntie's health up, and Dewdrop's leap narrower (2.2 m instead of 2.6), so that who moves gets out of it. The aim (Roland, GD): who stands loses two of three or more, who heeds seven of ten wins two of three.

**Dewdrop against one of level 1** in what he then has on (`gear=real under=2`, ten fights, its leap then 4 % harder than now): who stands loses every time, he in 17 s, she in 10, and it has 40 to 64 % of its health left; who steps out of 85 of 100 leaps wins 9 of 10 (he, for 0.60) and 5 of 10 (she, 0.73).

**Not all of it is as wished.** Dewdrop at his own level (3): a warrior who only stands still wins 4 of 8, at the last health point, and a magician who heeds seven of ten only 2 of 8; what helps her helps him who stands. The Hound is a little hard on the magician who heeds (3 of 8). Khepri-Gold (27) lives among beetles of 24: a magician comes back for her at 25 (Curt).

**The dodge answers every one of them** (Neil's, every 3 s, 0.35 s in which nothing hits): pressed as the red ends, to the side, seven of the eight never hit him in 40 s; Khepri's three rolls come faster than the dodge comes back, and who only dodges and never walks takes half of them. Every great blow falls when its red ends, Khepri's 0.2 to 1 s later, for she has to roll to him. Who blinks behind him shows only the ground it will stand on; that circle used to reach under his feet, did no harm, and cost him the dodge he needed for the bite.

With the dodge in his hand the measuring player at 0.7 did no better than the table (four fights each): he pays no heed at all to three warnings in ten. Lost once or twice there: the magician to Dewdrop (3 of 4), Moonfang, Snowmane, Nell and the Hound (1 each), the warrior to Auntie (2) and the Hound (1).

Tests: `mobs heels=1`, whether each great blow comes at one who keeps at its heels, meets him who stands, and leaves it open; `mobs heels=1 dodge=1`, whether the dodge alone answers it (`late=1`: when each blow falls beside its red).

## Common ones alone and in company

The rule (Roland, GD): one of his own level costs 15 to 35 % of his health, two together 50 to 80 %, no told blow of a common creature over 25 %. Norm's rows stay; `feet_*` in `minds.json` turn it. Measured after Ross's finds B5 to B7 (`bosses how=real n=5 hand=0.7 potions=0 under=1`): uncommon things, **his talent points put**, he one level below them, for on the level at which a new tier opens (35, 10) he is stronger than anywhere. Every one of these fights was won.

| Who | Warrior | Magician |
| --- | --- | --- |
| `drowned_dead` | 0.20, 15 s | 0.24, 15 s |
| `bone_archer` | 0.13, 11 s | 0.10, 9 s |
| `drowned_dead+bone_archer` | 0.61, 23 s | 0.55, 19 s |
| `goblin_hunter` | 0.12, 14 s | 0.13, 9 s |
| `goblin_hunter+goblin_hunter` | 0.23, 17 s | 0.35, 18 s |
| `yeti` | 0.14, 10 s | 0.03, 7 s |

The hunters are under the rule and were left so: two of them felled Ross's magician of 9, for they stood so near each other that she got none alone. Three levels below them a warrior without a talent point fell to the marsh pair five times of five, on numbers a little harder than these; not tried again since. Ross's own player after the change: the hunters' task done without a fall, five yetis without a fall, in the marsh five Drowned Dead and four archers one after the other before an archer of 36 felled him.

**The special comes once in a fight, also at one who stays at its heels** (2026-12-30, after Robin's first round, his harm halved): wolf, boar, harpy, scarab, lizardman, slinger and bandit archer needed two to four metres for theirs and never got them from the warrior. No common rush, leap or bomb has a least distance now; only the hunter's aimed shot has one (4 m). A fight with one of his own level lasts the warrior 6 to 16 s, the magician 2 to 11, the ancient dragon 26 and 15 (all 47 kinds, `hand=0 n=3 potions=0`, uncommon things), so the special comes about once. Fewer than one in two fights for the magician: siren, swamp witch, corrupted mage, sand spirit, mummy priest, scarab, drowned dead, lizardman shaman, bog troll, bone archer; she hushes the casters or fells them in 4 to 6 s. The green slime has none.

After Norm's new numbers eight told blows took more than a quarter of him (frost giant 0.48, bog troll 0.45, mountain troll 0.43); `feet_told` brought them to 0.28 and less, the wolf's leap at the magician to 0.32 at 0.75, then turned to 0.65 and not measured since.

**Once more on Norm's last rows** (2026-12-31, all 47 kinds, both classes, `hand=0 n=3 potions=0`, uncommon things): no told blow takes more than 0.27 of his health, so nothing was turned. The highest: the boar's rush and the harpy's swoop 0.27 of her, the wolf's leap 0.26 of her, the scorpion's tail 0.26 of him. Plain swings are heavier than that for her: the mountain troll 0.28, the frost giant 0.24. The warrior needs 6 to 17 s for one, the magician 2 to 12, the ancient dragon 26 and 15.

**Two camps in one fight** (`camp_falls`, 60 fights a tree, berserker and pyromancer, on the numbers of that evening): as seldom as before though a fight now lasts 10 to 17 s. Goblin Tors 3 and 0 of 60, Scarab Dunes 0 and 0, Necropolis 2 and 0, Sunken Graves 0 and 0, Howling Firs 3 and 1. Falls there: Necropolis 16 and 17 (2 and 4 before), Dunes 0 and 8 (0 and 0), Howling Firs 2 and 0, the others none; Norm has these figures and turns the rows.

## A new kind, a new special

A row in `mobs.json` (Norm) and one in `minds.json` (`"like": "meadow_wolf"` takes all of another's). A special is a row in `specials`: `id kind first told` and the kind's own fields; `part` is the share of Norm's `x` that one of its blows is worth. A boss's move of kind `own` is `do_<id>(v)` in its script; `act`: only from that act on.

## Names that are asked for

Effects `<mob>_<special>` with nothing after it: the blow, in its true size `{at, r, yaw, wide, long, r0, t, school, level}`; `_cast` while it winds up; `_fly {from, to, t}`; `_lie {at, r, t}`; `_beam {from, to}` led by `reach`; `_in _out` when it hides and comes. For all: `mob_spawn mob_die mob_dazed elite_aura rare_aura enrage loot_glow boss_enter boss_act`. Things in a lair: `models/ruins/<zone>/<thing>.glb` (`sunblossom/ram_stone`, `evernight/safe_light`), `nature/dragonspine/crystal_a..d`.
Sounds: the same names, with `_tell _cast _land _out _in` (Melvin, SD made one for nearly every move, 2026-12-30); where there is none, `Mobs.heard` plays one of its school.

| Boss | Moves (`<boss>_<move>`) and what else it asks for |
| --- | --- |
| `king_gloop` | `jump` leap r 5; `spit` thrown pools r 2.6; `split_out split_in split_join` r 5 |
| `old_bristleback` | `long_rush` 44 by 4.2; `root_up` cone 120 degrees r 9 and shards; `stone` breaks |
| `queen_honeymaw` | `drones_cast`; `honey_pool` r 3.4, lies; `great_sting` 30 by 3 |
| `vexweave` | `eggs_hatch`; `web_lines` 56 by 1.8, `_lie` lines; `venom` cone 60 degrees r 13 for 1.4 s; `drop_land` r 5.5 |
| `elderbark` | `root_rings` rings to 25 m; `saplings_beam`; `blue_fire_beam` 24 by 2.4 |
| `gorrok` | `throw_rock` r 3, `_fly`; `king_slam` r 5, `_out` ring to 11 |
| `skarn` | `beams_beam`; `shield_crystals_beam _off`, aura `crystal_shield`; `colossal_stomp` r 9, 9 to 16 |
| `vyrathax` | `dive` 60 by 5; `lightning_rings` r 3.2; `storm_breath` cone r 17 for 1.8 s; `storm` r 2.8 |
| `sekhar` | `burrow_burrow` (in and out), `burrow_up` r 4.2; `poison_pool` lies; `tail_line` 18 by 2.6 |
| `ankhamet` | `sun_beams_beam` 4 or 5 that turn; `royal_curse` a cast; `bolt` |
| `mother_murkroot` | `great_hex` a cast; `bog_pools` lie; `out in`; `cauldron_splash` cone r 9.5; `bolt` |
| `mawgrim` | `fire_breath` a sweeping cone r 18; `frost_breath` lines 24 by 2.2; `venom_breath` lies; `head_slam` r 3.2; `all_heads` four cones r 24, each its school |
| `hrimgar` | `ring_slam` ring 6.5 to 24, `_in` r 8; `avalanche` lanes 60 by 8; `axe_throw` 24 by 2.8, `_fly` out and back |
| `isolde` | `ice_floor` r 3, `_lie` grows to 8; `frost_lances` 28 by 1.7, `_fly`; `ice_tomb` r 2.6; `bolt` |
| `dreadmoor` | `cannon_rows` lanes 60 by 6; `pistol` 30 by 1.5, `_hook` 20, `_cut` r 4.6 |
| `thalassor` | `tidal_wave_wave` a wall that rolls 58 m, `wide`; `whirlpool_lie` r 13; `sea_breath_beam` 34 by 3; `bolt` |
| `morvane` | `fire_turn` r 3, lies; `frost_turn` ring 5.5 to 30; `thunder_turn` r 13; `six_hands_beam` 6 that turn; `bolt` |
| `nyxaroth` | `breath_lanes` lanes 60 by 12; `darkness` r 32 with `safe` places, `_safe` r 4; `tail_sweep` r 10.5; `wing_gust` cone r 20 |
| `zithrael` | `great_cleave` cones and a circle r 7 to 13; `sword_wave_fly`; `falling_sky` r 3.4, one r 9; `night_lances` lanes; `heartbeat` rings to 27; `act_2 act_3` |

## Tried by

| Command | What |
| --- | --- |
| `sh tools/play.sh mobs C:/folder [who=a,b] [secs=20] [pics=1] [on=old_bristleback]` | every kind against a man of straw, near and far: comes, strikes, uses its special, falls, leaves what it has, melts |
| `sh tools/play.sh bosses C:/folder [who=skarn] [quick=1] [pics=1]` | every boss through all its acts against one who steps out of what he is told; then one flees and it goes home whole |
| `sh tools/play.sh bosses C:/folder how=real [hand=0.7] [n=4] [cls=warrior]` | a player with his own health, skills and three potions: does he win, in how long, what hurt him |
| `sh tools/play.sh camps C:/folder [quick=1] [area=x] [cost=1] [ride=1]` | every area and lair on the land: how many, where, coming back, what forty awake cost; `ride`: a gallop through three lands in real time, the longest frames and who was made in them |
| `sh tools/play.sh looks C:/folder who=a,b` | each beside the hero in its moments, as pictures |
| `play="area dewdrop_glade; mob wild_boar 8 4; boss skarn"` in `tools/run.sh` | to stand among them, for a picture |

## The little dragon (`src/combat/dawnling.gd`, Robin's additions, part 6)

- **Who calls what:** the spell `m_dragon` is heard through `Bus.used` and calls it or sends it off. `Dawnling.hatches(place)` for the end of its quest, `Dawnling.christen(name)` for the name the player gives, `Dawnling.says_name()`. It is with him or not, its name and its school go into the save (`Save.keep("dawnling")`). As long as it is with him he has the aura `m_dragon`, so its picture stands among his.
- **It is in no list of the fight**: nobody sees, strikes or pushes it. It goes only for one who is in the fight already, never for a frog. Its harm is his (id `m_dragon`), but sets off no trinket.
- **Never before his eye:** it keeps 0.8 m from the line between the eye and him, and more from the one to his target; a hand's breadth from the eye it thins out. Behind a wall it changes to his other side; 30 m off (a waystone, a load) it is beside him at once.
- **Habits:** a loop on the road every 11 to 24 s of running; a butterfly on grass by day every 16 to 38 s of standing; his shoulder after 13 s; sleep when he sits; a somersault at a new level; 2.8 s behind him when a boss begins. It looks at whom he has as target, at who he could speak to, and now and then at him. When he has fallen it sits by him. All numbers stand at the head of the file, all mine (Curt).
- **Its body** (Percy, AD, drop 39) is 1.3 times his size in the air, 1.1 on the shoulder (mine: at 1.0 it was lost nine metres off). After each movement its head turns up to 35 degrees to what it looks at, the eyes 12 more; its body follows slower. Its breath leaves the mouth 0.57 s into the movement. Without the model a young wyvern stands in.
- **Its voice** (Melvin, SD, drop 11) is in the key of the music, so it calls only every 45 to 100 s in peace.
- **Who does the rest:** its breath and its coming to look at are Stan's (`dawnling_breath_<school>`, `dawnling_come`, on trunk; not yet looked at together with the dragon), its quest and hatching Dale's (`folk/dawn.gd`), its name `folk/pet_name.gd`. `m_dragon` in Neil's `magician.gd` is empty on purpose: the dragon hears `Bus.used`.
- **Measured** (`dawnling`, half an hour headless, a magician of 40 in uncommon things; other levels were not measured): before him 0.4 % of the frames, before his target 0, in a wall 0.05 %, under ground 0, no leaps, nobody woken, 9 to 10 % of his harm (twice, the second time after harm over time began to wake sleepers).

**Tiny Tea** (aura with `seen`): `Mobs.noticed()` (the same product as Neil's `Combat.hero.times("seen")`) makes every mob notice him from so much less far, ambushers too. A boss begins as before, when he steps into its lair.
