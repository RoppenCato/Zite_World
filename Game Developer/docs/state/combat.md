# The fight and the hero in the hand

Owner: Neil. Code `game/src/combat/`, `hero.gd hands.gd view.gd`, `src/body/`; tables `game/data/moves.json` (which movement for which deed). Numbers are asked of Rules and Sheet (`rules.md`), looks of Fx, sounds of Snd.

| File | What |
| --- | --- |
| `combat.gd` | everybody's: harm, heal, auras, falling, targets, who is near; what others may call stands at its head |
| `does.gd` | his side: may he, waits, the press kept 0.4 s, casts and channels, his auto-attack, the ring under the mouse, clicks |
| `warrior.gd magician.gd` | one function for each ability, by its own name; `<name>_beat` and `<name>_end` for a channel |
| `called.gd` | bolts, ground that burns, ancestors, phoenix, ball lightning, orb, the ring |
| `extras.gd` | talents, trinkets, weapon elements that change behaviour; potions, food, trinkets used |
| `heard.gd` | which sound goes with what: his blade by what it meets, loops, wards, ticks, his voice |
| `feel.gd` | the held breath, the sweep of the blade, the eye a little nearer |
| `unit.gd dummy.gd` | the Unit; the practice dummy |
| `body/moves.gd deeds.gd stance.gd` | how it looks on him |

## In every frame

`Feel.flow` (how much of the time goes by in the world) -> the eye turned -> `Combat.tick` (what is due, his hands, cast, swing, called things, auras of everybody, mending) -> hero -> `Mobs.tick` -> `Folk.tick` -> Fx -> the eye placed. `Combat.hero.at yaw dead r tall` are right in every frame. `Combat.clock` stands while a board pauses the game; `Combat.later(secs, func)` goes by it.

## The hand (`hands.gd`, `does.gd` `_hands _click _swing _toggle`)

- **The auto-attack** (Robin, 2026-12-31): a **right click** on a foe chooses it and turns `Does.attacking` on. In reach the first blow falls in the same frame if the weapon is ready, then by its speed; out of reach it waits, without a word, and begins as he is there. He never walks there by himself, and strikes only whom he has chosen. A **left click** only chooses, Tab too; an attack that is on goes on with whomever he chooses next.
- It goes on when his foe falls with the next that already fights him (`lost`, `NEXT`), else it ends. It ends as he lets go (Esc, no target), falls, dives or mounts, and as whom he has chosen becomes a frog (a blow would wake it). A dodge, a cast, a stun, a wall between only hold it up. From the saddle it may be turned on: he is down as he strikes.
- A warrior's ability that harms turns it on (Charge first); a magician's spell does not. While she casts nothing goes off; between spells her wand or staff goes on after `LETS`, and a spell she presses begins in the same frame.
- F, or its place on the bar, turns it on and off (`_toggle`; hammered on, less than 0.8 s between, it stays on); nobody chosen: the nearest within 12 m, the magician's 30. Nobody there: F takes what lies near.
- A left click on nothing, or on somebody too far off to speak to (5 m), lets go of whom he had, never in a fight (mine). On people and what has fallen both buttons do the same; in a fight a living foe under the arrow goes before what lies there (mine).
- A chosen foe has him face it while he stands; with mouse2 held he faces where the eye looks, and the foe as long as he is at it (`engaged`: on, and in reach).
- **What a button is** is judged as it comes up: a click (`QUICK STILL`), or it has turned the eye. A spell's place alone is set down with the press. **Mouse2** hides the pointer with the press and turns the eye and him from the first pixel. **Mouse1** held and drawn, or the wheel, turns the eye alone: he keeps the way he runs, also afterwards, until he steers or takes another key (`Hero._ahead`, mine); it is hidden only once it is drawn. **Both** held: he runs where the eye looks. The pointer always comes back on the pixel of the press. `Hands.mouse` is as the glass counts, `Input.warp_mouse` wants the window's pixels: at 3440 by 1440 one is 1.6 of the other, and that was the arrow that leapt.
- Mouse4 or R: he runs by himself. Under open boards he runs, steers and strikes on (`Hands.holds()`: a button that went down in the world is still held); only a board that pauses lets everything go, and a field one writes in takes the keys.
- **The dodge is Q** (Robin): the way he runs, back if he stands, on the ground only. In its first 0.35 s a foe's blow goes by (told as a miss), and so do his curses and his shoves (`Hero.evades`, `Combat._evaded`); what burns already goes on. It breaks a cast, never a charge. Pressed up to 0.25 s early it is kept. `Hero.dodge_left()`: seconds until the next.
- **A charge goes on through the air** (Robin): out of a jump he comes down on whom he charges; from high up he strikes when he is less than 1.5 m over him.
- `Combat.choose(u)` is a choice by his own hand, and heard; `aim_at` is silent.
- A mere click never has the pointer caught (`Hands._catch`): only what is held longer than `CLICK` or drawn farther than `SLACK`.
- `Combat.attack(true)` turns it on at whom he has chosen, else at the nearest within 12 m; `attack(false)` off. Test `strike` (`only=pointer,blows,comes,whom,ends,wand,talks,runs,dodge,air`).

