# The rules: numbers, things, talents, the sheet

Owner: Norm. Code `game/src/rules/`, tables `game/data/` (`abilities classes curves goods items mobs bosses talents trinkets`). All of it pure sums: no figure, no clock. Numbers are first settings, tried by the bot below, felt by nobody.

## Who asks what

| You want | Ask |
| --- | --- |
| a skill as the hero has it now | `Rules.numbers(id)`: talents, trinkets and auras are reckoned in. Never read `abilities.json` yourself |
| its words | `Rules.words(id)`, `Rules.words(id, rank)`; a talent's `Talents.words(id, points)`; a thing's `Items.card(item)` |
| one blow rolled | `Rules.strike(n, whom, dice, part, add, times, sure)` gives `{amount, crit, school}`: talents that hang on whom it strikes (bleeding, slowed, dazed, boss, how hurt he is himself) are in it |
| what of it comes through | `Rules.against(amount, how, src, dst, dice)` gives `{amount, blocked}`: levels, armour, resistance, `guard`, `takes`, shield arm, Steady, Permafrost. For the hero's blows and for those he takes. After it Combat takes off `Unit.shield` |
| one bite of a burn or bleed | `Rules.bite(aura, dice)`, then `against` with `{"dot": true, "bleed": aura.bleed, "school"}` |
| rage | `Rules.rage_swing(crit)` for each swing that lands, `Rules.rage_taken(amount)` for harm taken; ebbing: `classes.json`, `warrior.rage`, times `1 - stats().ebb / 100` |
| his numbers | `Sheet.stats()`; reckoned once until something changes (`Sheet.stamp`) |
| a mob or boss | `Rules.mob(id, level, rank)`: its row with `hp`, `dmg` (one plain swing, before armour, roll it by `spread`), `armour`, `xp`, `coins` |
| the weapon's element | `Rules.element()`: `{}` or its numbers |
| a trinket or potion used | `Rules.use_of(id)`: `wait`, `shared`, `heal`, `mana`, `own` (an aura, whole) ... |
| a talent or trinket Combat plays itself | `Rules.hook(id)`: `{}` when he has it not |
| quests, trainers, prices | `Rules.quest_xp(level, size)`, `quest_coins`, `Sheet.can_learn`, `Sheet.learn`, `Items.price(item)`, `Sheet.buy`, `Sheet.sell(place)`, `Sheet.sell_junk` |

**Quest things** (Dale): write them in `quests.json` under `_things`: `{"id": {"name", "icon", "text"}}`; `Items.make(id)` finds them, 99 to a place.
**For the play words** (Roland, GD): `Sheet.make(name, cls, look)`, `Sheet.set_level(l)`, `Sheet.outfit(level, rarity, two_hands, element)`, `Sheet.learn_all()`.
**Sheet begins by itself** when anybody first asks for it, connects to `Bus.felled` and keeps itself under "sheet". Xp comes from `Bus.felled`; coins and pieces from whoever calls `Loot.roll` once for each fallen one.

## What `numbers` gives

