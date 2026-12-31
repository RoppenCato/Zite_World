# The playtest book

Every round of Robin's play, typed or spoken: his words word for word, what was found, what was done, the rule it left. Newest last. How a round goes: the skills `test-round` and `voice-reports`.
A rule that serves any game goes to `lessons.md` and from there to Baldr (`harvest`).

## Before round 1: what no test can tell

Everything was played by scripts and looked at in stills. Nobody has had the game in the hand, on a full screen, with the sound on. **To look at**, in the order he will meet it:

1. **The start**: `Play.bat`; does the window fill the big screen as it should, and does the picture run smoothly there?
2. **The first steps** in Hearthglade: running, turning, the eye on the right button and the wheel. Too quick, too slow, too near?
3. **The first fight** with a slime: is a blow felt? Can the swing timer be read? For the magician: does a cast of 1.5 s feel right?
4. **The sound**: is a hit too loud beside the music? Which of the songs does he like, which not?
5. **The pace**: level 5 after about 18 minutes, 10 after about an hour, 20 after about three hours. Too quick or too slow?
6. **King Gloop** (level 6, west of the camp): can he be beaten in two or three tries? Are the places shown on the ground early enough?
7. **Falling** at a boss: he rises before the gate. Good, or too kind?
8. **A new ability at 10, 20, 30 ...**: does it make him want the next one?
9. **The talents**: is there a tree he wants to play? Is a point felt?
10. **What drops**: is he glad of a purple one? Too many, too few?
11. **The look**: which zone is the prettiest, which the least?

To see the later parts without playing there first: `Try.bat` ("Try it at once" in `README.md`).

## Round 1, 2026-12-30, 16:42 to 17:46: Zite World from `Play.bat`, version 20e37a29, a warrior

Robin's first hour with it. One picture (the shield lies flat across his front and goes through his hip).

