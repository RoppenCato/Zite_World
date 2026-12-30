# The first hour, played

**These times are from before Robin's own first hour.** Since then his harm is halved and a kill teaches more: by the sums level 5 still takes 10 to 11 minutes of fighting; nobody has played the hour again.

Ross, 2026-12-30, afternoon. The game from the title on, by the real keys and mouse, as somebody who has never seen it and knows the great online worlds, to level 8 and over the border into Moonwhisper Woods. A picture every 17 seconds from the player's own eye at 1920 x 1080. The player is a bot (`game/tests/first_hour.gd`), **one hour with each class: what stands here once may be luck.** Only what is still true stands here.

| Run | The player | Trunk |
| --- | --- | --- |
| `y_warrior`, `y_magician` | takes what lies on the fallen and walks onto the pieces that spring out, wears what is better, sells the rest of the gear with a right click, keeps the materials, has gloves made and scrolls read, buys clothes and potions, learns at the trainer first | 2b2c0118 |
| `g_warrior`, `g_magician` | put into Millbrook at 5, 14 minutes, only to see the new board of the smith and the tailor | 99044549 |
| before: `w_`, `x_`, two of each class | the same hand, but he **did not loot**: he turned away while the fight's last seconds ran | 9ea4f451 |

The pictures are not in the repo: `tools/worldgen/out/h/<run>/<number>.jpg` in Ross's worktree.

## Times, in minutes

| | warrior | before | magician | before |
| --- | --- | --- | --- | --- |
| level 2 | 2.9 | 2.7, 2.6 | 2.7 | 2.5, 2.5 |
| level 3 | 6.9 | 6.5, 6.7 | 6.8 | 7.0, 7.0 |
| level 4 | 14.2 | 13.7, 12.3 | 13.9 | 12.7, 12.8 |
| level 5 | 19.7 | 19.2, 18.0 | 20.0 | 17.1, 16.8 |
| level 6 | **24.5** | 31.9, 30.4 | **27.5** | 30.6, 30.9 |
| level 7 | **35.6** | 47.1, 58.0 | 38.6 | 41.7, 43.1 |
| level 8 | **42.7** | 59.7, 75.6 | 47.0 | 53.6, 51.7 |
| over the border, at level 9 | 54.5 | 71.1 (`x_` at 6) | 58.5 | 65.9, 66.7 |
| falls | **0** | 1, 4 | **1** | 2, 2 |

Until level 5 he is a little slower than before, then ahead: at level 8 the warrior by 17 and 33 minutes, the magician by 5 and 7. That is not the loot alone: the tasks of 5 and 6 were set anew in between. Level 5 took 12 to 14 minutes and takes 4.8 and 7.5 now.

**The longest with nothing**: from Bristleback to the Queen 258 and 263 s; to Lanternroot 227 and 219; from Hearthglade to Millbrook 107 and 107; digging for truffles 103 and 111; to the snoring hill 100 and 109. In the whole hour his book was without something plain for 24 s.

## The bosses

| | Warrior | Magician |
| --- | --- | --- |
| King Gloop | first try, level 6, 67 s, 36 % left | first try, level 6, 71 s, 42 % left |
| Old Bristleback | first try, level 7, 57 s, 56 % left | fell once with him at 21 %, then 54 s, 42 % left; 18 s from the fall to the next fight |
| Queen Honeymaw | first try, level 8, 42 % left | first try, level 8, 80 % left |

**6 of 7 won.** To the magician the Queen is easy. Neither has used more than one or two of the 7 to 12 potions he carries.

## What he wore at level 8

| | Warrior | Magician |
| --- | --- | --- |
| Weapon | Bronzebough, rare, from a goblin at 5; five seconds later Frozen Barleyreaper, **legendary**, out of Bristleback | Sunflower Stalk, uncommon, from the ground at 5 |
| Clothes | all six pieces of the Meadowguard, tier 1: legs from the ground (uncommon), hands from the ground (common), feet, head, shoulders and chest bought of Bergit, the shoulders later from a task | all six of the Sunpetal, tier 1: hands from King Gloop (**epic**), the rest bought, from the ground or from a task |
| Trinket | Gloop's Little Crown, rare | none; Jar of Royal Honey, rare, from the Queen |

