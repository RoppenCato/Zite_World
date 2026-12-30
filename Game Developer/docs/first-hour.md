# The first hour, played

Ross, 2026-12-30. The game from the title on, by the real keys and mouse, as somebody who has never seen it and knows the great online worlds. A picture every 17 seconds from the player's own eye at 1920 x 1080; I looked at them on sheets. The player is a bot (`game/tests/first_hour.gd`); where a find may be the bot's own clumsiness, it says so.

| Run | What | How far |
| --- | --- | --- |
| `w2` | warrior, from the title | 33 minutes, level 4, then the goblins felled him again and again |
| `m1` | magician, from the title | 33 minutes, level 5, all tasks up to level 5 done |
| `w3` | warrior, **put into Millbrook at level 4** in the common suit | to level 6, eight tries at the three bosses |
| `g_mag` | magician, **put into Millbrook at level 6** in the common suit | 12 minutes, three tries at King Gloop |
| `n_warrior`, `n_magician` | both once more from the title, on the trunk of 03:45 | to Millbrook, level 3 |

**Level 7 was not reached and no boss fell.** The pictures are not in the repo: `tools/worldgen/out/h/<run>/<number>.jpg` in Ross's worktree. "Now" means seen again on the trunk of 03:45 or later (`n_warrior`, `n_magician`, `g_mag`); the others were seen on the trunk of 02:00 to 03:20.

## The finds, the worst first