## For whoever strikes (Curt)

- `Combat.harm(mob, Combat.hero, amount, {"id": "<mob>_<special>" or "swing", "school", "dot", "spell": true (no shield arm stops it), "from": place, "still": true (not felt)})`, before armour. Gives what went through. It lowers hp, sets `dead`, tells `Bus.hit` and `Bus.felled`. In `how` as Bus gives it: `crit miss blocked absorbed raw at way great`.
- `Combat.lay(unit, aura)`: the keys are listed over `lay` in combat.gd: `slow root stun silence frozen dot+tick heal_pct shield guard takes armour throws free still stats mods fear frog more weak less sealed undying gone hidden on_tick on_end fx`. A boss is not stunned, rooted, frightened, frozen or a frog; slows count half.
- `Combat.break_cast(unit, silence)`, `Combat.shove(unit, to, secs, up)` (the hero: stopped by walls, or not at all while nothing holds him; a mob: `shoved` is called), `Combat.throw(unit, from, metres, up)`, `Combat.fell(unit, by)`.
- `Combat.bare(unit)` before a unit's node is freed without falling: its auras and their lights go, nobody is told.
- A mob with `lives_on()` is asked before it falls; true: it goes on.
- Read of a mob: `at yaw r tall level rank armour? resist shield auras cast chest() head() spot(what) in_fight target foe dead`.
- He is missed never, he misses only what is three or more levels above him (5 % a level).

## For the effects and sounds (Stan, Melvin's list)

Ids: the ability's, with `_cast` {unit, to, t, level, school}: at the beginning of a cast, or as the blow begins; `_go` (sound only): thrown; `_fly` {from, to, t, scale}; `_hit` {at, unit}; `_area` {at, r, t, yaw, long, wide}; `_aura` {unit, t} until stopped. Of its own: `m_phoenix_rise`, `m_stormcaller_sky m_stormcaller_hit`, `m_cataclysm_hit` {at, r, school}, `static_charges` {unit, n}, `weapon_flaming weapon_frozen weapon_thundering` {unit} (along his weapon: `unit.spot("weapon")` is its tip, `spot("grip")` its beginning), `quick_aura`, `potion_cast`.
Talents and trinkets: `executioner_aura static_overload_hit cold_blood_aura grounded_aura wild_phoenix_cast _aura _fly _hit dawnling_sunfire_aura sunfire_burn_aura` {unit}; `conflagration_area flashover_area aftershock_area icicle_fly icicles_aura absolute_zero_hit zite_wave_area draw_in_area ember_ground_area rime_mirror_area gloop_guard_aura silk_web_aura prism_fly storm_swing_fly thundering_fly flaming_aura wisp_fly acorn_root_aura honey_jar_area volley_fly volley_hit <trinket use>_cast _aura`.
`Bus.hit` is told for every blow, so sparks and numbers can hang on it: `how.at` (where on the body), `how.way` (from whom), `how.great`, `how.among` (0 the first of several struck at once).

An effect that goes on until it is stopped (`_cast _aura _loop`) is either kept as `aura.fx` (it ends with the aura, also when the aura is laid anew), or played by `Feel.gleam(id, {..}, secs)`. Keep the handle: `later(secs, handle.stop)` alone does not, and the light stays for ever.

## The skills and talents of round 3 (Robin, 2026-12-31; `docs/plans/round-3.md`)

