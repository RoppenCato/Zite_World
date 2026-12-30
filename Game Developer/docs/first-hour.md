# The first hour, played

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
| 39 | **"Have Bergit make you a pair of gloves" is done with any piece**: with a shield in `y_warrior`, when the smith had no board yet and his list left the gauntlets out. The board shows them now and both classes had them made, 34 coins (`g_`), but boots of the same two things still count. The quest can name the piece (`what`), `Quests.did` reads it already | `y_warrior/156 157`, `g_warrior/055`, `g_magician/059` | Dale |
| 40 | **What is made at 5 is soon laid aside**: the magician's Gloves of the Wheatsheaf for a pair out of King Gloop, eleven minutes later. Every boss gives rare or better, and he comes to the first at 6. Perhaps right so; good to know | `y_magician` 1652 to 2319 s | Roland, GD |
| 14 | **The road to Millbrook is empty**: 107 s in which nothing happens, in both hours | from 492 s | Curt, Dale |
| 26 | The fence before Grandpa Dunn (126, 880) still stops who comes straight from the square, both; and one corner each at (74, 905) and (55, 909) | `y_warrior/144` | Chuck |
| 12 | **He hides his own foe** when it is no larger than he. Better since the burst of the blow stands beside it | | Neil (`view.gd`) |
| 23 | The red barn in the way to the Humming Meadow, open, and one runs into it. Not met in these two hours | (143, 928) | Chuck |
| 5 | A tree between eye and boss hides the boss. Not met in these hours | `r_magician/293` | Keith |

Smaller: the lamp of the signpost in Lanternroot glares in the corner of the glass whenever he speaks with Thessaly (Chuck). A footbridge over the river near (290, 1030) would make one round of the den and the cliffs, and take the longest emptiness out of the hour (Ross, with the next whole bake, if Roland, GD wants it).

## Mended since, seen in these hours

35 the walk of level 5, 36 the ducks open at 6, 38 the Queen's pollen. **Not met this time, one hour each:** 34 Bristle Hollow and 37 the first boars felled nobody.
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

The same player, the same way, in trips of 10 to 15 minutes, each with a hero of the zone's level **put there** in uncommon things of his tier, all skills learnt, talents placed. These are not hours he has lived.

| Run | Who, where | How it went |
| --- | --- | --- |
| `q_sands` | magician 26, Saffra Oasis, the dunes, the caravan, Whispering Waste, Sekhar | 732 s. Five tasks taken, two done, level 27. No fall. Sekhar at 43 % after a minute, she at 84; then 32 |
| `q_coast` | warrior 50, Gull's Rest, Screaming Cliffs, Wreckers' Beach, the Skerries, Blackwake Cove, Dreadmoor | 850 s. Six tasks taken, two done, level 51. No fall. **Captain Dreadmoor felled** at the first try in 68 s, he had 46 % left: half the time of Curt's table, which was fought without talents |
| `e_woods` | magician 9, Lanternroot, Hunter's Rise, the Moonpool, Vexweave | 707 s. Two tasks done. Fell to two hunters and to Vexweave (64 % left) |
| `e_city` | warrior 20, Aurenhal, then Anvilrest and the kobolds | 929 s, 475 of them in the city. One task done. No fall |
| `e_marsh` | warrior 33, Stiltmere, Scaleback Huts, Leech Shallows, Sunken Graves | 671 s. One task done. Fell to the Drowned Dead |
| `e_peaks` | magician 44, Emberhall, Howling Firs, Yeti Terraces, Hrimgar | 786 s. One task done. One fall, a Yeti. Hrimgar felled |
| `e_night` | warrior 56, Lastlight, Ashen March, Fallen Abbey, Morvane | 632 s. One task done. Morvane felled in 86 s |

`q_` was played on 8ec5d5ea, `e_` on 2bb8878e. **Nobody has played** the magician in the marsh, at the coast and in Evernight, the warrior in the woods, the sands and the peaks this way.

## The finds that stand

Only small ones. The signpost south of Saffra (911, 119) is bare (`q_sands/062`, Chuck). The great map uses half its board, sea to both sides (Glenn). A stone he has not touched yet is on no map, not even in the town he stands in (Glenn).

Mended since: B3, B4, B13, B14, B17 (Wreckers' Beach is sand from the shore to behind the tents). **Mended and not played by me since:** B1 his back to a wall (Neil, 67c00248; Chuck), B2 the city's errands (Chuck, e3ca0602: 1864 m became 216), B5 to B8 and B11 (Curt, 1cca7377), B9 her own ice (Stan, 4d4ae1b6), B10 Orin Nightjar and B12 things before the eye (Chuck, e3ca0602), B15 (Percy, AD, 8982e109), B16 the harbour of Gull's Rest (Chuck, f7661fd0).

## What is good there, and should stay

- The bridge, the gate and the first square of Aurenhal. The gate of Lanternroot at dusk. Emberhall, Castle Rime, Hrimgar in his hall, the Observatory. Saffra by its pool. The Black Wake: the galleon behind Dreadmoor, and his lines across the whole deck.
- The bosses speak, and their fights have a shape.
- Riding: the moonstag for 660 coins at level 20 is the best thing he buys, and he may ride in the city.
- The words of the tasks, all the way to Evernight. The clothes: one knows the zone by them.

## Again

`GATE_WAIT=2400 W=1920 H=1080 T=1000 MOST=980 N=400 sh tools/play.sh beyond C:/folder trip=woods until=720`; trips: `woods city sands marsh peaks coast night`. Places without a way out: `LIGHT=1 FLAGS=--headless T=600 MOST=580 sh tools/play.sh traps C:/folder`, all towns and lairs, or `hub=aurenhal`.
