# Zite World: the game itself

A classic role-playing world for one player on a computer: one land without borders or loading, nine zones, a city in the middle, monsters and bosses in the places where they belong. Two classes, 60 levels. Godot 4.8.

## To play

Double-click **`Play.bat`**. It needs the free Godot program (4.8, godotengine.org): in `engine\` here or one folder up; on Robin's computer it finds the one in `C:\dev\SG 3D\engine`. The first start on a new computer reads everything in and takes some minutes.

**Try it at once.** Double-click **`Try.bat`**: the same game with one button more on the title, "Try a hero". Pick a class, a level, how good the clothes are, and a town or a boss's gate; he stands there with all his skills, his talent points to give, potions, coins and four trinkets. These heroes lie in a folder of their own, so the real ones are never touched.

| Keys | |
| --- | --- |
| **W A S D**, Space, **Q** | run, jump, dodge |
| **Ctrl**, Space in the water | dive, come up: his breath lasts 12 seconds, with Gillwater far longer |
| **Right click** on an enemy | choose it and attack it: in reach he strikes by himself, as often as his weapon lets him; out of reach he begins as soon as you are there. The magician does it with her wand or staff, from afar, between her spells |
| **Left click**, **Tab** | only choose: that one, the next one. An attack that is on goes on with it. **F** turns it on and off |
| Mouse | hold the **right** button and draw: turn him and the eye. The **left** one held and drawn, or the wheel: the eye alone. **Both** held: he runs. The wheel: nearer, farther |
| Either click | on a person: talk. On the fallen: take what lies there, from the moment it falls |
| **1 2 3 … 0 - =** | the skills on the bar; with Shift the second bar. Drag skills onto it from the spellbook |
| **E** | talk, take, open |
| **C P N L M J** | who he is, spellbook, talents, quests, map, the Book of Beasts |
| **B**, **Shift + B** | the bag, all bags. **Shift** over a thing lays what he wears beside it |
| **Z**, **H**, **R** or mouse4 | ride, home to the last hearth, run on by himself |
| **Esc** | lets go of the enemy, then the menu (all keys can be changed there) |
| **F8** | tell of a fault by voice |

**What there is to do:** hunt for gear in five rarities (it flies out of the fallen in the light of its rarity; every boss gives a rare piece or better), 160 quests, 19 bosses in lairs of their own. In each of nine towns a **smith**, a **tailor** and a **scribe**: green gear and bags made from what you bring, scrolls that make a piece stronger (five places on each), elixirs and potions. **The Book of Beasts (J)** shows who drops what and where they live; each is a shape of night until you have felled one. From level 30 the magician can wake **a little dragon** (begin with Emrys Glass in Saffra; `Try.bat` goes straight to the end of it: "Straight to something new"). Sixteen sunken chests lie in the waters. Each land has a weather of its own.

## To work on it

What the game is: `docs/design.md`. Who owns which files and what they promise each other: `docs/contracts.md`. How each part stands: `docs/state/`. What is what in the code: the head of every script says it.

```
sh tools/check.sh                                            every script parses, new files are taken in         after every change
sh tools/run.sh looks="a:80,960,180,6,9" out=C:/folder       a picture: x, z, the way he looks, how high the eye, how far off      W=3440 H=1440 before it: his size
sh tools/run.sh play="lvl 30; learn all; target boar 6; fight 10; snap a" out=C:/folder       a played piece       game/src/shot.gd lists the words
sh tools/play.sh life C:/folder class=magician from=1 to=20  lives those levels by itself and says how it went   (T=900 MOST=880 before it)
sh tools/rules.sh                                            the numbers: items, talents, levels                 `sim`: every class against everything, 3 min
sh tools/all.sh C:/folder                                    every test, played by the real keys
sh tools/silent.sh C:/folder                                 all that goes without a screen, for when somebody plays on this computer
sh tools/take.sh                                             takes what the Art and the Sound Director have delivered
sh tools/team.sh                                             several builders at once, each with a folder of his own
python tools/worldgen/bake.py                                the land made anew from game/data/zones.json        3 min
```

All tests run silent and out of sight and never touch a player's saves. More about them: `TESTING.md`, `docs/tests.md`.

| In `game/` | What |
| --- | --- |
| `src/main.gd` | makes every part and calls each in turn once a frame; `step` is the whole order of the game |
| `src/bus.gd` | everything that happens is told once, here |
| `src/hands.gd`, `hero.gd`, `view.gd`, `src/body/` | what the player wants, how he moves, the eye behind him, his body |
| `src/combat/`, `src/mobs/`, `src/fx/` | the fight; monsters and bosses; what magic and blows look like |
| `src/rules/` | levels, items, loot, talents: numbers without a picture |
| `src/folk/` | people, quests, trainers, sellers, mounts |
| `src/world/`, `shaders/`, `world/` | the land, plants, sky, light, weather; the towns and lairs |
| `src/ui/`, `src/snd.gd`, `src/score.gd`, `src/save.gd` | the glass and the boards, sound, music, saves |
| `data/` | every number and every word that can be changed without touching code |
| `models/`, `sounds/` | as delivered by the studios; origins and licences in `sounds/CREDITS.md` and the studios' notes |

## The packed program

`node C:\dev\Baldr\tools\publish.mjs --to zip --as engine --build` makes `build/Zite-World.zip` (435 MB; about a minute): Godot's own program with the game's data beside it, nothing to install. It is not in the repo. Tried on 2026-12-30: land, boss, city, boards, no faults. The land's pictures (`game/world/land/*.png`) go in as they are (`importer="keep"`), but for `map.png`.
