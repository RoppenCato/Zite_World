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
| in the middle | `talent_board map_board` | alone |
| the game stands still | `menu settings saves reports ask over` | |
| under the pointer | `card` | a thing (against what he wears), an ability, a talent, an aura |

A board is a script that extends `UiPanel` (its head says how) and a line in `Ui.NAMES`. Boards ask `Sheet Items Rules Talents Quests Trade Folk Combat` and keep nothing themselves.

- **Pictures**: `Icons.draw(canvas, id, rect)` shows `game/ui/icons/<id>.png` (Percy, AD), else a sign on the colour of its school or kind. (`Icons.get` was not possible: every Godot object has a `get`.)
- **Title**: over the lake of the Crown City from the south, 16:48, the citadel beside the name (`HOUR FAR HIGH ASIDE SWING PACE` in `title.gd`). The eye swings very slowly; it is the only place where it moves by itself. `boards` looks that nothing stands within 6 m of it.
- **Map**: opens on the whole land, the wheel goes nearer. `world/land/map.png` (Ross); without it one is painted from `data/zones.json`. Marks that would lie upon each other are one.
- **Sounds**: `Ui.sound("click")` is `ui_click`. What `Bus` tells of is played by `Score`, never here.
- **Skin, hair and eyes** to choose from: `UiLooks.dyes()`, the hero's own (`Hero.dyes()`, Percy's `models/hero/colours.json`). They are multiplied on his bodies, so the swatches show `UiLooks.shown()`. The made hero wears what `classes.json` gives him first.
- **Level up**: under the top of the glass, lower when a boss's bar is there; gone after 2.5 s in a fight.
- **Picture low, middle, high**: `World.set_picture`, at once; the board says "One moment" first.

## Keys

`Ui.KEYS` for the boards (C P N B L M), 1 to = and with Shift for the bars, V names over all heads, F8 a report, Esc: boards, then the target, then the menu. Moving and fighting: `Hands.KEYS` (Neil). All can be bound anew in the settings.

## Tried by

- `W=1600 H=900 MOST=300 T=500 sh tools/play.sh boards C:/folder` (`cls=magician`, `only=bag,talents`): every board with a hero of level 60 of each class: drawn, worn, learnt, bought, sold; a picture of each. Also at 1920x1080 and 3440x1440.
- `saves`: a hero made, left, gone on with. `monkey`: everything pressed at random.
- One board in the game: `sh tools/run.sh play="cls magician; lvl 20; secs 1; board bag; secs 1; snap a" out=C:/folder`.
- A test's window is out of sight, so Godot does not know where a drawn thing is let go: `carry` in `boards.gd` hands it over by the board's own two functions. **The letting go itself has only been tried so, never by a hand.**