**From the ground**: 24 pieces to the warrior (10 common, 3 uncommon, 6 rare, 3 epic, 2 legendary), 20 to the magician (7, 5, 6, 2, 0). All were taken, none was lost or lay where he could not come. 17 of the 44 came before level 5. Two legendary ones in one hour are luck: of a boss's pieces 4 in 100 are. So the warrior's last ten minutes are better than most will have them.

## Bags and coins

**The bag is never near full**: of 48 places 5 and 8 at level 2, 11 and 10 at 4, 15 and 18 at 6, 12 and 12 at 8; the most was 20. He sold only gear and kept every material. Nobody found a bag, and nobody needs one before the woods.

**Coins are always enough for the trainer.** He asks 16 to 24 for a skill, 77 in the hour of the warrior and 118 in the magician's.

| | level 2 | 4 | 5, after the stalls | 6 | 7 | 8 | the end |
| --- | --- | --- | --- | --- | --- | --- | --- |
| warrior, coins | 37 | 85 | 150 | 127 | 247 | 795 | 1787 |
| magician, coins | 27 | 108 | 39 | 46 | 199 | 537 | 1109 |
| the trainer asks | 16 | 18 | 0, 19 | 20 | 0, 22 | 23 | 24 |

It is tight only for her at 6, 46 coins with 20 asked, for she had bought five pieces of clothing. From the first boss on he swims in it: the warrior got 1185 for **gear sold**, 977 of them at the two visits after the bosses; the magician 610. It is about what Norm reckons for an hour at 5 to 10 (`sh tools/rules.sh sim coins`: 1300 to 1800). The bot buys no scrolls and no elixirs, so **what a player does with 1000 coins at level 8 has not been played.**

## The finds, the worst first

| | What he meets | Where, picture | Whose |
| --- | --- | --- | --- |
| 40 | **What is made at 5 is soon laid aside**: the magician's Gloves of the Wheatsheaf for a pair out of King Gloop, eleven minutes later. Every boss gives rare or better, and he comes to the first at 6. **It stays so**: a king's epic gloves may beat made ones (Roland, GD) | `y_magician` 1652 to 2319 s | Roland, GD |
| 26 | The fence before Grandpa Dunn (126, 880) still stops who comes straight from the square, both; and one corner each at (74, 905) and (55, 909) | `y_warrior/144` | Chuck |
| 12 | **He hides his own foe** when it is no larger than he. Better since the burst of the blow stands beside it | | Neil (`view.gd`) |
| 23 | The red barn in the way to the Humming Meadow, open, and one runs into it. Not met in these two hours | (143, 928) | Chuck |
| 5 | A tree between eye and boss hides the boss. Not met in these hours | `r_magician/293` | Keith |

Smaller: the lamp of the signpost in Lanternroot glares in the corner of the glass whenever he speaks with Thessaly (Chuck). A footbridge over the river near (290, 1030) would make one round of the den and the cliffs, and take the longest emptiness out of the hour (Ross, with the next whole bake, if Roland, GD wants it).

## Mended since, seen in these hours

14 the road to Millbrook (0a52f6de: a cart left with its apples and a small chest, a boar and a wolf that quarrel about a basket, a bench over the fields, each in sight before the last is left; not yet played in a whole hour), 39 the gloves are gloves (Dale, 1227dfe6), 35 the walk of level 5, 36 the ducks open at 6, 38 the Queen's pollen. **Not met this time, one hour each:** 34 Bristle Hollow and 37 the first boars felled nobody.
31 the book of bosses, 32 the edge of the lair, 33 the walk after a fall, 11 the names over names, 1 the King can be won.
Earlier: 2 the first sight, 3 the goblins, 4 he rises in the next town, 6 lanterns, 7 the marsh in the den, 8 the name, 9 the keys, 10 his face, 13 levels on the page, 15 the card, 16 the list of tasks, 17 her thunder, 18 the title, 19 dewcups, 20 "Fallen", 21 the first clothes, 22 the light on his face, 24 signposts, 25 the upper bar, 28 the well, 29 the boar in trees, 30 the cut page. 27 never came again.

## What is good, and should stay

- The first look over the camp, the valley from the road, Millbrook, and the nights with lanterns and fireflies. **Lanternroot by night** at the end of the hour: after an hour of meadows it is another world.
- **What springs out of the fallen.** The light of a rare one is seen from afar, and a legendary one under a fallen boss is the picture of the hour (`y_warrior/138, 223, 268`).
- The words. They are short, funny and clear, and they say where to go.
- The pace until level 5: slime after 75 s, new boots, a skill and a talent within three minutes, something new to wear every few minutes.
- **The three bosses.** King Gloop with his pieces about one, won with 48 of 352 health, and level 7 in the same moment (`w_warrior/256-261`). Three of them in 14 to 19 minutes, each a different fight.
- Who loses stands outside the lair with one key and goes in again. Nobody has to walk for it.

