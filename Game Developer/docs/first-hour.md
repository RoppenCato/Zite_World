# The first hour, played

Ross, 2026-12-30, morning. The game from the title on, by the real keys and mouse, as somebody who has never seen it and knows the great online worlds. A picture every 17 seconds from the player's own eye at 1920 x 1080. The player is a bot (`game/tests/first_hour.gd`). **Only what is still true stands here**; what was mended is named at the end. The numbers of the finds are the old ones, since others work from them.

| Run | The player | Trunk |
| --- | --- | --- |
| `q_warrior`, `q_magician` | as in the night: never buys, never dodges | 8ec5d5ea |
| `r_warrior`, `r_magician` | sells his junk, buys clothes and potions with his own coins; she also dodges | the same |
| `s_warrior` | buys and dodges | the same |
| `t_`, `u_`, both classes | and strikes a boss's helpers first, and stays in the lair | the same |
| `v_warrior`, `v_magician` | the same hand, on to level 8 | 30ca8aba, with Curt's archers and pairs |

The pictures are not in the repo: `tools/worldgen/out/h/<run>/<number>.jpg` in Ross's worktree.

## Times, in minutes

| | warrior `v_` | all six warriors | magician `v_` | the four who buy and dodge; `q_` |
| --- | --- | --- | --- | --- |
| level 2 | 2.6 | 2.5 to 2.6 | 2.4 | 2.4 to 2.5; 2.5 |
| level 3 | 6.4 | 6.3 to 6.6 | 6.1 | 6.1 to 7.5; 7.2 |
| Millbrook | 9.8 | 9.3 to 10.0 | 9.4 | 9.4 to 11.8; 11.8 |
| level 4 | 12.3 | 12.1 to 13.4 | 12.7 | 12.7 to 14.7; 16.4 |
| level 5 | 17.8 | 16.9 to 21.1 | 17.4 | 17.4 to 21.4; 24.4 |
| level 6 | 28.0 | 28.0 to 30.2 | 29.2 | 29.1 to 35.2; 49.6 |
| level 7 | 48.9 | 48.9 to 63.2, three of them | 51.5 | 44.2 to 63.3, three of them; not reached |

**Falls before level 6.** Warrior: none or one an hour (a Giant Bee, a Meadow Wolf twice, a Raging Wild Boar). Magician: `v_` one, `r_` two, `u_` two, `t_` four, `q_` eleven. By whom: Wild Boars of Bramble Run, the wolves and boars of Bristle Hollow, a Giant Bee; in `q_` five more at two bosses.

**The longest with nothing.** On the first way the road from Hearthglade to Millbrook, 94 to 98 s, in every hour. Over all, the ways back to a lair after a fall: 167 s to King Gloop, 182 to 189 to Queen Honeymaw.

## The bosses, with what he really has

He comes with 340 to 360 health at level 6, she with 250 to 270, two or three pieces of tier 1 among those of tier 0, and as many potions as the coins allow: one to five the first time, mostly none from the third on.

| With the good hand (`t_ u_ v_`) | Warrior | Magician |
| --- | --- | --- |
| King Gloop, hero of level 5 or 6 | 1 of 6; else 26 to 52 % left | 2 of 5, once at level 5; else 4, 5 and 12 % left |
| King Gloop, hero of 7 or 8 | 1 of 3; else 10 and 5 % left | 1 of 1 |
| Old Bristleback, hero of 6 | 0 of 6; 10 to 33 % left | 0 of 4; 54, 40, 28 and **0** % left |
| Old Bristleback, hero of 7 | 1 of 2; else 24 % left | 0 of 2; 47 and 41 % left |
| Queen Honeymaw (`v_` alone) | 0 of 1; 19 % left | 0 of 3; 54, 31 and 19 % left |

Who does not strike the helpers, or lets himself be drawn out of the lair, **never won**: 0 of 16 against the King, 0 of 15 against the boar. Curt's own table (`docs/state/mobs.md`) is for a full suit, three potions and the boss's level.

## The finds, the worst first