`cost power cast cd shared range min_range min max school crit crit_mult every` (a swing's seconds) and, where the skill has them: `aoe {r, most, fall}`, `lays` (auras for whoever is struck), `own` (auras for himself), `goes {of, every, min, max, r, most, n}` (what goes on by itself after it), `burst {min, max, r, most}`,
`extra {each, most}` (Headsman's Due: each further rage; Discharge: each charge), `jump {n, r, share}`, `gain`, `uses` (how often before he must wait), `heal` percent, `shield`, `under`, `silence`, `breaks`, `charges`, `hits` with `hit_every`, `leech`, `len`, `wide`, `delay`, `more` (Cinderbrand: so many foes besides), `full` (Discharge at five and more).
Auras out of it are whole: hand them to `Combat.lay`. Their fields: `of`, `tick` with `dot` (harm each bite) or `heal_pct` (percent each bite), `bleed`, `slow`, `root`, `frozen`, `stun`, `most`, `armour` (share of armour gone, each stack), `takes {school or "bleed" or "all": share more}`, `guard` (share of harm kept off), `throws`, `shield`, `free` (nothing holds him), `still`, `stats` and `mods` (they work by lying on him: `Sheet` reads the hero's auras).
`Bus.aura_on` and `aura_off` of the hero make the sheet reckon anew; whoever changes stacks or lays one without telling Bus calls `Sheet.stale()`.

## Hooks: what Combat plays itself (Neil)

`Rules.hook(id)`; talents give `v`, `w` and `dmg` where harm is meant, trinkets their own numbers.

| Talent | What |
| --- | --- |
| `weapon_lore` | axes (`Sheet.holds("axe")`): a critical blow bleeds for `w` % of its harm over 6 s; maces: `v` % of blows daze 1 s and strike half as hard again. Swords are reckoned already |
| `gorestorm` | whoever Cyclone Slash strikes gets the aura of Open Wounds, `v` % of the time (if he knows it) |
| `executioner` | a kill: `v` rage; with Headsman's Due also `w` % of the rage it took |
| `red_harvest` | Headsman's Due kills: Cyclone Slash and Skyfall Leap ready, heal `v` % |
| `bloodthirst` | a critical blow heals `v` % of his health |
| `battle_trance` | a critical blow: `v` % chance that the next Crushing Blow costs nothing |
| `frenzy` | a critical blow lays `{"id": "frenzy", "of": 8, "stats": {"swing_haste": v}}` on him |
| `rampage` | each skill that lands lays `{"id": "rampage", "of": 5, "most": 5, "mods": [{"to": "all", "what": "harm", "how": "%", "v": v}]}` |
| `unstoppable` | `v` s after Charge nothing slows or holds him |
| `thorns` | who strikes him by hand gets `v` % of the blow back, before armour |
| `steady` | give `against` the count `near` in `how`; the rest is reckoned |
| `reprisal` | a stopped blow lays `{"id": "reprisal", "of": 8, "mods": [{"to": "w_shield_slam", "what": "harm", "how": "%", "v": v}]}`, gone with the next Slam |
| `aftershock` | Earthshaker leaves broken ground, 7 m, 5 s, `dmg` a second |
| `bulwark` | a stopped blow heals `v` % |
| `static_field` | `v` % chance of a second charge |
| `quicksilver`, `flashover` | after Blink: `v` % faster for 3 s; where he left, `dmg` within 6 m (thunder) |
| `surge` | reckoned by Sheet out of `Combat.charges()` |
| `thunderhead` | Discharge with `Rules.charges_most()` charges: `dmg` more on the target |
| `eye_of_the_storm` | the same Discharge gives back `v` % of the charges |
| `ember_heart` | each bite of a burn: `v` % of his mana |
| `cinderstorm` | Cinderbrand's `more` nearest foes get it too |
| `hot_streak` | two critical fire spells in a row: `v` % chance that the next Fireball needs no casting |
| `flameskin` | who strikes him by hand burns, `dmg` over 4 s |
| `conflagration` | a foe that falls burning: `v` % of its full health as fire within 8 m |
| `heart_of_the_phoenix` | every eighth Fireball: `v` % more, to all within `w` m |
| `permafrost` | reckoned in `against` |
| `icicles` | a Frostbolt leaves `v` icicles; all fly with the next Frostbolt or Ice Lance, `dmg` each |
| `avalanche` | each strike of Blizzard: `v` % chance to freeze (root, frozen) 2 s |
| `absolute_zero` | Frost Ring and Blizzard's end freeze (stun, frozen) `v` s, then burst for `dmg` |

| Trinket's `does` | What |
| --- | --- |
| `gloop_guard` | under `under` % health a shield of `shield_pct` % for `of` s, once in `every` s |
| `silk_web` | every `nth` skill that strikes a foe roots it `root` s |
| `acorn_root` | stands still `still` s: an aura with `harm` % more and `heal_pct` % a second, gone when he moves |
| `draw_in` | the skills in `of` pull all within `r` m to the middle first |
| `prism` | a skill on one foe also strikes the nearest within `r` for `share` |
| `storm_swing` | a swing: `chance` of `dmg` thunder on `most` within `r` |
| `venom` | a critical blow lays a poison (nature): `dot` each `tick` s for `of` s, `most` stacks |
| `wisp` | in battle every `every` s `dmg` nature on his target |
| `rime_mirror` | a blow of more than `over` % health freezes all within `r` for `freeze` s, once in `every` s |
| `pearl` | Discharge heals `charge_heal_pct` % a charge; rage spent heals `rage_heal_pct` % a point |
| `hollow_star` | a skill unlike the last: `harm` % more |
| `night_scale` | a foe falls: `run` % faster for `of` s, the next skill `sure` critical |
| `zite_wave` | a great skill (`numbers.great`) lets out `dmg` (holy) within `r` and heals `heal_pct` % |
| `ember_ground` | Fireball and Earthshaker leave burning ground: `dmg` each `tick` for `for` s within `r` |
| `horseshoe` | after Charge or Blink `run` % faster for `of` s |
| `hydra`, `scarab_brooch` | reckoned here (`bite`, `use_of`) |

| Trinket used (`use_of(id).id`) | What |
| --- | --- |
| `honey_jar` | `heal_pct` % over `of` s; foes within `r` slowed by `slow` while it lies |
| `sands` | every skill whose wait is `under` s or less is ready |
| `volley` | `shots` shots, one each `every` s, `dmg` (fire) within `r` of the target |
| `sprite_dust` | `rage`, or `mana_pct` % |
| `jarls_horn`, `thunder_drum`, `frozen_tear` | lay `own` |