Numbers come from `Rules.hook(id)` (its `aura` is laid as it is), played in `extras.gd` (`first`: before a skill's deed; `gave`: after a blow; `felled`: at a kill). What answers a blow is marked `proc` and nothing answers it.
- **Executioner**: the aura raises the ten main skills by itself (`numbers(id).main`); the first one used takes it off, and all its blows heal him, one number a frame (`_due`). Their keys glow (`Extras.moment`).
- **Bladestorm** (`Warrior._storms`, with Storm of Steel): what holds or slows him falls off; no other skill, no dodge, no jump, no mount until it ends, potions go (mine); he turns wide (`Hero.HEFT`). `Hero.storms`: `bladestorm_loop`, both hands on one great weapon, one turn to a beat; a second one is on his back meanwhile. Storm of Steel ends when pressed again (`Does.STOPS`, not in its first 0.4 s).
- **Warcrime**: `Hero.twin`: a great weapon in each hand, `arms_l` the left one's kind, `grip` then "1h". `Does.off_t off_of` count its own swing; the right goes first when both are ready, and what the left waited is not lost. In `how` such a blow has `off`: by it go element, family, sound, rage and the trail. An effect along the left weapon: `Extras.other()`, a unit whose weapon it is. A second one he may not use hangs on his back (`back2`). Movements (Percy, AD, drop 57): rows `twin` and `swing_off` in `moves.json`: a blow of each hand, `heavy_two_great` with both for the heavy skills and into the ground for Faultline and Worldbreaker; `ready_two_great`, `run_two_great`. A trail for each hand (`Feel.Trail`). Storm of Steel with two: `whirl_twin`.
- **Second Wind**: 60 % slower, which nothing takes off; charge and dodge end it and the healing. He walks as `breathe_walk`, in time with the sound of his breath (`Warrior.BREATHES` 2.4 s).
- **Titan's Wrath**: `Hero.grow`: 1.2 in three surges over 1.25 s, or its light hides the growing; the eye stays where it is.
- **Wild phoenix** (`Called.Wild`), one at a time, gone with its foe or with her. **Sunfire**: `Rules.dragon` is always fire and brings the burn. **Static Overload** takes the leap before its armour (`Does.rolled`). **Grounded** 0.5 s after she stands; casting is standing. **Cold Blood** is only made new.
- **A burn's last bite** is a part of one when it ends between two (`Combat._auras`). **Waits** of `Does.LONG` (2 minutes) or more, trinkets' too, are kept with the save and into another land; the time out of the game does not count.

## For the glass (Glenn)

`Combat.ready(id)` -> `{left, of, can, why, near, charges, glow, on}` (`on`: his auto-attack, a quiet light on its place); `swing()` is for tests, nothing on the glass shows it (Robin, 2026-12-31); `charges()`; `aiming()` (the ability whose place he chooses; then a left click sets it down, a right click lets it be, a second press sets it at his target); `Combat.use(id)` for `"<ability>" "item:<trinket>" "potion:<id>" "food:<id>" "mount:<id>" "home"`. Why he may not: `Bus.refused(words)`. The bars' keys are the glass's (`bar_1` ...). The other keys and the mouse are `Hands`': names in `KEYS`.

## For the people (Dale)

`hero.ride(node, pace)`: the mount goes where he goes, he sits where its `seat` is, `ride(null)` ends it; or `hero.fixed` as before. `hero.rise(at)`, `Combat.rise(at)` (whole again, bad auras gone, tells `Bus.rose`). `Combat.cast_free(id, secs, done, {name, icon, blows})`: the cast bar for what is no ability. A blow takes him off his mount; so does an ability.

## His body and what he wears

`hero.dress_sheet()` (on `Bus.worn`, `Bus.made`) shows what `Sheet.gear` and `Sheet.look` say. Bodies `models/hero/hero_m hero_f`: `body under face_n eyes_n iris_n brows_n hair_n beard_n`; each slot a mesh `<slot>_<m|f>` out of `models/armor/<class>_<tier>`; `models/armor/heads.json` says which hats hide hair or beard. A piece, a weapon or a movement that is not made yet: the nearest lower tier's, the starter's movement. Until the bodies are there he is the starter's hero in a tunic. Colours: `Hero.dyes()` (Percy's `models/hero/colours.json`). Others in his armour: `Hero.another("warrior_08", tall, face)`, `Hero.arm("greataxe_08")`.