| # | Note (his words) | Found | Done | Who, state | Rule |
| --- | --- | --- | --- | --- | --- |
| 1 | "The shield is turned weird and clips in the character" | The shield was laid along his arm turned a quarter wrong, with its face up | Two lines in `body/fig.gd`: it stands before his forearm, face out | Percy, AD; built, for Robin to judge | a thing held is looked at from the front, the side and behind, at a run and in a blow |
| 2 | "Its hard to see the mouse against the background, it needs to have its own mouse thats a darker bigger color to make it easy to see" | The computer's own thin white arrow | A dark, bigger pointer with a light edge; a sword over foes, speech over people, a glove over what can be taken, a red cross when too far | Percy, AD; Chuck; built, for Robin to judge | none |
| 3 | "Warrior: Instead of autoattacking on target, maybe its better you attack by mouse1, holding or clicking. You can still target and that makes him face the target. Skills should then be activated to use" | Built as in the old games: he struck by himself | Mouse1 strikes, a click once, held on and on; the target is what he turns to. The magician's mouse1 is the wand | Neil; built, for Robin to judge | none |
| 4 | "The map: it needs to open up to a zoomed in view wheen you press M. You should mouse2 to zoom out and mousee1 to zoom in (or scroll)." | M opened the whole world at once | M opens the page of the land he is in; mouse2 or the wheel steps out to the world, mouse1 or the wheel steps in | Vera; built, for Robin to judge | none |
| 5 | "The map: It needs updationg to look a lot better. Its better if its zones like in wow that you click on (and start at the zone you are in when press M). It looks too basic now" | One drawing of the whole world, no pages | Twelve painted pages, the world, the nine lands and Aurenhal, each with a frame of its own; clouds where he has not been | Vera, Ross, Percy, AD; built, for Robin to judge | none |
| 6 | "Health/rage/mana: You should have the health and rage bars like i have it in my Survival game, next to the character." | In the corner | Two bows at his left that go with him, faint when he is whole and calm | Glenn; built, for Robin to judge | what a fight needs stands by the fighter, not in a corner |
| 7 | "Target should get a frame in the middle right, with health and castbar (if its a caster)" | At the top beside his own | Right of the middle: name, level, rank, health, cast, what lies on it | Glenn; built, for Robin to judge | none |
| 8 | "Likewise, buffs should be present under the health somewhere good, and show what they do if you hover over them" | At the top right, far from the eye | A row left of his health, harmful ones red; a card on hovering | Glenn; built, for Robin to judge | none |
| 9 | "When you target a mob there should be a red circle on the ground under it so you see that its targeted. Same with npcs, it should be easy to see you got them highlighted and interact with them" | A thin pale line, lost in the grass | A red ring under a foe, gold under a person, pale blue under a thing; the key's sign beside a person's name | Stan, Dale; built, for Robin to judge | none |
| 10 | "You need to lower damage by like half. Its way too easy to kill things. I killed Dewdrop the pink as level 1. That shouldnt be possible by just spamming, maybe possible by kiting or something but not just tanking it." | The bot had tuned the fights with half his skills unused: a level 1 with all of them did twice the harm. The rare beasts' great blows could be stood through | His harm halved by one figure (`his_harm` in `data/curves.json`). Foes' own health came down by about a quarter (mine), else a fight took 17 to 34 s: now 9 to 17 s for the warrior, 12 to 19 for the magician, and it costs 23 to 43 % of his health where it cost 1 to 26. Rare beasts and bosses are told beforehand and punish who stands: Dewdrop beats a level 1 who only stands in 10 of 10. More experience a kill, so that levels come nearly as fast as before | Norm, Curt; measured by bots, for Robin to judge | a fight is tuned with a player who presses everything he has |
| 11 | "If i charge while i jumped and am in mid air, it doesnt do anything" | The charge asked for ground under his feet | It goes from the air as from the ground | Neil; built, for Robin to judge | none |
| 12 | "The weather: Theres too much pedals blowing, should be maybe half of it at most." | Too many | 40 % of what it was | Keith; built, for Robin to judge | none |
| 13 | "When a mob dies it seems sometimes you can only loot it after some seconds. It should be able to loot instantly (part from weapon/armor drop that needs a second to show)" | The click went to the body's old place, and the loot waited for the fall to end | At once, from 9 m with the mouse and 4.5 m with E | Curt; built, for Robin to judge | none |
| 14 | "Mouse4 should toggle autorun" | Only on R | Mouse4 too; a step back, a new step forward or mouse4 again ends it | Neil; built, for Robin to judge | none |
| 15 | "Holding shift while looking at an item should show the equipped item next to it so you can compare" | Only a line of differences | Shift lays the card of what he wears beside it, better in green, worse in red | Chuck; built, for Robin to judge | none |
| 16 | "There shouldnt drop loot that isnt for your class. So if you play warrior, mageloot shouldnt drop" | Two in ten were for the other class | Only his own class's things fall | Norm; built, for Robin to judge | none |
| 17 | "The questwindow feels a bit out of place, it should be closer to the middle of the screen" | At the left edge, on a very wide screen half a metre away | Beside the middle | Chuck; built, for Robin to judge | a board's place is judged at 3440 x 1440, not only at 1600 x 900 |
| 18 | "The exclamationmark and questionmark art needs updating so it looks more clear and is easier to see" | Thin letters of light | Painted ones with a dark edge, seen to 78 m, on the small map too | Percy, AD; Dale, Glenn; built, for Robin to judge | none |
| 19 | "You should be able to move around while you have map/inventory open, right now it locks my current running" | With mouse2 held the hidden pointer lies in the middle: the board that opened there took the mouse, and the hands never heard the button let go | He runs and steers on under every open board | Chuck; built, for Robin to judge | ask the computer whether a button is held, do not count its presses |
| 20 | "The quests should show further down in the middle so its easy to see (tracking)" | At the top right under the small map | Right of the middle under the target, three at most | Glenn; built, for Robin to judge | none |
| 21 | "B should open the bag, shift+B should open all bags. Tab should open character panel and all bags" | B opened all of them | B the bag, Shift+B all of them; Tab stays the next target (his later word, below) | Chuck; built, for Robin to judge | none |
| 22 | "I want a dodge on ctrl, with 3 sec cooldown" | A roll with 6 s wait | Q, 3 s wait, 2.6 m, nothing hits in its first 0.35 s | Neil, Stan; built, for Robin to judge | none |
| 23 | "I want you to create a html website where I can plan the talent trees and the skills. What I mean: I want to see the talent trees as they are the left side, and on the right side is a copy of it. I can make manual changes to the right side (thats where you find what to change). Same with spells, i see the originals on the left, and a copy on the right where i can make manual changes. So I need to be able to write text there, and also move talents around to change order and dependence. I also need to be able to create new talents. I also need to be able to create new spells, by saying what level, name and describe what it does. When im done making changes i should be able to save it to some file so you can read it and then be able to change things when i ask. If i open the site it should be whats in the game currently so i can keep making updates later." | None | `Plan.bat`; what he saves lands in `docs/plans/talents-and-skills.md` | Hugo; built, for Robin to judge | none |
| 24 | "The mouse also seem to behave a bit weird. In wow you play mainly by mostly holding mouse2 and steering the camera while moving. It seeems the arrow moves around a bit when i go in and out of mouse2 (like it teleports)" | The place where the pointer was hidden was kept in one measure and given back in another: at 3440 x 1440 1.6 to 1 | It comes back to the same point | Neil; built, for Robin to judge | a pointer's place is tried at his screen's size |
| 25 | "There should be mounts at 20, 40 and 60. Being faster and cooler at 40 and fastest and coolest at 60" | One mount at 40 | Moonstag at 20, Emberlion at 40, Starwyrm at 60: 60, 100 and 150 % faster, a letter and a quest each | Dale, Percy, AD, Stan, Melvin, SD; built, for Robin to judge | none |
| 26 | "The female character should have a thicker behind and bigger breasts. Work on the breast jiggle physics." | Slim in the first drawing | A fuller figure, all fifty suits fitted to it, dressed as before; bust and seat follow her steps softly, plate holds them firmer | Percy, AD; Roland, GD; built, for Robin to judge | none |

