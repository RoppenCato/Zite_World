# The first hour, played

Ross, 2026-12-30, late morning. The game from the title on, by the real keys and mouse, as somebody who has never seen it and knows the great online worlds, to level 8 and over the border into Moonwhisper Woods. A picture every 17 seconds from the player's own eye at 1920 x 1080. The player is a bot (`game/tests/first_hour.gd`). **Only what is still true stands here**; what was mended is named at the end. The numbers of the finds are the old ones, since others work from them.

| Run | The player | Trunk |
| --- | --- | --- |
| `w_warrior`, `w_magician`, `x_warrior`, `x_magician` | buys clothes and potions with his own coins, dodges, strikes a boss's helpers first, stays in the lair; when nothing plain is left in his book he goes to the next sign on the map | 9ea4f451 |
| `v_warrior`, `v_magician` | the same hand, in the early morning: the old numbers here | 30ca8aba |

The pictures are not in the repo: `tools/worldgen/out/h/<run>/<number>.jpg` in Ross's worktree.

## Times, in minutes

| | warrior now: `w_`, `x_` | before | magician now: `w_`, `x_` | before |
| --- | --- | --- | --- | --- |
| level 2 | 2.7, 2.6 | 2.6 | 2.5, 2.5 | 2.4 |
| level 3 | 6.5, 6.7 | 6.4 | 7.0, 7.0 | 6.1 |
| Millbrook | 9.4, 9.6 | 9.7 | 9.7, 9.5 | 9.3 |
| level 4 | 13.7, 12.3 | 12.3 | 12.7, 12.8 | 12.7 |
| level 5 | 19.2, 18.0 | 17.8 | 17.1, 16.8 | 17.4 |
| level 6 | 31.9, 30.4 | 28.0 | 30.6, 30.9 | 29.2 |
| level 7 | 47.1, **58.0** | 48.9 | **41.7, 43.1** | 51.5 |
| level 8 | 59.7, **75.6** | 59.0 | **53.6, 51.7** | 68.2 |
| over the border | 71.1 at level 9, 48.2 at level 6 | never | 65.9, 66.7 at level 9 | never |
| falls in all | 1, 4 | 6 | 2, 2 | 10 |

`x_warrior` lost twice to the King, left him, and went into the woods at level 6: that is find 36.

**What a fall costs now.** At a lair he rises outside it and was in the fight again 16 s after; before, 75 to 189 s of walking. In Bristle Hollow, which is no lair, 112 and 118 s from Millbrook. At Bramble Run 45 s, in the woods 30.

**The longest with nothing.** After a boss: from Bristleback's Den to the Honeycomb Cliffs 258 and 262 s, for the river lies between and the bot keeps to the roads, 1300 m; over the fields it is 720 m, whoever swims has 370. Then the way to Lanternroot, 182 to 230 s; from the King back to Grandpa Dunn 178 to 181; from Millbrook to the King 155 to 161. The first way from Hearthglade to Millbrook is still 92 to 94 s.

**His book.** In none of the four hours were there only bosses in it. Once, for `w_warrior` at minute 30.4, it was empty and no sign on the map: 96 s at level 5, for the next open at 6.

**The new tasks on foot.** The round for level 6 is good: truffles, the Hollow and the snoring hill lie together east of Millbrook, 5 to 10 minutes, with a fall in it for three of four. The round for level 5 is not: find 35.

## The bosses, with what he really has

He comes to the King with 352 health at level 6, she with 266 and 281, both with seven to nine potions. They drink one or two in a fight, since the next has to wait a minute, and have four to six left at the end of the hour.

| | Warrior | Magician | Before, both |
| --- | --- | --- | --- |
| King Gloop | `w_` won at the first try with 14 % of his health; `x_` lost twice, the King at 6 and 31 %, won at level 7 with 5 % | both won at the first try, with about 65 and 41 % | 5 of 15 |
| Old Bristleback | both won at the first try, 41 and 47 % | both at the first try, 39 and 41 % | 1 of 14 |
| Queen Honeymaw | `w_` won at the first try, 29 %; `x_` did not come to her | both at the first try, 79 and 54 % | 0 of 4 |

