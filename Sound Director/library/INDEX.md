# The older sounds Robin picked by ear

Baldr's library has 1,300 sounds; hear them all in `C:\dev\Baldr\library\sounds.html`, find and take them with `node tools\fetch-common-sounds.mjs` (its head says how). **Look first in its packs `world/`, `western/`,
`driving/` and `music/`: they are newer than this list and better.** This page keeps what no measure can: which sounds of the 2D Survival game (`survival/`) Robin chose himself.

A **pick** is one he chose by ear; the others were delivered and play, or were never judged. A name ends in a letter for its recipe: `_a` a plain recording, `_v` a layered one, `_b` and on other
candidates. He picked the plain recording nearly every time. What a list calls "Set" is the folder `survival/<set>/`.

## Fighting

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| a light hit on flesh (the slap, skin first) | `hit_w` | flesh | pick (2026-10-20) |
| a heavy hit on flesh | `heavyhit_x` | flesh | pick |
| a club's hit, and heavy | `hit_club_v`, `heavyhit_club_v` | chapter1 | pick |
| a light swing (the swish) | `swing_e` | free | pick (2026-10-15) |
| a heavy swing | `swing_f` | free | pick |
| a weapon's own swish | `swish_seax`, `swish_spear`, `swish_axe`, `swish_club`, `swish_greataxe` | combat | plays |
| a block | `block_a` | free | pick |
| the shield going up | `raise_e` (light), `raise_f` (heavy) | free | pick |
| a parry | `parry` | combat | plays |
| a critical, a guard broken, a stagger | `crit`, `broken`, `stagger` | combat | plays |
| a dash, a hurt grunt, a death, a slam | `dash`, `hurt`, `die`, `slam` | combat | plays |
| a finishing blow, a heavy blow's warning, a perfect parry | `finish`, `heavytell`, `perfect` | combat | plays |
| combo steps | `chain_2`, `chain_3`, `chain_4` | combat | plays |
| a struck beast's pain (boar, wolf, deer, snake) | `pain_boar_w`, `pain_wolf_w`, `pain_deer_w`, `pain_snake_w` | flesh | pick |
| a shield breaking | `shield_break_a` (b, v) | runes | pick (2026-10-24) |

## Abilities and magic (the rune trial; `_v` layered beside each)

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| a war cry, a berserk roar, a last stand | `war_cry_a`, `berserk_roar_a`, `last_stand_a` | runes | war cry pick; others candidates |
| a riposte, a guard break, a blink step, a landing after a leap | `riposte_a`, `guard_break_a`, `blink_step_a`, `leap_land_a` | runes | riposte, blink step, leap land picks |
| a lunge, a whirl, an overhead, a sweep, a slide | `lunge_a`, `whirl_a`, `overhead_a`, `sweep_a`, `slide_a` | runes | overhead pick |
| a twin shot, a pinning shot, a fire arrow | `twin_shot_a`, `pin_shot_a`, `fire_arrow_a` | runes | candidates |
| a rock splitting, stone breaking, a cudgel's thud | `rock_split_a`, `stone_break_a`, `cudgel_thud_a` | runes | stone break pick |
| an axe thrown and caught, a shadow step | `axe_throw_a`, `axe_catch_a` (b), `shadowstep_a` | runes | picks |
| a trap thrown, landing, armed, snapping, a poison pot | `trap_throw_a`, `trap_land_a`, `trap_arm_a`, `trap_snap_a` (b), `trap_poison_a` | runes | picks |
| a rite: an altar laid, a storm gathering and rising, a rune carved, waking, ready, lightning, a small lightning, blood dripping, a sacrifice's stab | `altar_lay_a`, `storm_gather_a`, `storm_rise_a`, `rune_carve_a`, `rune_wake_a`, `rune_ready_a`, `lightning_strike_a`, `lightning_small_a`, `blood_drip_a`, `sacrifice_stab_a` | runes | altar lay, lightning small, rune ready picks |
| a man burning (a loop) | `fire_burn_man_a` | runes | plays |

## The world and tools

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| an axe on wood | `chop_a` | free | pick |
| a pick on stone | `clink_a` | free | pick |
| a tree falling | `treefall_a` | free | pick |
| a log's thud, a box breaking, a wave | `logthud_v`, `boxbreak_v`, `wave_v` | chapter1 | pick ("a nice snappy comforting sound" for the box) |

## Bow

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| a bow shot (a recurve's snap) | `shoot_b` | bow | pick (2026-10-23) |

## Interface

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| a talk window opening, the next line | `talk_open_f`, `talk_next_e` | ui | picks (2026-10-22; from Kenney's RPG Audio, CC0) |
| a book opening, closing, a page turned | `book_open_b`, `book_close_c`, `book_page_b` | ui | picks |

## Boats

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| one oar, a crew's oars | `oar_a`, `oars_v` | ships | picks (2026-10-23) |
| a sail filling, a sail flapping | `sail_fill_a`, `sail_flap_b` | ships | picks |
| a hull creaking (also a chest's lid, a wooden door) | `creak_b` | ships | pick |
| the keel on sand, pushing off | `keel_sand_v`, `keel_off_v` | ships | plays |

## Weather and water

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| rain light, rain, rain heavy, rain on water | `rain_light_a`, `rain_a`, `rain_heavy_v`, `rain_water_a` | weather | play |
| thunder | `thunder_a` | weather | pick (2026-10-23) |
| a gust, a splash | `gust_a`, `splash_a` | weather | play |
| a step on snow, in mud, on wet sand | `step_snow_b`, `step_mud_a`, `step_wetsand_v` | weather | snow pick; others play |

## Fishing (`_b` and `_v` beside most)

| For | Name | Set | Robin |
| --- | --- | --- | --- |
| a cast, the float's plop, a bite | `fish_cast_a`, `fish_plop_a`, `fish_bite_a` | fishing | not yet judged (2026-10-25) |
| the reel (a seamless 2 s loop), a splash (the hook, a run, a fish darting), the line snapping, a fish landed | `fish_reel_a`, `fish_splash_a`, `fish_snap_a`, `fish_land_a` | fishing | not yet judged |

## Robin's own

| For | Name | Set | Note |
| --- | --- | --- | --- |
| his two sword swings (24 kbps MP3) | `swing_light`, `swing_heavy` | robin | his; the source and the licence are his to say |

## Zite's sounds

`zite/` holds a phone board game's: menus, chips, cards, dice, chests, gold, steps (`ui`), a fight with its spells (`fight`, `fight-classes`, `talents`), and attack, hit, death and surge for 58 cartoon creatures. None is judged for
another game yet.