| | What he meets | Where, picture | Whose |
| --- | --- | --- | --- |
| 31 | **From level 6 on there is nothing in his book but three bosses, and he is not yet up to them.** That is minute 28 to 30. What follows in every hour is 20 to 35 minutes of falling, walking back and hunting without a task until level 7. And **the way into the next zone hangs on it**: "Where the Dusk Begins" (`sb_dusk`) is given only after Old Bristleback has fallen, whom nobody felled at level 6 in 23 tries. One or two plain tasks for level 6, and the dusk given after "What the Stones Hum", would close the hole | `r_warrior` from 1930 s on, "NO QUEST" at 3618; `u_warrior` at 3176 | Roland (the design), Dale (tasks), Curt or Norm (the numbers) |
| 32 | **A boss who is led out of his lair is whole again on the spot, and nobody says why.** 20 m beyond its edge, after four seconds, he has all his health, says his first words anew and fights on, every five seconds again, for he can be struck on his way home. A magician who steps back from his shapes comes there by herself: King Gloop had 53 % left and was whole again, and she fought him for six minutes; Sekhar from 43 to 97 %, six times "The sand goes still". A word on the glass as he turns, and nothing that can hurt him until he is home | `r_magician/282-352` (-368, 1264), `q_sands/091-099` (1442, 250) | Curt (`boss.gd` `tick`, `struck`, `gives_up`) |
| 33 | **A fall at a lair costs up to three minutes of walking**: from Millbrook 87 s to the boar, 182 to the Queen, 167 to the King; from Hearthglade 75 to the King, 138 to the Queen. Nothing happens on these ways, and he goes them five to ten times | `s_warrior` 2961 to 3455 s | Roland: a stone nearer to the lairs, or he rises at the lair's gate |
| 34 | **Bristle Hollow fells whoever comes at 5.** "The Hollow Is Full" says level 6 and is given to him at 5; wolves, boars and a raging one, two at a time, a fall in 6 of 11 hours | `r_magician/172` (333, 927), `t_magician` 1739 and 1844 s | Dale: not before 6; or Curt |
| 14 | **The road to Millbrook is empty**: still 94 to 98 s in which nothing happens. It has a shrine, a chest and passers-by now, but nobody speaks to him and nothing comes near | `v_warrior/065-069` | Curt, Dale |
| 23 | **The red barn stands in the straight way** from the miller to the Humming Meadow, open, and one runs into it: roof and wall fill the glass, flowers grow through its floor, and there is no way out at the back. It held 6 of 11 players, one for more than a minute | 142, 929. `q_warrior/075 076` | Chuck: shut its door, or open the other side |
| 26 | The fence before Grandpa Dunn (126, 880) stops who comes straight from the square, all 11 players; the ones at (109, 937) and (128, 936) on the way south 10 and 5. The player goes straight where a person might see them | `q_warrior`, "STUCK" in every `shots.txt` | Chuck |
| 12 | **He hides his own foe** when it is no larger than he: of a boar or a goblin one sees the name. The gold burst of his blow covers both besides. Great ones are seen well | `q_warrior/054`, `r_warrior/145 146` | Neil (`view.gd`), Stan |
| 11 | **Names lie over names** where passers-by stop beside somebody with a task: "Forester" and "Mushroom Picker of Hearthglade" over Odrin, "Weaver" over Dovey | `q_warrior/014 030` | Glenn (`plates.gd`): the one with a task first, the others fainter |
| 5 | Leaves no longer fill the glass, but a tree between eye and boss still hides the boss | `r_magician/293` | Keith |

## Mended since the night, seen in these hours

1 in part (the King can be won), 2 the first sight, 3 the goblins, 4 he rises in the next town, 6 lanterns, 7 the marsh in the den, 8 the name, 9 the keys, 10 his face, 13 levels on the page, 15 the card, 16 the list of tasks, 17 her thunder, 18 the title, 19 dewcups, 20 "Fallen", 21 the first clothes, 22 the light on his face, 24 signposts, 25 the upper bar, 28 the well, 29 the boar in trees, 30 the cut page. 27 never came again. Two boars at the gate of Bramble Run (107, 1275) felled the magician at minute 5.6 in four hours of four; after Curt's change of the pairs not, in one.

## What is good, and should stay

- The first look over the camp, the valley from the road, Millbrook, and the nights with lanterns and fireflies.
- The words. They are short, funny and clear, and they say where to go.
- The pace until level 6: slime after 75 s, new boots, a skill and a talent within three minutes, something new to wear every few minutes.
- **King Gloop.** She won with 14 of 250 health left, with his pieces about her and the crown falling at dawn (`t_magician/199-216`). The warrior felled Old Bristleback with 44 of 363 (`v_warrior/378 379`). A boss lost by 4 % makes one go again.
- Coins matter: clothes and potions bought in Millbrook are the difference between 11 falls and 2.

