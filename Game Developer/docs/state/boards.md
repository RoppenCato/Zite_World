# Everything on the glass

Owner: Glenn. Code `game/src/ui/`, pictures `game/ui/`, made by `tools/ui/pieces.py signs.py logo.py`. What others call stands in the head of `ui.gd`: `Ui.say head story prompt number mark plate talk quest shop train ask open shut`.

## How it is measured

The glass is always 900 units high, whatever the screen (16:9: 1600 wide, 3440x1440: 2150), times the size in the settings. What the player needs stands inside `Ui.stage()`, at most 1700 units wide and in the middle, so nothing hangs in the corners of a wide screen. The words are Alegreya for names and Nunito for all else.

## What there is

| Where | File | What |
| --- | --- | --- |
| start | `title make looks hero saves save_tools` | the name over the living world; a hero of a class, sex, skin, face, hair, beard, eyes and name; five places for five heroes, each writes itself |
| while playing | `hud frames bars plates numbers track mini fanfare portrait` | his frame and his target's, auras, boss bar with acts; two bars of 12, casts, swing, charges; names over heads; numbers by school; the tracker; the small map; level and rare finds |
| boards at the left | `character book quest_log quest_page talk shop trainer` | one at a time, beside a board at the right |
| at the right | `bag_board` | the bags, under the small map |
| in the middle | `talent_board map_board beasts` | alone |
| the game stands still | `menu settings saves reports ask over` | |
| under the pointer | `card` | a thing (against what he wears), an ability, a talent, an aura |

A board is a script that extends `UiPanel` (its head says how) and a line in `Ui.NAMES`. Boards ask `Sheet Items Rules Talents Quests Trade Folk Combat` and keep nothing themselves.