## Again

`GATE_WAIT=2400 W=1920 H=1080 T=5400 MOST=5380 N=900 sh tools/play.sh first_hour C:/folder cls=warrior to=8 until=4800 every=17`, about 12 minutes on the clock; `cls=magician` for her, `shop=0` buys nothing, `from=4` begins in Millbrook at that level. From `to=8` on he also has to be over the border. `shots.txt` in the folder says for each picture when, where and what he was about, and notes levels, tasks, falls and what they cost, every boss fight, when his book holds nothing plain, what he bought, and at the end the longest stretches with nothing.

# Beyond the first zone

Half an hour in each zone, each with a hero of its level **put there** in uncommon things of his tier, all skills learnt, his talent points placed. He takes what quests he finds, does them, goes home, sells, buys, has things made, and at the end looks at the boss. Played without a picture on trunk 3bbb6455, 2026-12-30, afternoon; sands and marsh again on ef44cd02, by a player who first turns to who strikes him and rests at two thirds of his health. These are not hours he has lived.

| Trip | Who | Quests done | Level | Falls | Coins at the end | Bag at most, of 48 | Smith and tailor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| woods | warrior 9 | 7 | 11 | 1 | 287 | 20 | boots by Gareth, 46 coins, in the other of two runs. Vexweave felled in 54 s |
| city | magician 20 | 7 | 21 | 0 | 1595 | 19 | nothing yet; in another run 10 quests, level 22, 24 places |
| sands | warrior 26 | 7 | 28 | 0 | 2846 | 18 | nothing: what falls there is for pieces of 30 |
| sands | magician 26 | 8 | 27 | **6** | 1839 | 15 | nothing |
| marsh | warrior 33 | 7 | 35 | 0 | 2972 | 18 | had what a Carpet Bag wants after 23 minutes, and nine pieces of 35 at 29; in the run before the bag was made, 583 coins |
| marsh | magician 33 | 5 | 34 | **7** | 2356 | 14 | nothing |
| peaks | warrior 44 | 13 | 46 | 2 | 1164 | 24 | gauntlets, boots and shoulders by Hjordis, 1276 coins |
| peaks | magician 44 | 11 | 46 | 2 | 4133 | 28 | had what two pieces want when she came to the town |
| coast | magician 50 | 7 | 52 | 1 | 7903 | 15 | had what six pieces want when she came to the town |
| night | warrior 56 | 5 | 57 | 0 | 10687 | 16 | had what two pieces want at the end |
| night | magician 56 | 6 | 57 | 2 | 9586 | 18 | nothing |

**He always has a quest and a next place.** Not once in these eleven trips was he without. The longest with nothing between two things that happen is mostly a ride of 60 to 130 s.
**The bag is never full**, though he keeps every material: 28 of 48 at the most.
**The makers are met.** In six of the eleven trips he had enough for a piece, for the first time after 8 to 26 minutes, and a smith or tailor stands in every town he comes home to. In the sands, the marsh and Evernight what falls is for pieces of up to five levels above him: he carries it until then.
**Coins**: until 46 he spends most of what he gets. From 50 on nothing asks for them: 8000 to 10000 lie in his pocket after half an hour. He buys no scrolls and no elixirs.

## The little dragon

A magician of 30, on ef44cd02, with pictures, no fall. First word with Emrys at 0:36. The sparks taken to him at 5:57. Old Linen from the mummies, Singing Sand and Lapis Shells, three of each, all in the Golden Sands, in 8.3 minutes, and brought to him at 15:07. At the top of the Dawn Stair at 17:07, the third crystal lit at 17:22, the great one alight 6 s later, open and the little one out after half a minute; it asks for its name at 18:09. **At her side 17.6 minutes after the first word**, and two more home to Emrys. It is a good length, every step says where the next one is, and the scene is the finest thing in the zone. The Necropolis is the hard part of it (C2): a player who goes on without resting fell there twice at 30.

## The finds that stand, the worst first