| | What he meets | Where, picture | Whose |
| --- | --- | --- | --- |
| 1 | **No boss of the first zone can be won alone.** The warrior (`w3`, level 6, no potion left): eight tries at the three, eight falls after 10 to 43 s, the boss never under 76 %. The magician (`g_mag`, level 6): three tries at King Gloop, falls after 37 to 55 s, he had 67, 52 and 53 % left. Curt's own fair fight (`bosses how=real`: a full suit of the boss's level, all skills, three potions, seven of ten warnings heeded) won **0 of 24**. The best was Old Bristleback with 11 % left. design.md promises "all can be done alone, 60 to 120 s". Curt has a change for it in `w/curt` (12213b6), not landed when I measured: measure again after it. (In that test the magician fell to King Gloop within 1 to 3 s. In the game she stands 37 to 55, so that one line is the test's fault, not the King's) | Gloop Grotto `w3/142 149-151`, `g_mag/059-062 068-072`, Bristleback's Den `w3/131-135`, Honeycomb Cliffs `w3/161-163` | Curt (`minds.json`), Norm (`bosses.json`) |
| 2 | **He wakes with his back to the camp.** His first sight is a tree. Chuck's picture, the path of lanterns to the fire, lies behind him, and so does the first "!", 43 m off. `main.gd` 33 gives `hero.start` the yaw 0 when none is asked for; `zones.json` says 3.14159 and nobody reads it | Now. `n_warrior/006 007` against `009` | Roland (`main.gd`, one line) |
| 3 | **The goblins are a wall at level 4.** Wolves of level 3 and 4 have 40 to 47 health, the goblins beside them, level 5, 168 to 178, and he does about 20 a blow. One goblin costs the warrior a third to a half of his health, the quest wants eight, they come in twos and threes. `w2` fell four times, `w3` three times, the magician at 5 once, and at 6 once more when she only wanted to pass by to King Gloop: the road from Millbrook to him leads through their camp. The bot rests under 55 % and does not eat | Goblin Tors `w2/145-153`, `w3/042-048 056-058 086`, `g_mag/048-053` | Norm (`mobs.json`: hp 1.44, dmg 1.19), Curt (how many) |
| 4 | **A fall costs him a minute and a half of walking, and nobody says why.** He rises at the nearest waystone he has *touched*. Nobody tells him to touch the one in Millbrook, so from level 3 on he rises in Hearthglade every time: 73 s to the goblins, 94 to Millbrook, 154 to Bristle Hollow. My wish: coming to a hub is enough, or Hettie sends him to the stone | `w3/050 059`, `m1/177` | Dale (`stones.gd`) |
| 5 | **Leaves fill the glass**, on the ways and in fights: dark green in front of everything but him. They thin out only in a narrow tube between eye and hero, so whoever strikes him is not seen | Now: road to the glade `n_warrior/018`. Millbrook's apple trees `w2/115`, `m1/110`, `w3/021 022`. In a fight `n_magician/050`, `w3/134` | Keith (`plant.gdshaderinc` 25) |
| 6 | **Rising, he has two great lanterns in his face**, and at night half the glass is yellow. He is put 2.6 m before the stone with his back to it; the eye behind him meets the stone and stays at his neck. Turned to the stone, or eight metres off, it would be right | Now. Hearthglade `g_mag/064`, `w3/051 060 145 165`, at night `m1/178`, `w2/154` | Dale (`stones.gd` `before`, `rise`) |
| 7 | **The marsh begins in Bristleback's Den.** In the midst of the fight the glass says "Mistveil Marshes, Level 32 to 39", over the boss's face. The border of the two zones runs 18 m past the middle of the den; a fifth of its floor is marsh. I tried every hub and area of the world: it is the only one. Asking `area_at` first and taking its own zone mends it for good | `w3/132 134` | Roland (`zones.gd` `at`) |
| 8 | **"A hero needs a name" is not to be seen where he needs it.** He presses "Step into the world" and nothing happens. The words hang in red in the world afterwards, when he has a name | Now. `n_warrior/004`, then `006` | Glenn (`make.gd` 235) |
| 9 | **Nobody ever says a key.** "Open your bag", "Look at your talents", "Find yours and learn something": not which key, nor how to choose a foe. Outside the settings there is no word of it; only `E` stands over people and things. The key could stand in the task: "Put on something new (B)" | Now. `n_warrior/016-030` | Dale (words), Glenn (the key) |
| 10 | **His own face is missing from its frame** in 43 of 122 pictures, always while he runs or fights; the foe's often too. The picture is taken once in two seconds and he has gone on by then | Now. `n_warrior/012 019 063`; foes `w2/091 095`, `m1/076-079` | Glenn (`portrait.gd` `tick`) |
| 11 | **Words lie over words.** The news of a quest, in two or three lines, over the name, the "?" and the bubble of the man he talks to; numbers of harm over the foe's name; the name of an area over Florian | Now: `n_warrior/026 027 035 036`. `m1/028 133 134 176`, `w2/077 095` | Glenn |
| 12 | **He hides his own foe.** The eye stands straight behind him and the foe straight before him: of a goblin or a boar one sees the name and a bit of hat. A little higher, or half a step to the side in a fight, would show both. Great ones are seen well | `w3/044-046`, `w2/124-128` | Neil (`view.gd`) |
| 13 | **Tasks too hard for him, and no word of it.** The page of a task tells no level: "His Slimy Majesty" (6), "The Hollow Is Full" (6) and the goblins (5) are given to him at 3 and 4. The wolf task (4) also marks Bristle Hollow, where the wolves are 5 and 6; the magician believed it, walked 197 s and fell | `m1/091-100`, `w2/076 117` | Glenn (the page), Dale (`quests.gd` 370 `homes`) |
| 14 | **The road to Millbrook is empty**: 94 s in which nothing happens, for both, in every run. Beautiful, but the longest nothing of the hour, and he walks it again after each fall. A beast at the wayside, a wanderer with two words, something that shines | Now. `n_warrior/061-064` | Curt, Dale |
| 15 | **The reward's card covers "Thank you".** He picks a thing, its card opens beside the pointer, down over the button he has to press next | Now. `n_warrior/059`, `m1/058 108 146` | Glenn |
| 16 | **The list of tasks can hardly be read by day**: thin pale words on bright grass, tents and lanterns. "Done: go back to ..." is the faintest of all and the one he needs. By night it is good | Now. `n_warrior/014 031 044 057` | Glenn (`track.gd`) |
| 17 | **Her own thunder hides the magician.** With five charges she is a white-violet ball of light, out of fights too, and it burns on over her when she has fallen and after she has risen | Now. `g_mag/063-065`, `m1/134 140 141 160 161 176-178` | Stan (`book_mage.gd` `_static`), Neil (when it ends) |
| 18 | **The title's first second has no city**: a bare grey hill in steps and a white patch where Aurenhal stands a second later. The title itself is magnificent | Now, both. `n_warrior/001` against `002` | Glenn, Chuck |
| 19 | **Dewcups grow inside bushes.** "Take: Dewcup" stands over a bush, no flower to be seen | Now. `n_warrior/040` | Dale (`finds.gd` `_good`) |
| 20 | "Fallen" is written over the number of his health, and neither can be read | `w3/048 143`, `m1/161 176` | Glenn (`frames.gd` 120) |
| 21 | **The first loot changes nothing one sees.** Boots, jerkin, breeches and mitts of the first tier look like what he has on. The first new thing in his hand comes at level 5: the Sunseed Mace, a sunflower, and the Sunpetal and Meadowguard sets of that level are a joy, so it is only the wait | `n_warrior/027`, against `w3/127` | Norm, Percy, AD |
| 22 | On the board where he is made half of each face lies in olive green shadow; pale skin looks ill | Now. `n_warrior/003`, `n_magician/004` | Glenn (the light) |
| 23 | Grass and flowers grow through the floor of the new red barn north of Grandpa Dunn | Now. 142, 929. `n_warrior/077` | Chuck |
| 24 | Signposts are written on one side; from the other they are bare boards | `m1/153`, `w2/084 121` | Chuck |
| 25 | The upper bar's keys read "s1 ... s=": that they mean Shift is not to be guessed | all | Glenn |
| 26 | Small fences stop him on the straight way to Florian (47, 926) and to Grandpa Dunn (126, 881) | `w2` | Chuck |
| 27 | Not proven: a slime behind the ring of stones neither came to the magician nor could be hit for 43 s (-181, 1283). From the glade's side it did not happen again | `m1/022 023` | Curt |
| 28 | **Millbrook's well hides him.** Before Hettie Plumb, who gives the chief tasks, the eye goes into the well's blue roof: he is not to be seen while he talks. The eye keeps out of what is solid and leaves thin out before it, but the roof is neither | Now. Millbrook, 78, 904. `g_mag/040 041`; its corner in the glass `g_mag/016`, `n_magician/068` | Chuck (the roof solid for the eye) or Neil (`view.gd`) |
| 29 | **The boar stands in trees and stones.** Old Bristleback comes to a halt in the midst of a trunk, his snout before it and his back behind it, or half in a boulder. Everybody is kept only 0.8 m from what is solid, however broad he is (`mob.gd` 264, `minf(r, 0.8)`). His task says "Lead him into the rocks", so one looks closely | Bristleback's Den, 446, 884. `w3/203 204 218 219` | Curt |
| 30 | A page of a task is cut through its last line ("47 experience") and must be rolled, though there is room below | `w3/099`, What the Stones Hum | Glenn |