- **Pictures**: `Icons.draw(canvas, id, rect)` shows `game/ui/icons/<id>.png` (Percy, AD), else a sign on the colour of its school or kind. (`Icons.get` was not possible: every Godot object has a `get`.)
- **Title**: over the lake of the Crown City from the south, 16:48, the citadel beside the name (`HOUR FAR HIGH ASIDE SWING PACE` in `title.gd`). The eye swings very slowly; it is the only place where it moves by itself. A night lies over the world until all that is to be seen of the city stands (`_stands`, at most 12 s), then it lifts. `boards` looks that nothing stands within 6 m of it.
- **Map**: opens so near that it fills the board, about him, and is dragged; the wheel goes farther, to the whole land, and nearer; to travel it opens on the whole land. A waystone he has not touched is a hollow crystal (`"unlit"`), in the lands he has set foot in (`UiMap.lands`, kept in the save as `lands`; a game from before that: where he knows a hub); the small map shows it wherever it is near. `world/land/map.png` (Ross); without it one is painted from `data/zones.json`. Marks that would lie upon each other are one.
- **Sounds**: `Ui.sound("click")` is `ui_click`. What `Bus` tells of is played by `Score`, never here.
- **Skin, hair and eyes** to choose from: `UiLooks.dyes()`, the hero's own (`Hero.dyes()`, Percy's `models/hero/colours.json`). They are multiplied on his bodies, so the swatches show `UiLooks.shown()`. The made hero wears what `classes.json` gives him first.
- **Level up** (`fanfare`): in a fight at the very top, without its small words, gone after 2.5 s; the words come as lines when the fight is over. While a boss has his bar it waits. Of the trainer it names one thing, a new ability before a higher rank, and how many more; its words break where an open board begins.
- **What stands fast** (`UiHud.fast()`: his quests, the small map, the frames, the bars, a boss's words): a number that rises keeps off it, by the shortest way that is free, and stays on that way.
- **A boss** (`frames.boss()`): his bar at the very top, his acts under it. While it is up no zone's name comes and one that stands goes in 0.3 s, he has no plate, and what he says (`Ui.say("King Gloop: ...")`) stands in a band over the action bars, under the hero's feet. He himself is never covered.
- **In a crowd** no name lies over another (`UiPlates._people`): first whoever has a "!" or "?", then whoever speaks or serves him, then who has a name of his own, last who only walks by (within 9 m); the nearer before the farther. Who gives way fades. Test: `glass only=crowd`.
- **Names over heads** (`plates`) step down from under a zone's name or a level up in a fight; else they go for that while.
- **Faces in the rings** (`portrait`): not the one who runs about, but a body of its own that stands at ease in a small world with its own light. Taken once, and anew only when hat, hair, face, shoulders or chest change. Until it is there the ring shows the sign of his kind (`SIGNS`, by race). Whoever's eyes do not lie on the bone of his head gets a line in `EYES`.
- **One great thing at a time**: what is told (`Ui.say`) stands high in the picture (128 of 900), never in the middle. News of a quest waits while a zone's name or a level stands there; what went wrong does not wait. Names over heads with their bubbles keep out of `hud.lines_area()`.
- **Numbers of harm** rise beside the name of whom they hurt: right, left, farther right.
- **The first keys** (`hud._lesson`): up to level 2, with a foe near: "Tab or a click: choose a foe", then "Right click or 1: strike it"; each until it has been done once. The keys in the words of a quest are Dale's (`<bag>` in `quests.json`).
- **A quest's page** says its level in the colour it has for him, with "hard" (3 over him) or "too hard for you now" (5 over him). It stands beside the bars and reaches down to the foot of the glass (`deep`), so all 180 pages are whole.
- **A card for a thing on a board** (reward, shop, trainer) stands beside the board: `tip.lay(card, by, board)`.
- **Making a hero**: what is missing stands in red under the name (`_lacks`), not in the world. `hud.hush()` clears the glass when he steps in.
- **Bags** (`bag_board`): the main one, and a window without a name for each bag on a peg (`Sheet.windows`), four places high at the most, its rows in line with the main one's, the first peg's nearest; two rows of windows where one is too wide. They keep right of `LEFT_END`, where the boards at the left end, also while those are shut, so nothing jumps. On a small glass the places shrink. The pegs are on the character board: laid on, right click, or let go on himself. Never count on 48: `Sheet.bag.size()`.
- **Scrolls** (`scrolls.gd`, `UiScrolls`): drawn onto a piece, or a right click and then the piece; the pointer carries it (`UiScrolls.place`) as long as there is another of the same; a right click, Esc or a click into the world puts it away. What it fits shines, all else goes dim (`UiScrolls.shown`). It is read for 0.8 s (`READ`), then the dice fall: whoever moves a piece or shuts the board before that keeps the scroll. With one on the pointer what he wears opens beside the bags. The light over the piece is Stan's (`FxBoard`: `scroll_read`, `scroll_took` with its strength, `scroll_lost`), the words of what it gave are ours; within it a second click reads nothing. On the card five round sockets: a golden stone took, a grey cracked one failed, open is free.
- **The green arrow** (`UiCells.arrow`): better than what he wears (`UiBagTools.better`; what takes both hands is held against all that he has in the two). Drawn inside `UiCells.draw_place` when a cell says `up`, which `UiBagTools.cell_of` always does: bags, stalls, the makers, a quest's reward; by `Drops.Names` before the name of a piece that lies there, and at the side where he sees what he got. Never by a cell's signal `draw`: that comes before the cell draws itself, and the arrow lay under it, seen by nobody. `packs only=arrow` looks at the points of the picture.
- **At a stall** each thing in his bags bears a small sign (`sign`): "!" a quest he has asks for it, the hammer, needle or quill of whoever makes something of it for his class, a coin when it is of no use to him. **"Sell 12 things of no use: 340"** at the foot of the stall sells just those with the coin (`UiBagTools.no_use`): materials that are only to sell, and common gear that is not better than what he wears or is for the other class. Kept: all from uncommon up, whatever is used, what will be better at a higher level, what he laid a scroll on. "Sold by you" is the net under it. What the seller says (`words`) stands there only when nothing lies on the stall: a tailor to a warrior.
- **The craft board** (`craft`; once a piece is made only "Wear it" stands there, what a second one needs comes with the next choice): `Ui.open("craft", {"who": "smith" | "tailor" | "scribe", "npc": id})`. A row for each place he wears it, his own level's first, the arrows go to another level and stay at the same place of him; a small crystal: he can have it made now. The tailor has a page of bags; it opens at the best that he can have made now, else the best of his level. At the right the piece on himself over what he wears (`UiHero.show_look(cls, look, items)`), the eye nearer for what is small (`EYE`). Make takes 1.35 s (`SHOWS`, Melvin, SD's sounds go by it); paid is when it shows, so whoever looks at another or shuts the board loses nothing; then the button is "Wear it" (a bag: "Hang it on"). While an open quest wants something made here, the board opens at that. What he lacks is red with a small book; a click on any material opens the Book of Beasts at who drops it, and closing that brings him back here. The rules are `Craft`'s (Norm).
- **Elixirs** are drunk with a right click in the bag or from the bar (`potion:<id>` there, like the potions). On his frame they stand first in the row, for they stay longest; the card says what it does and what is left, a right click there is rid of it.
- **Small words on cards** (`UiCard.item`): beside "Scroll" how often it takes; a material says "For the tailor" only when he makes something of it that this class can use, "For a quest" when he has one that asks for it ("to come" when he has not taken it yet), else "Only to sell" (`UiBagTools.makers`, `for_quest`). **One price** (`UiCard.price`): in the bags what the whole heap brings; at a stall none, its own stands beside it, and the foot says "Click: buy one   Shift: five".
- **The small map** (`mini`): in a town it goes nearer by itself (78 m to its edge, out in the land 130; the wheel changes either). Stalls have their own signs (hammer smith, needle tailor, quill scribe, bottle potions, food, coin the rest: `UiMap.serves`), and signs that would lie on each other are pushed apart (`UiMap.apart`), reckoned on the ground so that they stand still while he walks.
- **Esc** goes back where a board came from (`UiPanel.back`: out of the Book of Beasts to the craft board), else it shuts all.
- **Numbers of harm** never rise into what is told or into a boss's bar (`UiNumbers._top`), and the lanes at the sides keep off the one in the middle by how wide the widest there still is; the newer one gives way to every older one that still stands there (`_gives_way`), so nothing that is being read jumps.
- **A scene has the picture** (`UiHud.still`, now while `DawnScene.phase` is not empty): lines, names of places, finds and banners wait with their time standing, and come when it is over.
- **What can be struck and is no foe** (`UiHud.thing`: whoever has `lives_on`, and the practice post): its name alone, over it and at the top; no level, no life, no face.
- **A skill no trainer has** (`"quest"` in abilities.json; `UiQuestTools.GIVES` says whose it is): the new level says "Emrys Glass in Saffra has something for you" until he has the first of the quests, later "Your little dragon grows"; the spellbook "From a quest: Emrys Glass, Saffra".
- **The quest page**: what he gets is on every page in sight without rolling at 1600x900 (`UiQuestPage.fit` moves the lines closer where it must; `boards only=reward` measures every quest). "Show on the map" opens on the nearest place of what is still open.
- **A quest's page** shows the picture of a thing he is to bring, with a small crystal once he has it.
- **A line that wraps** (`UiPanel.note`) starts at a sensible width: measured with none it broke at every letter, and the board jumped for a frame.
- **Talents** (`talent_board`): an arrow from each one to the one that needs it, gold once it is met. The card of a shut one says all that is missing, in red.
- **Rest**: there is none in this game for now (Roland, GD), so the xp bar shows none.
- **Picture low, middle, high**: `World.set_picture`, at once; the board says "One moment" first.