**How he moves**: `data/moves.json`, `moves`: `clip` is Percy's movement, `lands` the seconds from the key to the blow, `hits` (top of the file) the second of his clip at which it meets; between them the clip is stretched, after it it goes on at `pace`. `track`: what stands in when his file has no such clip. Stands and loops (`ready_*`, `cast_loop_*`, `charge_run`, `spin_loop`, `leap_air`) are chosen in `Moves.carry` through `hero.hold`. A cape hangs on springs (`Hang.swing_cape`), held off his legs and the saddle. In the water his weapon and shield hang on his back, the orb is put away (`hero._stows`).

**The shield** hangs on the forearm (`Fig._hands`, `arm`; Percy, AD); where that arm is held: `Stance.SIDE ...`, a pose of its own on a mount (`SIDERIDE`). Test `shield` measures how deep it goes into him in each deed; 4 cm, as on the run, is not seen.

**Her soft bones** (Robin, 2026-12-30; Percy, AD's drop 52): `bustL bustR seatL seatR`, a small, quickly damped spring in `Hang.swing_soft`. They feel only a change of pace, never the pace itself, and are still within half a second. Bounds in cloth 8 and 5 degrees; `Hang.firm`, set in `Hero._clothe` by what she wears on her chest, makes them stiffer and shorter: 0 cloth, 0.5 the first two leather tiers, 0.8 plate (mine). Measured by the test `soft`: 6.4 degrees as she sets off in cloth, 1.6 in plate. He has none. How it looks in motion nobody has judged yet.

**Where he finds no foothold**: land steeper than `SLIDES` (52 degrees over 2 m) lets him slide down; he has one low jump there and gets the next on level ground, on a stone, or where something holds him. In the air such a wall stops him. What is built (`Solid`) always holds him.

**What stops the eye**: the ground, houses, and plants-table things at least 2 m wide (cliffs, spires, mesas; `plants.gd _stands`). Trees and boulders thin out before it (`plant.gdshaderinc`), roofs, beams and awnings too (`between.gdshaderinc`, used by `thing.gdshaderinc` for what is built and by `cloth.gdshader`). What is built also thins out within a metre of the eye. It goes in and out softly, never more than `LEAP` metres a second, unless he whips the mouse round.

**Where it stands**: not straight behind him, or he hides whom he fights: for each metre it is off, `View.SIDE` to his right and `View.HIGH` up (up to 11 m), less where there is no room (`_step_aside`, `_shoulder`): it keeps `ELBOW` from a wall beside it. `View.pitch` is only how it begins; after that it is the mouse's.

**With something at his back** (`_rise`): the eye goes up and over him, a hand's breadth before a bare wall (or the foe would sink under his bars), up to `LIFT` over a slope, a rock or a low wall, but only as far back as his head is still seen from there (`_sight`). Nearer than `THIN` he and what he holds thin out (`Fig.melt`; weapons wear `carried.gdshader`), his shadow stays. Close before a high wall he is therefore not in the glass, his foe is. Only height and distance give way: the eye does not tilt.

**Static Charges** (`Does.spark`): a bead each round the hand that casts, thin arcs at hands and staff; they leak away `Does.LEAK` seconds after the fight, and at her fall.

## What springs out of a body (`combat/drops.gd`)

`Mobs.fallen` hands over all that fell: weapons, armour, trinkets, bags, mounts (`Items.flies`) go to `Drops.lay`, the rest stays on the body (`Mob.gift`). The body lies, a beat (`BEAT`; before a legendary one `HUSH` more), then an arc by rarity (`ARC`: 1.2 m and 0.62 s up to 4.8 m and 1.6 s), two bounces, and it turns in its light. A boss's: one after the other in a ring, the best last and on his side. The place is chosen before it flies (`_fits`): level, dry, out of walls and bushes, in sight of the body, to be walked to; if there is none within 13 m it flies to him.

Taken by walking onto it (`TREAD`), E, F when there is nobody to strike, or a click up to 9 m. Bags full: it stays and says so once. Kept with the save ("drops"). Further off than 80 m, rare and better come into his bag as soon as there is room (until then a star on the map); ordinary ones go after 10 minutes at the latest.

Names are drawn by `Drops.Names` under the boards, none over another; while a boss speaks (`UiHud.words_now`) they go over his words. Effects `drop_fly loot_glow drop_taken`; sounds `drop_<rarity> drop_land`, and `loot_<rarity>` as it goes into the bag. To see it: `drop legendary`, `drop epic 6 boss` in play=; Try.bat: the first five he fells give one of each colour.

## What the elixirs do to him (`combat/brews.gd`)

`Extras._drink` lays `Rules.use_of(id).aura` on him whole; elixirs wait two seconds for each other and not for his potions; large and small lift each other. What an aura makes of his body is read off it wherever it counts, by `Unit.times(what)` (all multiplied) and `is_`, and kept nowhere: so a save, a death or the end of it needs nothing.

`size` (Bigly 1.6, Tiny Tea 0.5): `Hero.build`, in about a second; `Hero.grown` is that times what a skill makes of him (`grow`). His figure, his mount, how he swims and wades, the length and the pitch of his steps go with it; his girth against walls does not, or he would grow into one. The eye follows more slowly (`View.tall`, `SLOWLY` of his size a second), with the small one wholly down and half as much nearer, with the large one only a third of the way up and hardly further off, or he would look as before. Beside the large one it stands up to 0.9 m further aside (`BROAD`), or his back hides whom he strikes. `falls` (Feather Fizz 0.2): he falls at a fifth, 2.8 m/s at the most, and may choose where. `light` (Firefly Syrup): sixteen fireflies that fly after him, a warm lamp 2.6 m up for the ground and the wood (14 m, `STRONG`), and one of a tenth for himself: while it lasts he, his gear and his mount lie on a layer of their own (`HIS`), or pale clothes burn white. `seen` (Tiny Tea 0.5): from how far a mob sees him, for the mobs to read. `run` is the sheet's. Test `brews` (`pics=1`; `lamp=2,4,7`: his light so strong, by night); in play=: `give elixir_bigly 1; use potion:elixir_bigly`.

## The potion keys (`extras.gd` `shown many used_up`)

On the bar lies `potion:potion_health` or `potion:potion_mana`: such a key takes the best potion of its sort that he has and may drink at his level, shows its picture (`UiBars.at`; `raw` is what truly lies there) and counts all of its sort that he may drink. A potion he drew there from his bag keeps its own name (`potion:potion_health_1`) and its own number, until the last is gone: then its place becomes the key. Potions and elixirs are drunk in the saddle; for bread and water he gets down, and while he runs he keeps them. Tested in `brews`.

## Under water (`hero.gd` `_dives _breathes _stand`, `view.gd`, `combat/dive.gd`)

In deep water (1.9 m) Ctrl takes him under, Space up again; forward he swims the way he looks (the eye's usual look down on him counts as straight on), at his swimming speed; up and down 2.9 m/s (`SINKS`). Breath 12 s (`dive.breath` in `moves.json`; Roland, GD's number: each of the sixteen chests is within one good dive, the deepest, 26 m, in 8 s; Gillwater is for who wants to look round down there), shown as a ring of ten bubbles at his side, no number; when it is out he rises by himself (`spent`, 3.6 m/s) whatever he holds, and nobody drowns. The aura `gills` (Gillwater) stops the clock. Along the bottom to a shore he comes out on his feet. A save, or being set down anywhere (`place`), finds him at the top with all his breath.

For others: `Hero.it.under`, `Hero.it.below` (0 to 1, gently), `Main.it.view.sunk` (0 to 1: the eye is under water; what is heard grows dull with it). The eye goes through the water's face in `DIP` seconds and stays under with him: nearer, where it is shallow; with a rock at his back it rises over him or stands beside him as on land (on the water's top it does not), and the ring of bubbles never leaves the glass. Sounds asked for, with stand-ins: `dive_in dive_out bubbles swim_under breath_low breath_out hero_gasp`. Test `dive` (`pics=1`, `at=x,z`, `trace=1`: the eye frame by frame; `corners=1`: only whether the eye has room, turned right round by every sunken chest); it also dives to every sunken chest, says how many can be had in one breath, and has to reach the others with Gillwater.

