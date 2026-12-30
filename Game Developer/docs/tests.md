# The tests of this game

How to test, what finds which fault, and the list before anything is shown: `C:\dev\Baldr\testing\README.md`; the skill `test-round`. Here is only what this game has. A new test adds its line the same day. All: `sh tools/play.sh <name> C:/folder [words]`; those marked * run together with `sh tools/all.sh C:/folder`. The head of each script says what words it takes.

| Test | What it looks at | How long |
| --- | --- | --- |
| `sh tools/check.sh` | every script and shader parses; new files are taken in | 20 s |
| `sh tools/rules.sh` | the numbers without the game: tables hold together, items, levels, talents, saves (46,000 looks) | 5 s |
| `sh tools/rules.sh sim` | the balance in sums: six trees from 1 to 60 against mobs and packs (`only=warlord trees`: one of them, talent by talent). Bosses only when named, `sim loot`: what falls. `sim coins`: what an hour brings and what things cost in hours of it. `sim fit fitmobs fitboss` WRITE numbers and refuse without `anyway`: what stands was measured in the real game | 30 s |
| `sh tools/survey.sh C:/folder [tree=warlord area=moonpool]` | **every area, both classes, in the real game**: seconds, health and falls a fight; `python tools/survey.py C:/folder page` makes the table for rules.md of it, `write` puts health and harm of the mobs right (then again, and look) | 25 to 60 min |
| `walk` * | runs, jumps, dodges, swims, comes everywhere, never falls through | 40 s |
| `fight` * | both classes at sixty use every skill; casts broken, bars pressed | 40 s |
| `gifts` * | every talent, trinket and element that changes how something behaves | 1 min |
| `people` * | the first quests by a player's own keys; waystone, inn, mount, falling and rising, a save | 1 min |
| `dawn` | the little dragon's quest and its scene on the Dawn Stair, and every way it can be broken off (`pics=1`: a picture every second and a half) | 3 min |
| `sunken` | three sunken chests, dived to and opened, or those of `of=`; all sixteen take 4 min | 1 min |
| `people passers=all` | who has somewhere to go, in all ten towns by day and night; what the people cost. `T=900 MOST=880` before it. `squares=all`: a sheet of the squares | 8 min |
| `people quests=sunblossom` | every quest of a land that is no boss's (or `quests=sb_ducks,sb_snore`), each by itself, by the keys. `T=900 MOST=880` before it | 2 to 5 min |
| `errands` * | to every person and thing in every town, on foot | 1 min |
| `boards` * | the start screen, every board, drag, wear, learn, buy. Pictures | 1 min |
| `saves` * | saved, left, gone on with; a broken save, one of a newer game | 30 s |
| `sounds` * | every sound is there, opens, and is heard where it should | 30 s |
| `monkey` * | presses everything at random: `minutes=10 seed=3` | 1 min |
| `mobs` | every kind of mob: comes, strikes, uses its special, falls (`who=green_slime,wild_boar`); `stones=1`: from behind the six stones of the Dewdrop Glade: does Tab choose it, does a click wherever it shows, does it come round; `many=5`: five of a kind about him: do at most two aim at once, does each get his turn | 12 s a kind |
| `looks` | pictures of each beside the hero: standing, coming, in the very moment of its blow and of each special, lying. After every drop of creatures: `python tools/mob_figures.py`, then this with `who=` the new ones. `beside=1 clock=10 weather=clear`: one picture of each in its own land with its face to the eye, to be shown | 10 s a kind |
| `camps` | every area and lair on the land: how many, where, coming back; `cost=1`: only what the mobs cost a frame (budget 2.5 ms, 40 near); `ride=1`: a gallop through three lands, whose the longest frames are and which part of the mobs' work (`nomobs=1`: the same without them); `lonely=1`: on every road the longest stretch with nobody within 30 m | 1 to 5 min |
| `bosses` | every boss through all its acts, and home again when one flees (`who=skarn quick=1`); `how=real hand=0.8 n=4`: does a player win, in how long, what hurt him. He has the points of his level in the main tree (`tree=warlord`: another, `tree=none`: none). `how=real potions=0 who=rare_khepri` takes any creature, in its own land, and several at once (`who=drowned_dead+bone_archer`); `under=3`: he is three levels below them (`-2`: over); `gear=real potions=2`: in what he has on when he comes there by playing (Ross's hours), with hands as new as his; `leash=1`: over the edge of the lair, does the boss say so, turn and mend; `adds=1` (or `adds=dragon,elixir,scrolls`): with five sure scrolls on every piece, the elixir of might of his level and, from 30 on, her dawnling | 20 s a boss; real: 20 s a fight |
| `first_bosses` | the first five bosses against Ross's own player (`first_hour.gd`), in what a hero really wears when he comes there, with his points and two potions: `under=1`, `under=-2`, `n=8`, `who=`. The one to turn them by: `bosses how=real` is too kind to a warrior at King Gloop and Queen Honeymaw | 15 s a fight, `FLAGS=--headless` |
| `first_camps` | the errands among the first beasts by Ross's own player, in what he wears for real: `area=bramble_run` or `bristle_hollow`, `cls=`, `level=`, `n=20`, `potions=`, `kills=`. How many errands felled him, who, how many were at him. Runs headless |
| `camp_falls` | how often a place fells him, tree by tree, by Norm's own player: `area=scarab_dunes as=24 trees=warlord,pyromancer fights=70 kinds=1`. Kills, falls, how many were at him at once, whether a second group joined. `lay=1`: only how its groups stand. `rare=1`: the rare one is always there, and what woke it is told. 70 fights are three to five minutes, `FLAGS=--headless` |
| `dawnling` | the little dragon: `pics=1` a picture of each habit as the player sees it; else an evening of play with it (`minutes=60`, headless): roads, fights, a ride, water, Aurenhal, sitting, a boss, a fall, a save. Every frame: before him or his target, in a wall, under the ground, left behind, whom it woke, its share of the harm |
| `tries` | the board of `Try.bat`: all ten towns, nineteen gates and the three new things (a maker, the Dawn Stair, a sunken chest) by its button, both classes, in every weather, dressed, taught, whole, on firm ground (`only=dawn,sunk`; goes without a screen too: `LIGHT=1 FLAGS=--headless W=1600 H=900`) | 1 min |
| `rises` | in each of the nineteen lairs: he walks the last of the way among whoever lives there, falls in the middle and rises outside it, whole, nobody after him; in the open field the town calls him | in three parts at once (`part=1/3`), 3 min each |
| `tomb` | Isolde's tomb of ice stands round him, holds him, breaks under his own blows and lets him go; egg, sapling and crystal stand with their face to him | 20 s |
| `sh tools/folk.sh` | every quest can be done, in order, by both classes; everybody and everything a quest names is there; no way onward hangs on a boss; two plain quests open at every level (7,900 looks) | 10 s |
| `life` | **lives a whole life**: hunts what is of his level, wears, learns, goes on; tells for each level how it went. `class=warrior from=1 to=12 kinds=1`, with `T=580 MOST=560` before it. `tree=warlord`: that tree, played as it is played, and what he pressed. `trees=warlord,berserker,guardian as=24,44,59 taste=15 lives=4`: the trees side by side, a row for each (the magicians' with `class=magician`), 7 to 10 minutes. `taste=10 from=20 to=30`: ten fights in each area of those levels (`area=a,b as=24`). `duel=4v5:goblin_scavenger,goblin_scavenger rank=elite n=20`: just that fight | 1 min a level |
| `pages` | what stands on the glass in the first hour: words over words, first keys, every quest's page whole and with its level, the reward's card, the title. At both sizes | 3 min |
| `hands` | dragging with the mouse, press to letting go, through Godot's own drag (`FLAGS=--headless`) | 30 s |
| `glass` | the glass in a fight with real foes: a boss that wakes is to be seen, a new level in the middle of it; `only=together`: elixirs, a boss who speaks, a level and three pieces that fall, all at once, and nothing lies on another | 1 min |
| `packs` | bags on their pegs, scrolls on a piece, the craft board (every maker in the towns), elixirs, the small map's signs in two towns, what is said of the little dragon (`only=bags,scrolls,craft,elixirs,town,dragon`; without pictures `FLAGS=--headless`) | 30 s |
| `faces` | the faces in the rings: every creature, boss and hat on sheets | 1 min |
| `beasts` | the Book of Beasts: key and button, every land and creature, felled and not, the first joy, search, map, the save. A creature without a picture, a line or a home is a fault, one cut off by the edge of its picture too. Says how long the first opening takes. `T=600 MOST=580` | 2 min |
| `stranger` | the towns as a stranger meets them, by eye: a picture of each step and every word on the boards. `only=millbrook,tibby,bags,others,bookish` a magician of 6, `only=aurenhal,elixir,scroll,piece` a warrior of 22, `only=checks,same,falls` single questions, `only=emrys,wyverns,stair,dawn` a magician of 30 from Emrys to her dragon, `only=home,sells,makers` a warrior of 12 with full bags. `T=600 MOST=400 N=200` | 10 to 70 s each |
| `beast_pics` | takes the pictures for that book, after every drop of creatures; then `python tools/ui/beasts.py`. `who=green_slime` only one, `lands=all` the lands. `T=800 MOST=780` | 3 min |
| `afar` | whoever shoots or casts harms one who stands at its full reach | 1 min |
| `arms` | at a run, with each kind of weapon and with nothing: neither upper arm hangs back more than 22 degrees in the middle of its swing, and his hands are never both behind him (from Skargard, Robin, 2026-12-30: "looks nice now") | |
| `sh tools/run.sh bot=rules_saved` | a hero with everything on him goes through a real save and comes back the same | 20 s |
| `ways` | walks every road and trail on his own legs: where he sticks, swims or falls (`only=dawn_stair` one alone, with its seconds, `back=1` and back again; `edge=828,-384` over the edge of a height, twelve ways: what it costs him) | 5 min |
| `traps` | where one falls in and has no way out, whom nobody can get to, who stands in a wall: every town and lair, or `hub=aurenhal`; judged by a true fall and a true leap (`LIGHT=1 FLAGS=--headless T=600 MOST=580`) | 5 min |
| `quarrel` | the two who quarrel by the road to Millbrook: that neither is hurt, that they keep to their place, that one comes and the other lets him be (`snaps=8` pictures) | 1 min |
| `swim` | who falls into the water of a town: the seconds from every bit of it to a way out from which he gets back to the waystone on foot, then twenty by his own strokes; a fault over 15 s (`hub=gullsrest`, `only=1` the net alone, `all=1` every way out, `trace=1 from=x,z` one swim told) (Chuck) |
| `first_hour`, `beyond` | **be the player**: from the title on (`to=8`: to level 8 and over the border), or a trip of a hero of the right level (`trip=woods`, `city`, `sands`, `marsh`, `peaks`, `coast`, `night`, `dragon`: the three quests of Emrys to the dragon at her side), with his bag, his coins and what the makers could make him; a picture every 17 s and a diary, `shots.txt`. Somebody has to look at them. How, and what they found: `docs/first-hour.md` | 12 to 30 min |
| `steep` | no foothold on ground steeper than about 52 degrees | 1 min |
| `towns` | a ride along the road into each town, in real time: the dearest frames of our own code, by part, with what was made in them, and what came into being too late. `T=1000 MOST=980` before it; `towns=saffra,gullsrest`, `order=1` or `2` (what is first of its kind lies in another town: judge by three), `strict=1` a frame over 8 ms is a fault, `stand=200` he only stands | 6 min |
| `frames` | frame time in every zone, in real time. The card must be free | 3 min |
| `weather` | what each land is dealt in forty hours; how it comes and goes, the rainbow after rain; every kind that a land is dealt, at two places of it: how much of a foe the air takes at 25 m, the worst of sixteen ways he may look; each kind in its own land by day and night: no health lost, a row of four pictures; the sky of the Dawn Stair (`dawn=1` only that). `T=600 MOST=580` before it; `places=0` only the reckoning (20 s, without a card), `kinds=heat,snow`, `cost=1` what each takes of the card's time | 4 min |
| `deep` | under the water, at every land's deepest place by day and night: the light turns when the eye goes under and is the hour's again above, a foe at 25 m is seen, weed and shoals are there, the longest frame while he goes under; pictures before one, upwards and from above. `zones=crownlands,mistveil`, `pics=0`, `cost=1` the card's time below beside above | 1 min |
| `deep_him` | he himself in it: down along the steepest wall near a sunken chest, to the chest until its bubbles come, up through the face; four chests, by day and night, nine pictures each. Does he come there, does the light go over with the eye and back. `of=sunken_goldsands_1`, `hours=12`; without a card only the way: `LIGHT=1 FLAGS=--headless` | 5 min |
| `light`, `fx`, `kit`, `icons` | pictures: the light, every effect, every building, every icon | |
| `report_test` | a voice report from a made voice file, never the microphone | |

A picture of any place or moment: `tools/run.sh looks=` and `play=` (`README.md`; the words stand in `game/src/shot.gd`).

## Frame time

| Date, version | Where | Milliseconds on the card | Note |
| --- | --- | --- | --- |
| 2026-12-30, before the towns | all nine zones, 3440x1440, picture high | 3 to 6 (budget 12) | Keith; other games ran beside it. Our own code 13 to 27 ms near mistveil_view_5: the mobs, given to Curt |
| 2026-12-30, towns, fine turf, soft shadows | 18 places in all nine zones, 3440x1440, picture high | 5.7 to 8.9 (budget 12); dearest moonpool 8.9, emberhall 8.6, elder_grove 8.6; Aurenhal 6.4 | Keith; other games ran beside it. 103 to 158 a second, slowest hundredth 10 to 18 ms; the world's share of our own code 0.3 to 0.5 ms; 4 to 10 M triangles, 820 to 2150 draws |
| the same | three rides at a gallop | 8.0 to 8.4 | 95 to 99 a second, slowest hundredth 17 to 19 ms; one step of 21 ms between lastlight and fallen_abbey each time (11 of it plants) |
| the same day, a little earlier | the start: low, middle, high | 3.3, 4.1, 6.8 | `levels=1` |
| 2026-12-30, light after Percy, AD's list | lastlight, evernight_view_5, stiltmere, mistveil_view_5; saffra and goldsands_view_0 with `weather=sand` | before 8.2, 7.0, 6.9, 6.8; 6.6, 5.9. After 7.0, 6.8, 6.5, 6.8; 5.9, 5.7 | Keith; 3440x1440, high. No worse; the card was not free (other games beside it, and Blender in the "before"), so the small gains prove nothing |

## Rounds

_One block for each hunt: the date, what was tried and how much of it, what was mended, what is left with its owner, **what nobody looked at**._

**2026-12-30, early morning, on 25d45a9 and 665aa92c** (Roland, GD). `monkey` ten minutes of play: no faults. `mobs`: all 56 kinds, rares too, near and from afar: each comes, strikes, uses its specials and falls. Found: a thing without loot of its own (an egg, a tomb of ice) broke `Loot.junk` when it fell without an owner; mended. `Play.bat` from a fresh copy: found that it did not find Godot; mended. Nobody looked at: the last step of `Play.bat` (the game filling the screen, with sound).

**2026-12-30, on 1a56ce56** (Roland, GD). `boards saves gifts people pages walk fight`: no faults. `glass`: in 2 of the first 4 runs the level's banner lay over a name for one look (0.1 s) of about 90; then 8 of 8 runs clean, by the old way of looking as well. Cause not found; the test now says at which moment it is. **`errands` had passed without taking a step**: the ways it walks are written by `tools/places/` into a folder that is not in the repo, and without them it skipped every town and said "no faults". So every earlier "errands: ok" outside Chuck's own folder says nothing. Now a town without ways is a fault.