## The Book of Beasts (Vera)

J, or the claw among the small buttons. `Ui.open("beasts")`; with `{"mob": id}` at one creature, `{"item": id}` at whoever drops a thing, `{"find": "gloves 20"}` at what is searched.

- **A page for each land** that has creatures (eight; nobody is hunted in the Crownlands): creatures by level and the rare one last at the left, bosses at the right with a small skull by the name. It opens where somebody new waits, else at the land he stands in.
- **Night until the first one**: a shape with slow stars in it (`ui/beasts/night.gdshader`). Only the picture is dark: its name, place and level are told from the start, or nobody finds who drops what. The first time the book is opened after he felled one, its colours rise from the feet in a second; until then the small button and the land's name bear a star. Who was looked at is kept in the save (`Save.keep("beasts")`); how many he felled is `Sheet.felled`. Ribbons at 10, 50, 100, 500.
- **One creature** (`beasts_page beasts_stage beasts_figure`): alive, turned by the mouse, a click and it strikes; its line (`data/beasts.json`, one for each), its place on a strip of the map, what it drops out of `Loot.of` for his class: its own things and what it leans to large, the rest small. "Show on the map" is `Ui.open("map", {"mob": id}, "beasts")`: the map rings its grounds, and closing it leads back.
- **Asked for one thing** (`{"item": id}`): who leaves it, each with its place and level. Is it only one, its own page opens at once. There the thing shines among what it drops.
- **The search** knows what people call things (`UiBeastLore.CALLED`); a number is the level of a piece. The nearest to his level first. While he writes the world stands still, or the letters would walk him.
- **The pictures** are files, so that a page is there at once: `tests/beast_pics.gd` takes them, `tools/ui/beasts.py` trims them into `ui/beasts/`. **A new or changed creature needs a new picture**, a line in `data/beasts.json`, and `sh tools/play.sh beasts` says what is missing.