| | What he meets | Where | Whose |
| --- | --- | --- | --- |
| C1 | **Who swims cannot strike and cannot cast** (`free_hands`, and "Not while swimming"), but beasts strike him as on land. The same wolf of 11 against the same warrior of 10: on dry ground it lies after 5 s and he has 90 %; in the water he is dead after 52 s. "What the Pool Remembers" sends him 14 m into deep water among those wolves: 6 of 7 falls of one trip | the Moonpool (-1010, 940) | Neil (the rule), Curt (whether beasts follow into the deep), Dale (the place) |
| C2 | **The Necropolis is too hard until 30, and the quests send him at 28 and 29.** Norm's player, 60 fights a class: at 28 a fight costs 49 and 45 % and he falls 5 and 9 times, at 29 37 and 32 %, 4 and 3 times, at 30 **12 and 11 %, never**. Five other places at the level of their quests: 0 or 1 fall. The mummies are 28 to 31. The dragon's second step leads there too, but at 30 | "gs_walls" 28, "gs_thirst" 29 | Curt, Dale |
| C3 | **The mouth of the Sunken Graves**: on the first 60 m of the road stand five groups, 11 to 26 m from it, one a pair, three with archers that see 17 m. 16 of 30 falls there were in that spot, 7 of them with four at him at once. In the last two trips the warrior went through without a fall and the magician fell there four times. Norm's player, set down in the middle, never fell in 145 fells; so I take it for the way in and not for the numbers | (1002 to 1060, 896 to 952) | Curt |
| C4 | **One who shoots runs to and fro behind a wall for ever**: with a wall between, a Frost Wraith neither comes round nor goes home (watched for 48 s, both ways round): in `_from_afar` its `lost` counts only while it stands, and it never stands | `minds.gd` 301; Castle Rime (-1177, -1236) | Curt |
| C5 | Small: who lights the thunder crystal last has his back to the great one. Lines of light run past her to it, but nothing turns the eye: who stands still misses how it takes fire. The opening comes 20 s later, time enough to turn | the Dawn Stair | Dale |
| C6 | A stone he has not touched is on no map, not even in the town he stands in | everywhere | Glenn |
| C7 | The boards from the north make a kink of 2 m just before the square: who rides straight on falls into the water | Stiltmere (882, 925) | Chuck |

The signpost south of Saffra (911, 119) is bare (Chuck). The great map uses half its board, sea to both sides (Glenn).

**What is my player's and not the game's:** he rides into a place instead of coming on foot, takes the nearest foe and never runs away. So three of the magician's six falls in the sands, at the caravan wreck: Norm's player does 60 fights there at 26 without one. I expect a person to fall less often; nobody has tried.

Mended since: B3, B4, B13, B14, B17. **Mended and not looked at by me since:** B1 his back to a wall (Neil, 67c00248; Chuck), B2 the city's errands (Chuck, e3ca0602: 1864 m became 216), B5 to B8 and B11 (Curt, 1cca7377), B9 her own ice (Stan, 4d4ae1b6), B10 Orin Nightjar and B12 things before the eye (Chuck, e3ca0602), B15 (Percy, AD, 8982e109), B16 the harbour of Gull's Rest (Chuck, f7661fd0).

## What is good there, and should stay

- The bridge, the gate and the first square of Aurenhal. The gate of Lanternroot at dusk. Emberhall, Castle Rime, Hrimgar in his hall, the Observatory. Saffra by its pool. The Black Wake: the galleon behind Dreadmoor, and his lines across the whole deck.
- The bosses speak, and their fights have a shape.
- Riding: the moonstag for 660 coins at level 20 is the best thing he buys, and he may ride in the city.
- The words of the tasks, all the way to Evernight. The clothes: one knows the zone by them.

## Again

`LIGHT=1 FLAGS=--headless GATE_WAIT=2400 T=3400 MOST=3380 sh tools/play.sh beyond C:/folder trip=marsh cls=magician until=1800 every=60`: half an hour in three minutes, without a picture; `shots.txt` in the folder tells it all. Trips: `woods city sands marsh peaks coast night`, and `dragon` for the little dragon's quest. With pictures: the same without `LIGHT` and `FLAGS`, with `W=1920 H=1080 N=400`.
How often one place fells a hero: `camp_falls` (docs/tests.md). Whether everything that is to be gathered, every chest and every herb can be reached on foot: `traps things=1` (495 things, all of them). Places without a way out: `LIGHT=1 FLAGS=--headless T=600 MOST=580 sh tools/play.sh traps C:/folder`, all towns and lairs, or `hub=aurenhal`.