**11 of 13 fights won**, in 48 to 98 s. The King is the hardest of the three now, though he comes first; to the magician the Queen is easy. No boss was led out of his lair any more.

## The finds, the worst first

| | What he meets | Where, picture | Whose |
| --- | --- | --- | --- |
| 35 | **Level 5 is a walk.** 12 to 14 minutes, 9 to 10 of them on ways longer than 150 m, seven times more than a minute with nothing; before the new tasks it was 6 to 8 of 10 to 12. Three tasks lead one after the other to the same Goblin Tors, 340 m there and 340 back: the spoons, the stones, the lanterns; and between them Bergit's sword 436 m to Hearthglade. If the lanterns were given in Millbrook together with the stones, two of these ways would be gone | `w_warrior` from 1155 to 1911 s | Dale |
| 36 | **Who loses to the King at 6 walks into the woods too early.** "Where the Dusk Begins" is given at 6, and Thessaly gives him "Lanterns Gone Dim" (level 8) at once: sprites of 8 and 9 felled him twice in two minutes, he went the 900 m back, and level 7 came at minute 58. Nothing plain of his level is left then, for the ducks open at 7 | `x_warrior` 2644 to 3481 s | Dale: the ducks from 6, or the dimmed lanterns not before 7 |
| 34 | **Bristle Hollow still fells three of four**, now at 6: a boar or a raging one with a wolf beside it, and 112 to 118 s until he is back | `w_magician/197` (355, 888), `x_magician/203` (330, 930), `w_warrior` 2183 s | Curt: the pairs, or the raging boar |
| 37 | **The first boars fell the magician again**, at minute 5.7 and 5.9, in both hours: once from 100 to 47 % in two seconds by two at the gate of Bramble Run, once by the fourth after another | `w_magician/053 054` (107, 1280), `x_magician/054` | Curt |
| 14 | **The road to Millbrook is empty**: 92 to 94 s in which nothing happens, in all four hours. It has a shrine, a chest and passers-by, but nobody speaks to him and nothing comes near | `w_warrior/062-070` | Curt, Dale |
| 38 | **In the Queen's pollen he sees neither the ground nor what is painted on it**, and hardly himself | `w_warrior/327` | Stan |
| 23 | **The red barn stands in the straight way** from the miller to the Humming Meadow, open, and one runs into it. It held two of four players | (143, 928) | Chuck: shut its door, or open the other side |
| 26 | The fence before Grandpa Dunn (126, 880) stops all four who come straight from the square; so do the corner at (135, 916) on the way from him to the square, all four, the one at (128, 936) on the way south, two, and the one before Kester Vane (62, 876), both warriors. The player goes straight where a person might see them | "STUCK" in every `shots.txt` | Chuck |
| 12 | **He hides his own foe** when it is no larger than he: of a boar or a goblin one sees the name. The gold burst of his blow covers both besides. Great ones are seen well | `w_magician/053 087` | Neil (`view.gd`), Stan |
| 5 | A tree between eye and boss hides the boss. Not met in these four hours | `r_magician/293` | Keith |

Smaller: the lamp of the signpost in Lanternroot glares in the corner of the glass whenever he speaks with Thessaly (`x_magician/361`, Chuck). Posy runs about the square while she has a task for him; one has to go after her, a second or two (Dale). A footbridge over the river near (290, 1030) would make one round of the den and the cliffs (Ross, with the next whole bake, if Roland, GD wants it).

## Mended since, seen in these hours

31 the book of bosses, 32 the edge of the lair, 33 the walk after a fall, 11 the names over names, 1 the King can be won. 34 in part: not before 6 now.
Earlier: 2 the first sight, 3 the goblins, 4 he rises in the next town, 6 lanterns, 7 the marsh in the den, 8 the name, 9 the keys, 10 his face, 13 levels on the page, 15 the card, 16 the list of tasks, 17 her thunder, 18 the title, 19 dewcups, 20 "Fallen", 21 the first clothes, 22 the light on his face, 24 signposts, 25 the upper bar, 28 the well, 29 the boar in trees, 30 the cut page. 27 never came again.

## What is good, and should stay

- The first look over the camp, the valley from the road, Millbrook, and the nights with lanterns and fireflies. **Lanternroot by night** at the end of the hour: after an hour of meadows it is another world.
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
