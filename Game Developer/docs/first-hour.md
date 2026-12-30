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