28 and 29 were found last; by weight they belong after 12. The numbers stay as they are, since others work from them. Dale has mended his part of 4, 6, 9, 13, 14 and 19 (71e0be2); I have not played it since.

## Mended while I played

The hero he makes is now the hero he gets (colours and clothes). The title looks over the lake instead of through leaves. He wakes beside his tent instead of before a tree trunk, only turned the wrong way (2). The tracker says whom to go back to. The first shield is a shield.

Mine: **shards of water lay on dry grass**, flat blue wedges with a white edge, at 41 places of the world (by the pond of Bristle Hollow `w3/078-080`). The water goes on under its shore and came out where the ground behind the bank is lower. 316 m2 of it, now 20; the bake does it by itself from now on (`tools/worldgen/shore.py`).

Mine: the small map drowned in trees; the ways and the clearings now show (`world/land/map.png`, `picture.py`). The land itself was not touched. For the next bake: no path leads from Millbrook south to the Windmill Fields and the Humming Meadow, where its tasks send him; the field is open, so it is only a kindness. And by the Troll Water (-1284, 12; -1044, 132) and in the Moonwhisper (-952, 854) the bank is lower than the river, so that the water ends in a straight cut: the ground must be raised there.

## What is good, and should stay

- The first look over the camp, the valley from the road, Millbrook, and the nights with lanterns and fireflies.
- The words. They are short, funny and clear, and they say where to go.
- The shapes on the ground: seen by day, by night and under a boss, with time enough to step aside.
- The bosses to look at. King Gloop with his crown and all he has swallowed is the best picture of the hour.
- The clothes from level 5 on: the magician in her Sunpetal hat and leaves (`g_mag/057`) is the reward the first hour works for.
- The pace at the start: first slime after 75 s, level 2 after 156 s, new boots, a skill and a talent within three minutes, level 3 after six to seven, Millbrook after nine.