**Afterwards, in the chat (Robin, 2026-12-30), about 21 and 22:** "Actually let target be on Tab, skip the tab opens bboth character panel and bags. Q for dodge instead of ctrl."

## Round 2, 2026-12-31, 00:45 to 00:54: Zite World from `Play.bat`, version c2ba6065

| # | Note (his words) | Found | Done | Who, state | Rule |
| --- | --- | --- | --- | --- | --- |
| 1 | "I think you missunderstood the swingtimer thing. I dont want that visually. I think we actually go with the normal world of warcraft combat. So you autoattack (with hidden swingtimer, based on speed of weapon) if you rightclick a target and are in melee range. If you rightclick and are outside melerange but go inside you should start autoattacking." | Mouse1 struck, and an arc beside him showed the swing | A right click on a foe begins the auto-attack; out of reach it waits and begins as he gets there; it goes by the weapon's speed, and nothing on the glass shows the timer. A left click only chooses, the left button drawn turns the eye, both run. The magician's goes on between her spells | Neil, built (2a4f9d01) | _none_ |
| 2 | "As a mage your autoattack is instead from wand or staff. Wand is faster but do less damage, staff is slow but does more damage. They both do way less than spells tho." | Both shot already: the wand every 1.8 s, the staff every 3.0 | A staff's shot every 3 s is twice a wand's, the wand shoots every 1.8 s. By itself the staff does about 18 to 20 % of what her basic spell does in the same time, the wand 15 to 17 % (mine); the card says how much. Honeymaw, Vexweave and King Gloop made fair again for the weaker shot | Neil, Norm, built (4e202b9a) | _none_ |
| 3 | "Also, looks like attack animation changed? maybe because you switched away from autoattacking. It should look like from the 3D survival game animation when attacking. (unless this looks better, try what looks best)" | They were the same as in the first version: Percy, AD's own, which move the arm only. The survival game's lay in the code and only stood in where one was missing | The survival game's blows for sword, axe, mace, greatsword, greataxe and great mace; the shield held 5 cm farther out in them | Roland, GD; built, for Robin to judge | film the older one beside the newer before the older goes |

**To look at next time**, in the order he will meet it: 1. A short stroke with the right button over a foe: does it begin an attack he did not want? 2. The new blows one after another in a long fight. 3. The new sounds of swing and hit (drop 17), which nobody has heard in the game. 4. Tab, Q and the dodge's 3 seconds.

_A round with nothing to mend is written too: "all six work well" makes six numbers felt._

## Round 3, 2026-12-31, 11:45: his plan for the talents and the skills, from `Plan.bat`

His words: "I change lots of talents and skills. Also i change the word "harm" to "damage" so keep that in mind if i missed any. In general, skills/spells should scale with the weapon equipped, so that it does better damage with a better weapon."

71 wishes, word for word in `docs/plans/talents-and-skills.md`; what we make of them and who does it: `docs/plans/round-3.md`.

Built the same day (Roland, GD), word by word against his plan; what was ours to choose stands in `round-3.md`. During the work he said: "dont do too much work, you dont have to do lots of testing etc. I want you to fix the things and get done faster, rather than work too long." So the boss tables were stopped halfway and no pictures of the running game were taken.

**To look at next time**
1. **Titan's Wrath**: does he see himself grow now? (He had grown by 45 % before, in 0.3 s behind a column of light.)
2. **Bladestorm**: strong and heavy enough, is it seen what it reaches? 40 % weapon damage each half second (mine).
3. **Warcrime**: do two great weapons feel heavy? Second weapon 35 % (mine).
4. **A better weapon**: is it felt at once on the cards and in the fight? 50 to 62 % of a skill hangs on the weapon now, 31 to 42 before.
5. **The early bosses for a magician**: 17 to 36 % shorter with Quick Spark's five points. Too easy?
6. **Mawgrim and Skarn for a magician who is new to them**: the computer lost four of four. Too hard?