## In deep water (`does.gd` `why_not _dived deep`, `hero.gd` `wields _stows`)

At the surface he fights as on land (Roland, GD): swing, abilities and casts go with the upper body while the legs swim; a cast that needs him still goes while he treads water and breaks as he swims off. What he holds hangs on his back, comes into his hands with the first of a fight, a swing or a spell, and goes back 2.5 s after the last of it; so long he swims with his chest up. Charge and Skyfall (`Does.LEAPS`) want ground where they begin and where they end, and say so: "Not in deep water", "Not into deep water", and a charge "Deep water is in the way"; the bar knows it too (`Combat.ready`). Blink goes along the top of the water from the water, and out on a shore; from the land not into it (mine). What is laid on a place lies on the water, not at its bottom.

Dived he does not fight ("Not under water": attack, abilities, trinkets; potions go), and what he was doing stops as he goes down. Nothing strikes him there: `Combat.harm`, `lay` of what is bad and `shove` from a foe go for nothing and nothing is told of them; what burns or bleeds on him already goes on. That beasts lose him (`Hero.it.under`) is Curt's, `minds.gd`. Test `surface` (`only=fights,skills,leaps,dived`): the same fights of ten against eleven on land and in the Moonpool, every ability in the water, the refusals, the dive.

## The numbers that are felt