## Times

| | warrior | magician |
| --- | --- | --- |
| first talk | 34 s | 34 s |
| first slime | 75 s | 75 s |
| level 2 | 156 s | about 160 s |
| level 3 | 399 s | 375 s |
| Millbrook | 567 s | 520 s |
| level 4 (`w2`, `m1`) | 1166 s | 1065 s |
| level 5 | not reached from the title | 1454 s |

## Again

`GATE_WAIT=2400 W=1920 H=1080 T=2400 MOST=2370 N=400 sh tools/play.sh first_hour C:/folder cls=warrior until=1800 every=17`; `cls=magician` for her, `from=4` begins in Millbrook at that level. `shots.txt` in the folder says for each picture when, where and what he was about, and notes levels, tasks, falls and every minute in which nothing happened.

# Beyond the first zone

Ross, 2026-12-30, early morning. The same player, the same way: real keys, a picture every 17 seconds. Five short trips of 10 to 15 minutes, each with a hero of the zone's level **put there** in uncommon things of his tier, all skills learnt, talents placed. So these are not hours he has lived: nobody has yet come to level 9, 20, 33, 44 or 56 by playing.

| Run | Who, where | How it went |
| --- | --- | --- |
| `c_woods`, `e_woods` | magician 9, Lanternroot, Hunter's Rise, the Moonpool, Vexweave | 748 and 707 s. One task done, then two. Three falls, then two: two hunters both times, Vexweave (88 % left, then 64) |
| `d_city`, `e_city` | warrior 20, over the bridge into Aurenhal, then Anvilrest and the kobolds | 908 and 929 s, **475 of them in the city**, the second time with the signs on his maps. One task done each, two and one more ready. No fall |
| `c_marsh`, `d_marsh`, `e_marsh` | warrior 33, Stiltmere, Scaleback Huts, Leech Shallows, Sunken Graves | 645, 621 and 671 s. One task done each. Two falls, one, one: once a Scaleback Warrior, three times the Drowned Dead |
| `c_peaks`, `d_peaks`, `e_peaks` | magician 44, Emberhall, Howling Firs, Yeti Terraces, Hrimgar | 755, 728 and 786 s. One task done each. Two falls, two, one. **Hrimgar felled** in `e_` after two and a half minutes |
| `c_night`, `e_night` | warrior 56, Lastlight, Ashen March, Fallen Abbey, Morvane | 735 and 632 s. Two tasks and one. Morvane felled him with 53 % left; in `e_` **he fells Morvane** in 86 s with 24 % left to himself |

`c_` was played before the mends of this morning, `d_` on 1a56ce5, **`e_` on 2bb8878e**, with the measured numbers of Norm, Curt's beasts, Neil's eye, Keith's light and all of mine. Where nothing else is said a find still holds in `e_`. In `c_peaks` and `c_woods` the bot did not know that the upper bar lies on Shift; what it says of her fights there is too dark. The passers-by in the towns, the flags at the city's stairs (B12) and Curt's last numbers for the bosses came after these runs. **Nobody has played** Golden Sands and the Stormbreaker Coast this way, the magician in the marsh and in Evernight, the warrior in the woods and the peaks.