## Keys

`Ui.KEYS` for the boards (C P N B L J M), 1 to = and with Shift for the bars, V names over all heads, F8 a report, Esc: boards, then the target, then the menu. Moving and fighting: `Hands.KEYS` (Neil). All can be bound anew in the settings.

## Tried by

- `W=1600 H=900 MOST=300 T=500 sh tools/play.sh boards C:/folder` (`cls=magician`, `only=bag,talents`): every board with a hero of level 60 of each class: drawn, worn, learnt, bought, sold; a picture of each. Also at 1920x1080 and 3440x1440.
- `saves`: a hero made, left, gone on with. `monkey`: everything pressed at random.
- One board in the game: `sh tools/run.sh play="cls magician; lvl 20; secs 1; board bag; secs 1; snap a" out=C:/folder`.
- `boards`, `packs` and `hands` also run without pictures while somebody plays: `LIGHT=1 FLAGS=--headless W=1600 H=900 T=400 MOST=280 sh tools/play.sh boards C:/folder`.
- `FLAGS=--headless W=1600 H=900 MOST=90 T=110 sh tools/play.sh hands C:/folder`: **the dragging, by real mouse events from pressing to letting go**: book to bar, bar to bar, off the bar, bag to the hero (his places and himself), hero to bag, potion to bar, right click to wear and to sell, a real stall, then sixty wild drags after which nothing is lost. It must run headless: in a window Godot takes the place of letting go from the computer's own pointer, which a test never moves.
- `W= H= MOST=140 T=160 sh tools/play.sh glass C:/folder` (`only=boss,level`, `of=king_gloop,vexweave`): a boss wakes and is to be seen; a real level up in the middle of a fight.
- `W= H= MOST=200 T=260 sh tools/play.sh pages C:/folder` (`only=title,name,words,keys,quests,fallen`): what Ross met in the first hour: words over words, the first keys, every page of a quest whole, the card beside the board, the title before its city.
- `sh tools/play.sh faces C:/folder` (`only=still,mobs,heroes`, `clock=0.5`): every creature, every boss and the hero in every hat on two sheets; his own face does not stir while he casts.
- `W= H= MOST=580 T=600 sh tools/play.sh beasts C:/folder` (`only=lore,open,lands,joy,ones,search,map,save`): the Book of Beasts whole.
