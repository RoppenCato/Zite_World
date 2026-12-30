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

**Quest things** (Dale): `quests.json`, `things`: `Items.make(id)` finds them (name, icon, text), though they never go into the bag.
**Prices**: a stall asks `Items.price(item)`, four times what it pays (`worth`); at the first levels the rounding makes it a little less or more.
**Trinkets**: nineteen from the bosses, nine from quests (`from`). One he left lying at a quest may fall to him by chance from ten levels after it.
**For the play words** (Roland, GD): `Sheet.make(name, cls, look)`, `Sheet.set_level(l)`, `Sheet.outfit(level, rarity, two_hands, element)`, `Sheet.learn_all()`.
**`Sheet.start()`** at the start of every scene, after `Save.load_settings()` (`main.gd`): it listens to `Bus` and tells Save of "sheet"; called again it changes nothing. A test without the game needs no call: `Sheet.make` does it. Never out of a `_static_init`: Save may not stand yet, and the hero is not saved. Xp comes from `Bus.felled`; coins and pieces from whoever calls `Loot.roll` once for each fallen one.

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

## The chains in the trees

`needs` in `talents.json`: that talent must be full first (`Talents.why_not`), and cannot be taken from while the other stands (`why_stays`). Four or five a tree. The board draws the arrow straight, or along the row and then down: the places on its way must be empty, `rules_check` looks.
An older save whose points no longer stand by the rules gets those points back, the rest stay.

## The tests and the balance bot

`sh tools/run.sh bot=rules_saved`: the sheet through a real save in the game.

`sh tools/rules.sh`: some 46,000 small checks in a few seconds (tables, giving, wearing, full bag, limits, learning, talents, save and load, every thing and every word). `sh tools/rules.sh sim`: the bot, 3 minutes; words after it: `quick mobs trees bosses boss=skarn only=warlord level=30 spell`. A line with `!!` is out of its bounds and the run ends with 1.
It is a fight in sums (`tests/rules_fight.gd`): the same `Rules` as the game, tenths of a second, distances as a number, a sensible order of skills for each tree, ordinary things (white, green, a blue one). No figure moves in it, so it knows nothing of lag, sight, corners or a hand that is slow.
**After a change of abilities, talents or things**: `sim fit`, `sim fitmobs`, `sim fit`, `sim fitboss` work out `mob_hp` and `mob_dps` (curves.json), and each mob's and boss's `hp` and `dmg`, and write them; then look at the tables.

**2026-12-30, with the chains, no fault:**

| Tree | A mob of his level | Health it takes | Fell in 840 | Zithrael |
| --- | --- | --- | --- | --- |
| Warlord | 6.6 s | 23 % | 3 | 182 s |
| Berserker | 7.1 s | 26 % | 1 | 174 s |
| Guardian | 8.4 s | 22 % | 0 | 264 s |
| Pyromancer | 9.9 s | 23 % | 8 | 234 s |
| Cryomancer | 8.2 s | 5 % | 0 | 267 s |
| Stormweaver | 8.0 s | 15 % | 0 | 308 s |

Level 2 in 3 minutes, 10 in 64, 20 in 3.3 hours, 40 in 8.6, 60 in 14.7 (a person is reckoned to fell 58 % of what the bot does, 42 % at the very first).

**Known, and let be:** the cryomancer is hardly touched by a single mob (she slows it and walks), right at the edge of what the bot lets pass, the magicians are far better than warriors against five at once, warriors quicker against one. One mob five levels over him is beaten about half the time by a bot that never errs. A mob five levels under him takes a warrior 4 to 6 blows, a magician 2 to 3. Zithrael is easiest for the guardian (even a careless one wins 8 of 8), hardest for the stormweaver (a sensible one wins 3 of 8, a good one all).