## The fifteen worst

| | What he meets | Where, picture | Whose |
| --- | --- | --- | --- |
| B1 | **With his back to a wall he is gone from his own fight.** The eye is pressed to his neck and he melts away: forty seconds of Hrimgar's boots, no hero, and nothing of the shapes beneath him (**better in `e_`**: there she stays in the picture). By a tree in the hunters' camp it is still so: her own sunflower staff fills the left half of the glass, her hat the right corner. Or the eye stands inside a thing, and one flat colour fills half the glass or all of it: the great bell and a house of Anvilrest while he took two tasks (not met again in `e_`), the mine at Copperdig in a fight | `d_peaks/083-090` (-1396, -878). `d_city/061 062 063` (-847, -25), `086` (-790, 143). `e_woods/029 030` (-750, 1204) | Neil (`view.gd`). Chuck for two of them: the solids of `mine_entrance` cover its mouth and not its hill, `great_bell` has none for its roof |
| B2 | **The city is a walk, not a town.** Of his 475 s there, in both runs, about 400 are the way from one to the next: 43, 74, 70, 74, 83 and 63 s between messenger, stable, bounties, smith and apothecary, up and down the same two slopes, five times a whole minute in which nothing happens. It is lovely to look at once. The stone of the city stands at the very top, so he found it last | `d_city/010-047`, `e_city/010-053` | **Mended in part**: both maps now show in a town who teaches him, sells, keeps the inn, the stable and the bounties (`map.gd`, Glenn's). What is left is the design: the five things of every day round the market, or a second stone there. Roland, Chuck |
| B3 | **The marsh was a meadow.** Yellow-green grass to the knee, where the design has black water and fog | `c_marsh/032 038 051`, now `d_marsh/040 053` | **Mended**, mine. Leech Shallows 29 % water, now 51; Sunken Graves 14, now 36 |
| B4 | **Behind the rails of the city's slopes one fell into a trench 3 m deep and never got out**, and a hole 7 m deep lay behind the gate of Anvilrest | (-82, 95), (-903, -11) | **Mended** (Chuck's `aurenhal.py`, `hubs2.py`). A test finds such places now; there is none left in a town or a lair |
| B5 | **The Drowned Dead fell him in all three runs**, always in the Sunken Graves. In `e_` he had felled two and four archers; then one of them and one archer (36) together took his 1619 in ten seconds: five bolts of 132 to 150, a volley 326, a heave 405, swings 218 and 118. The task wants nine and four | `c_marsh/053-063` (1066, 901), `d_marsh/051-058` (1045, 929), `e_marsh/059 060` (1174, 940) | Norm, Curt: the archer beside him rather than he |
| B6 | **The Yeti's snowball takes 820 of her 2311**, twice in the last 45 s before she fell in `e_`; his swing takes 300. One at a time he goes down now: five of six furs in 160 s, but without a rest between them she is done. Snowmane, the rare one, bit for 942 in `d_` and looked like any wolf; he has a figure of his own since, not met again | `d_peaks/043-053` (-634, -815), `e_peaks/040-051` (-818, -1053) | Curt: a snowball one can see coming. Norm |
| B7 | **Two Goblin Hunters fell the magician of 9**, in both runs at the same camp: their bolts take only 13 to 18 now, but both shoot at once and she has 336. The wolf that felled her in `c_` no longer does. About a minute's walk back | `c_woods/035-043` (-757, 1236), `e_woods/031-036` (-772, 1243) | Curt: the two stand so near that nobody gets one alone |
| B8 | **Too many lines on the ground.** Each Bone Archer lays his own long lines, two archers five of them, across each other, over water and road. Which one comes next is not to be read, so he heeds none | `d_marsh/053 055`, `e_marsh/051-053` | Curt |
| B9 | **Her own ice hides everything.** The pillars stand between eye and foe and fill the glass; leaves thin out before the eye, effects do not | `d_peaks/046 048 049`, `e_peaks/026 044` | Stan |
| B10 | **Orin Nightjar cannot be found.** The tracker sends him to Orin, who stands on the platform in the tree over his head: no name, no sign from below, E speaks to nobody, a click says "Too far away". He can be reached, but nothing says that one must climb | `c_woods/012`, `e_woods/012` (-836, 931) | Chuck (bring him down), or Glenn (an arrow up beside a name) |
| B11 | **Long ways with no living thing.** Castle Rime to the Mirror Lake and on to the giants 116 s; Fallen Abbey to the Observatory 108 s, through the Shattered Gardens. No beast, nobody, nothing to pick up. In `e_` the second is still 104 s: the small map shows foes, but too far from the way to be met | `d_peaks/059-066`, `c_night/058-064`, `e_night/046-053` | Curt |
| B12 | **Things hang right before the eye where he arrives.** The flags of the market, three as large as he, in his first sight of the city's square; a lamp before Tilda; the beams of the watchtower across Runa Snowstep | `d_city/007 012`, `e_city/005`, `d_peaks/037-039` | Chuck; some of it lies ready in his branch |
| B13 | **Three bounties on one board, and all three were Kobold Candlers.** And who had brought a trader his letter got only "Farewell" and had to speak to him again before he saw his wares | `d_city/027`, `033`, `046` | **Mended** (Dale's `bounties.gd`, `speech.gd`): three different ones in every town, seen in `e_city/027` |
| B14 | **The maps lied.** On the small map the city was empty ground, on the great one stood houses that are not there. And the ground of a task was laid on in blue: in the marsh, at the coast and in the snow it looked like a lake | `c_city`, `c_marsh/039` | **Mended**: what is built is drawn as it stands (mine), a task's ground is gold on the small map (`mini.gd`, Glenn's) |
| B15 | **In Evernight all was one violet**: his night armour, the grass, the way, the Shadow Beasts, whom one saw by their name first | `c_night/020 025 049 063`, now `e_night/025 050` | **Better**: the way is lighter (mine), the sky, trees and hills have colours of their own (Keith). A Shadow Beast before the grass still melts into it by day: a rim of light or paler eyes, Percy, AD |