## Again

`GATE_WAIT=2400 W=1920 H=1080 T=3500 MOST=3480 N=600 sh tools/play.sh first_hour C:/folder cls=warrior to=8 until=3900 every=17`; `cls=magician` for her, `shop=0` buys nothing, `from=4` begins in Millbrook at that level. `shots.txt` in the folder says for each picture when, where and what he was about, and notes levels, tasks, falls, what he bought, and at the end the longest stretches with nothing.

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

| | What he meets | Where, picture | Whose |
| --- | --- | --- | --- |
| B16 | **Who falls into the harbour of Gull's Rest does not come out.** The quay is sheer, with rungs drawn on it that nobody can climb. He fell in between the lighthouse and the pier, spoke to Bess Goodwater from the water beneath her boards, and swam about for 90 s until he found the beach in the north | (884, -830) to (898, -895). `q_coast/014-022` | Chuck: a stair or a slip in the quay, by the pier |
| B1 | **With his back to a wall he is gone from his own fight.** By a tree in the hunters' camp her own staff fills the left half of the glass, her hat the right corner; in the mine at Copperdig one flat colour fills it. Not met at the coast or in the sands | `e_woods/029 030` (-750, 1204), `d_city/086` (-790, 143) | Neil (`view.gd`); Chuck for `mine_entrance`, whose solids cover its mouth and not its hill |
| B2 | **The city is a walk, not a town.** 400 of his 475 s there are the way from one to the next, up and down the same two slopes. The maps now show who is where; what is left is the design: the five things of every day round the market, or a second stone there | `e_city/010-053` | Roland, Chuck |
| B9 | **Her own ice hides everything** in the peaks: the pillars stand between eye and foe. In the sands, at 26, one saw Sekhar well through it | `e_peaks/026 044` | Stan |
| B10 | **Orin Nightjar cannot be found.** The tracker sends him to a man on a platform in the tree over his head: no name, no sign from below | `e_woods/012` (-836, 931) | Chuck, or Glenn (an arrow up beside a name) |
| B17 | **Wreckers' Beach is a lawn**: tents, wreck and pirates on a flowery meadow, the sand a strip in the north | (660, -870). `q_coast/041` | Mine. The sand is in `paint.py` and tried in the game; **it comes with the next bake**, for the baked files are not committed for one place |
| B12 | Things right before the eye where he arrives: a lamp before Tilda, the beams of the watchtower across Runa Snowstep. The flags of the city are gone since; these two I have not seen again | `d_city/012`, `d_peaks/037-039` | Chuck |

Smaller: the signpost south of Saffra (911, 119) is bare (`q_sands/062`, Chuck). Philippa Keel at Gull's Rest stands 0.4 m inside something (877.5, -836.8, Chuck). In Stiltmere he can swim under the decks and talk up through the boards (Dale). The great map uses half its board, sea to both sides (Glenn). A stone he has not touched yet is on no map, not even in the town he stands in (Glenn).

Mended since: B3, B4, B13, B14. **Mended and not played by me since:** B5 to B8 and B11 (Curt, 1cca7377), B15 (Percy, AD, 8982e109).

## What is good there, and should stay

- The bridge, the gate and the first square of Aurenhal. The gate of Lanternroot at dusk. Emberhall, Castle Rime, Hrimgar in his hall, the Observatory. Saffra by its pool. The Black Wake: the galleon behind Dreadmoor, and his lines across the whole deck.
- The bosses speak, and their fights have a shape.
- Riding: the moonstag for 660 coins at level 20 is the best thing he buys, and he may ride in the city.
- The words of the tasks, all the way to Evernight. The clothes: one knows the zone by them.

## Again

`GATE_WAIT=2400 W=1920 H=1080 T=1000 MOST=980 N=400 sh tools/play.sh beyond C:/folder trip=woods until=720`; trips: `woods city sands marsh peaks coast night`. Places without a way out: `LIGHT=1 FLAGS=--headless T=600 MOST=580 sh tools/play.sh traps C:/folder`, all towns and lairs, or `hub=aurenhal`.
