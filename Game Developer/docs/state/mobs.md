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

Real fights by the keys (`bosses how=real n=5 hand=0.7`): of the boss's level, all his things uncommon and of his tier, all skills, three potions, **the talent points of his level in the main tree of his class (berserker, pyromancer), and played in the order one plays them** (Norm, 2026-12-30). Tries won, the mean time, and in brackets the commit. The aim (Roland, GD): three to four of five for each class in 90 to 180 s; the last King two to four, in about four minutes; what is told fells him, not the plain blows.

From level 20 on every boss has more health by its level, strikes 1.1 times as hard and grows angry after 360 s (the King 480): `boss_more` in `curves.json`, with a number of its own for nine of them, over the row and the `feet_` numbers. A boss too hard or too easy is turned there. Five tries are few: a row of 3 of 5 may be 2 or 4 the next time. The longest fight seen took 273 s. **Where one class wins all and the other just enough** (Sekhar, Dreadmoor, Thalassor for the warrior, Ankhamet, Murkroot, Mawgrim for the magician) one number for both cannot mend it: harder blows cost the other class its three of five. Dreadmoor and Thalassor were won by the magician 4 and 3 times of five in the round before.

| Boss | Level | Warrior | what hurts him most | Magician | what hurts her most |
| --- | --- | --- | --- | --- | --- |
| `gorrok` | 20 | 4 of 5, 89 s (eb9b0ccb) | king_slam, plain blows, throw_rock | 5 of 5, 95 s (eb9b0ccb) | king_slam, throw_rock, plain blows |
| `skarn` | 22 | 5 of 5, 124 s (eb9b0ccb) | plain blows, beams, colossal_stomp | 4 of 5, 160 s (eb9b0ccb) | beams, plain blows, colossal_stomp |
| `vyrathax` | 23 | 4 of 5, 98 s (eb9b0ccb) | dive, lightning_rings, plain blows | 4 of 5, 127 s (820f2514) | dive, lightning_rings, storm_breath |
| `sekhar` | 28 | 5 of 5, 105 s (eb9b0ccb) | plain blows, burrow, poison_pool | 3 of 5, 113 s (820f2514) | burrow, poison_pool, poison |
| `ankhamet` | 31 | 5 of 5, 127 s (eb9b0ccb) | sun_beams, plain blows, royal_curse | 5 of 5, 113 s (eb9b0ccb) | sun_beams, royal_curse, bolt |
| `mother_murkroot` | 37 | 2 of 5, 181 s (eb9b0ccb) | bog_pools, bolt, image_bolt | 5 of 5, 96 s (eb9b0ccb) | bog_pools, bolt, great_hex |
| `mawgrim` | 39 | 3 of 5, 117 s (eb9b0ccb) | head_slam, frost_breath, plain blows | 5 of 5, 102 s (820f2514) | plain blows, head_slam, frost_breath |
| `hrimgar` | 45 | 5 of 5, 119 s (eb9b0ccb) | avalanche, axe_throw, plain blows | 4 of 5, 133 s (820f2514) | avalanche, ring_slam, plain blows |
| `isolde` | 47 | 5 of 10, 168 s (eb9b0ccb) | frost_lances, bolt, ice_floor | 3 of 5, 107 s (820f2514) | frost_lances, bolt, ice_floor |
| `dreadmoor` | 52 | 5 of 5, 118 s (eb9b0ccb) | cannon_rows, plain blows, pistol | 2 of 5, 108 s (820f2514) | cannon_rows, pistol, plain blows |
| `thalassor` | 54 | 5 of 5, 124 s (eb9b0ccb) | sea_breath, tidal_wave, bolt | 2 of 5, 111 s (820f2514) | sea_breath, bolt, tidal_wave |
| `morvane` | 57 | 3 of 5, 129 s (eb9b0ccb) | fire_turn, thunder_turn, bolt | 3 of 5, 158 s (820f2514) | fire_turn, bolt, frost_turn |
| `nyxaroth` | 59 | 3 of 5, 136 s (eb9b0ccb) | breath_lanes, tail_sweep, plain blows | 4 of 5, 148 s (820f2514) | breath_lanes, darkness, plain blows |
| `zithrael` | 60 | 6 of 10, 200 s (eb9b0ccb) | great_cleave, plain blows, falling_sky | 4 of 5, 239 s (820f2514) | plain blows, falling_sky, great_cleave |

**The round after gear, scrolls, elixirs and the dawnling** (6b2da842, `n=3`, headless; no boss was changed since the table above). The heroes of the first two columns are plain, as above. Those of the last two (`adds=1`) have five sure scrolls on every piece, the elixir of might of their level and, from 30 on, the dawnling. Won of three (of eleven where the first three looked odd and eight more were fought), mean time:

| Boss | Warrior | Magician | Warrior, `adds=1` | Magician, `adds=1` |
| --- | --- | --- | --- | --- |
| `gorrok` | 3, 96 s | 3, 94 s | 3, 87 s | 3, 87 s |
| `skarn` | 3, 123 s | 3, 162 s | 9 of 11, 106 s | 3, 109 s |
| `vyrathax` | 3, 95 s | 6 of 11, 115 s | 3, 91 s | 3, 123 s |
| `sekhar` | 2, 110 s | 3, 118 s | 3, 103 s | 2, 111 s |
| `ankhamet` | 2, 115 s | 3, 104 s | 3, 123 s | 3, 77 s |
| `mother_murkroot` | 3, 157 s | 3, 84 s | 1, 139 s | 3, 71 s |
| `mawgrim` | 2, 119 s | 3, 108 s | 3, 117 s | 3, 85 s |
| `hrimgar` | 3, 120 s | 3, 141 s | 3, 110 s | 3, 107 s |
| `isolde` | 2, 145 s | 2, 122 s | 3, 140 s | 3, 103 s |
| `dreadmoor` | 2, 120 s | 8 of 11, 111 s | 3, 109 s | 3, 86 s |
| `thalassor` | 3, 126 s | 7 of 11, 130 s | 3, 126 s | 7 of 11, 91 s |
| `morvane` | 3, 144 s | 2, 160 s | 3, 127 s | 3, 102 s |
| `nyxaroth` | 2, 137 s | 3, 163 s | 3, 139 s | 3, 117 s |
| `zithrael` | 3, 189 s | 2, 245 s | 3, 172 s | 3, 183 s |

What hurts them most is what the table above says. Hardest: Thalassor for her (his sea_breath), Vyrathax for her without the additions, Mother Murkroot for him (6 of 11 over this table and the one above). The first five were won by all, 30 of 30, in 17 to 76 s: with this player they are too easy, `first_bosses` is their measure (Elderbark there: warrior 5 of 6, 79 s, magician 6 of 6, 90 s; Vexweave 6 of 6, 88 s, and 4 of 6, 82 s). The magician in uncommon things of the tier, with every skill, burns Elderbark down in 17 s. From 20 on the additions make her fights about a fifth shorter (132 to 103 s) and his a little (128 to 120 s); the dawnling is 6 to 11 % of her harm.

Before the points and `boss_more`: **nine of ten warnings** (65ca839, two tries each, both classes): 76 of 76 won. **None heeded**, striking and drinking all the same (two tries each): Gorrok, Ankhamet, Hrimgar and Zithrael always fell him; Thalassor lost once in four. King Gloop as he is now (85ac38a): the heedless warrior wins 1 of 5; the heedless magician was not tried again on these numbers.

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

By `feet_hp feet_swing feet_told` in `minds.json` (Curt); Norm's rows and `rank.rare` stay (agreed with Norm). Measured on his halved harm, uncommon things, no potion, four fights each (the Hound six): `bosses how=real potions=0 hand=0 who=rare_...` stands and strikes with all his skills, `hand=0.7` steps out of seven of ten things he is told. Cost: of his health; over 1.0 he healed himself.

| Rare | Warrior stands | Magician stands | Warrior steps aside | Magician steps aside |
| --- | --- | --- | --- | --- |
| Dewdrop | 0 of 4, 17 s, 1.00 | 0 of 4, 11 s, 1.00 | 4 of 4, 20 s, 0.52 | 1 of 4, 17 s, 0.79 |
| Moonfang | 2 of 4, 32 s, 0.95 | 0 of 4, 24 s, 1.00 | 4 of 4, 39 s, 0.38 | 4 of 4, 32 s, 0.50 |
| Old Lodestone | 0 of 4, 40 s, 1.03 | 0 of 4, 28 s, 1.01 | 4 of 4, 56 s, 0.67 | 4 of 4, 36 s, 0.31 |
| Khepri-Gold | 4 of 4, 34 s, 1.11 | 2 of 4, 23 s, 0.98 | 4 of 4, 35 s, 0.54 | 4 of 4, 30 s, 0.30 |
| Auntie Bog | 0 of 4, 30 s, 1.31 | 4 of 4, 19 s, 0.64 | 4 of 4, 43 s, 0.84 | 4 of 4, 20 s, 0.03 |
| Snowmane | 2 of 4, 28 s, 1.21 | 0 of 4, 16 s, 1.01 | 4 of 4, 30 s, 0.81 | 4 of 4, 30 s, 0.46 |
| One-Eyed Nell | 2 of 4, 27 s, 1.28 | 4 of 4, 20 s, 1.17 | 4 of 4, 32 s, 0.41 | 4 of 4, 24 s, 0.59 |
| The Pale Hound | 4 of 6, 35 s, 1.34 | 0 of 6, 26 s, 1.01 | 6 of 6, 38 s, 0.54 | 5 of 6, 38 s, 0.38 |

**Dewdrop against one of level 1** in what he then has on (`gear=real under=2`, six fights): who stands loses every time, he in 17 s, she in 10; who steps out of 85 of 100 leaps wins 6 of 6 (he, for 0.55) and 5 of 6 (she, 0.66).

**Not all of it is as wished.** Dewdrop is hard on a magician of her level who steps out of seven leaps in ten: 3 of 8 in two measures. A warrior with all his skills still outlasts Khepri standing (4 of 4) and now and then Moonfang, Snowmane, Nell and the Hound; it costs him more than his whole health, so he lives by what mends him. The magician stands off from Auntie and Nell and beats them so. Khepri-Gold (27) lives among beetles of 24: with two potions (`under=3`, 0.7) the warrior wins 7 of 8 and the magician 0 of 8, at 0.85 too 0 of 6; two levels under Khepri she wins 6 of 6 for 0.55. So a magician comes back for her at 25 (mine; before this she won 12 of 12 at 24).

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