Smaller: five names lie over each other above the stalls of the market (`e_city/005`, Glenn). Philippa Keel at Gull's Rest stands 0.4 m inside something (877.5, -836.8, Chuck). In Stiltmere he can swim under the decks and talk up through the boards (Dale). The great map uses half its board, sea to both sides (`d_city/006`, Glenn). A stone he has not touched yet is on no map, not even in the town he stands in (Glenn).

Mended besides: a task that is done as he takes it is told at once (`speech.gd`). A wall of 5 m where two trails cross in the Trollbridge Pass (-1199, 129): the ways test had walked against it. Seven ends of rivers that hung in the air over lower ground have a bank.

## What is good there, and should stay

- The bridge, the gate and the first square of Aurenhal. The gate of Lanternroot at dusk. Emberhall, Castle Rime, Hrimgar in his hall, the Observatory.
- The bosses speak, and their fights have a shape. Hrimgar against a magician of 44 and Morvane against a warrior of 56, alone, are as near as a fight should be: both go down, and the hero has a quarter to a half left.
- Riding: the moonstag for 660 coins at level 20 is the best thing he buys, and he may ride in the city.
- The words of the tasks, all the way to Evernight.
- The clothes of 33, 44 and 56. One knows the zone by them.

## Again

`GATE_WAIT=2400 W=1920 H=1080 T=1000 MOST=980 N=400 sh tools/play.sh beyond C:/folder trip=woods until=720`; trips: `woods city marsh peaks night`. Places without a way out: `LIGHT=1 FLAGS=--headless T=600 MOST=580 sh tools/play.sh traps C:/folder`, all towns and lairs, or `hub=aurenhal`.