| What | Where | Now |
| --- | --- | --- |
| run, back | `Hero.MOVE` | 5.4 (Robin), 3.9 |
| the dodge | `Hero.MOVE.dash DASH_T DASH_WAIT EVADES` | 11.5 m/s falling off over 0.34 s (2.7 m); 3 s wait (Robin); harmless for 0.35 s |
| the auto-attack | `Does.LETS NEXT` | her wand lets 0.35 s go by after a spell; the next that fights him is taken within 8 m, by her within 28 |
| the eye | `Save.settings.eye`, `FARTHEST` | 9 m, 19.5 |
| its place | `View.SIDE HIGH pitch` | 0.12 and 0.10 m for each metre it is off; begins at 0.24 rad down |
| his back to a wall | `View.LIFT THIN ELBOW LEAP` | 1.9 m, 1.4 m, 1.25 m, 10.5 m a second |
| her charges | `Does.LEAK` | 6 s after the fight |
| Bladestorm's weight | `Hero.HEFT` | he changes his way by 7 m/s each second |
| his growing | `Hero.SURGES` | 1.25 s |
| the held breath | `Feel.STOP` | swing 0.040, blow 0.065, critical 0.085, great 0.115 s |
| a click | `Hands.CLICK QUICK STILL SLACK` | under 0.24 s and 14 pixels, or under 0.4 s and 7; held longer than 0.24 s or drawn farther than 7 the right one steers |
| a press kept | `Does.KEPT` | 0.4 s |
| struck while casting | `Does.PUSHED` | 0.35 s back, twice at the most |
| fight over | `Combat.AWAY` | 5.5 s without a blow and nobody after him |

Never: the eye shaking or turning by itself, a flash over the picture (Robin).

## Tried by

`sh tools/run.sh play="cls warrior; lvl 40; gear 40 epic; learn all; dummy 4; target near; rage 100; use w_cyclone; strip c 12,2" out=C:/folder` (words: head of `src/shot.gd`; his looks: `him f hair 2 hair_colour 4 skin 3 face 1`). `sh tools/play.sh fight C:/folder`: both classes at 60, every ability used and looked after (`look=all`, or ids: twelve pictures of each from the side); `gifts`: every talent, trinket and weapon element, and of round 3 that each does no more than it should; `walk`: his feet; `saves`.
`steep` (eight walls jumped at, four hills walked), `eye` (how far off it can be, zone by zone, and what stops it), `hero` (pictures: both classes at 1, 20, 40, 60, run to fall; `rows= lvl= cls= turn= sex=`), `lairs` (pictures: narrow places with the eye as far off as the wheel goes, four ways round; `places= off= down=`), `brews` (every odd elixir), `dive`, `surface` (he fights in deep water), `drops` (200 bodies in all lands and every boss's lair: each piece reached and taken; full bags, a save, going away; `n= bosses=0 pics=1`), `back` (his back to a wall, a trunk, a rock, a corner at thirty places, turned right round: how much of the glass is covered, the largest step of the eye; `only= round=1 at=x,z/x,z who=warrior`), `foe` (pictures: how much of a goblin and a boar is to be seen past him; `ways= near= off=`), `click` (a foe seen through an awning, a tent or a roof is taken by a click).
