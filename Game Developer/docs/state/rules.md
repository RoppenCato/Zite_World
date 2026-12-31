# The rules: numbers, things, talents, the sheet

Owner: Norm. Code `game/src/rules/`, tables `game/data/` (`abilities classes curves goods items mobs bosses talents trinkets`). All of it pure sums: no figure, no clock. The numbers of classes, curves and mobs are measured by a bot in the real game (below), felt by nobody.

## Who asks what

| You want | Ask |
| --- | --- |
| a skill as the hero has it now | `Rules.numbers(id)`: talents, trinkets and auras are reckoned in. Never read `abilities.json` yourself |
| its words | `Rules.words(id)`, `Rules.words(id, rank)`; a talent's `Talents.words(id, points)`; a thing's `Items.card(item)` |
| one blow rolled | `Rules.strike(n, whom, dice, part, add, times, sure)` gives `{amount, crit, school}`: talents that hang on whom it strikes (bleeding, slowed, dazed, boss, how hurt he is himself) are in it |
| what of it comes through | `Rules.against(amount, how, src, dst, dice)` gives `{amount, blocked}`: levels, armour, resistance, `guard`, `takes`, shield arm, Steady, Permafrost. For the hero's blows and for those he takes. After it Combat takes off `Unit.shield` |
| one bite of a burn or bleed | `Rules.bite(aura, dice, part)` (part: the last bite of a burn that runs out between two, seconds since the last one / `tick`), then `against` with `{"dot": true, "bleed": aura.bleed, "school"}` |
| rage | `Rules.rage_swing(crit)` for each swing that lands (`Rules.rage_swing(crit, "offhand")`: the second weapon's, half), `Rules.rage_taken(amount)` for harm taken; ebbing: `classes.json`, `warrior.rage`, times `1 - stats().ebb / 100` |
| his numbers | `Sheet.stats()`; reckoned once until something changes (`Sheet.stamp`) |
| his weapon damage | `Sheet.weapon_damage()`, the middle of `Sheet.stats().weapon` = `[least, most]`: every percent on a card is taken of it |
| two two-handed weapons | `Sheet.two_great()` (may he), `Sheet.second()` (the one in his other hand, `{}` when it does nothing), `Sheet.no_second()` (why not), `Sheet.swap_hands()` |
| what he shall be told once | `Sheet.news`: sentences; whoever shows one takes it out |
| a mob or boss | `Rules.mob(id, level, rank)`: its row with `hp`, `dmg` (one plain swing, before armour, roll it by `spread`), `armour`, `xp`, `coins` |
| the weapon's element | `Rules.element()`, `Rules.element("offhand")`: `{}` or its numbers |
| a trinket or potion used | `Rules.use_of(id)`: `wait`, `shared`, `heal`, `mana`, `own` (an aura, whole) ... |
| a talent or trinket Combat plays itself | `Rules.hook(id)`: `{}` when he has it not |
| quests, trainers, prices | `Rules.quest_xp(level, size)`, `quest_coins`, `Sheet.can_learn`, `Sheet.learn`, `Items.price(item)`, `Sheet.buy`, `Sheet.sell(place)`, `Sheet.sell_junk` (all materials) |
| an elixir | `Rules.use_of(id)`: `aura`, whole for `Combat.lay`, and `lasts` |
| what a smith, tailor or scribe makes | `Craft.list(who, cls)`, `Craft.make(id)`; for the Book also `Craft.users(material)`, `Craft.made_of(material)` |
| what falls from whom | `Loot.of(mob_id)`; how many he has felled: `Sheet.felled` |
| the little dragon's breath | `Rules.dragon(school)`, one breath rolled: `Rules.strike(it, whom, dice)`; a quest gives it: `Sheet.gain_skill("m_dragon")` |

## A better weapon is a better skill (Robin, 2026-12-31)

"Skills/spells should scale with the weapon equipped, so that it does better damage with a better weapon." So **every skill is a percent of his weapon damage and something more**: "17 to 20 damage (55 % weapon damage and 2 more)". The "more" comes from the rank alone.

- **Weapon damage.** A warrior's is the mean blow of the weapon in his main hand, Strength in it: the 24 to 36 on its card and on his page. Hers is the power of staff, or wand and orb, with Intellect, for three seconds: one number.
- **The sum comes out.** Percent times the middle of his weapon damage, plus the more, is the middle of what the card says; `rules_check` reckons it after for every skill at 5, 20, 40 and 60. A percent is rounded to a whole one.
- **How it is set**: `per` in `abilities.json` (seconds of his power, as ever) times `_share` (0.75) is the part on the weapon; the more is `per` times `rank_more` in `curves.json` at the rank's level. Talents and trinkets with `per` hang on his power alone and are said as a percent.
- **Shield Slam** hangs on the shield: 119 % of its armour (`by_shield`) and the more. Without one the card reckons with a plain shield of his level.
- To let the weapon count for more turn `_share` up and `rank_more` down, and lay the skills beside the ones before; the main stat's own part is `power_each` in `classes.json`.

What a skill is made of, percent: weapon, Strength or Intellect, rank. Common things of the level, no talents.

| Level | Two hands, and staff: before | now | Warrior's one hand: before | now | Wand and orb: before | now |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 42, 37, 21 | **62**, 25, 13 | 35, 41, 24 | **57**, 28, 14 | 41, 38, 21 | **61**, 26, 13 |
| 20 | 40, 37, 23 | **60**, 25, 15 | 34, 40, 26 | **55**, 28, 17 | 40, 37, 23 | **59**, 25, 16 |
| 40 | 39, 36, 25 | **57**, 25, 18 | 33, 39, 28 | **52**, 27, 21 | 38, 36, 26 | **57**, 25, 18 |
| 60 | 37, 35, 28 | **55**, 24, 21 | 31, 38, 31 | **50**, 27, 23 | 36, 36, 28 | **54**, 25, 21 |

So a weapon a third better, about one tier, makes every skill 17 to 21 % stronger; before it was 10 to 14. The whole at gear of his level is what it was: 0.1 to 1.1 % less in common things, at most 3 % more in rare ones. Mobs and bosses stand on that.

**He says "damage", never "harm"** (Robin, 2026-12-31): in every text of the tables and of `src/rules`, `rules_check` looks; `tests/words.gd` (Glenn) looks at all that is drawn. Names in the code keep their word (`his_harm`, `what: "harm"`).

## Two two-handed weapons: Warcrime

- The second one brings its numbers, scrolls and element, swings by its own speed (`stats().off` = `[]` or `[least, most, seconds]`; with talents and haste `numbers("w_attack").off`) and gives half the rage. **It swings for 35 % of a blow** (`each` of `warcrime`; mine). The plan said half: that was 26 to 28 % more on one foe, 35 % is 20 to 22 % on one, 9 to 12 % among three. Skills take the main hand's weapon damage.
- `wear(place)` puts a two-handed weapon into the main hand and leaves the second where it is; `wear(place, "offhand")` into the other one, or says why not. A shield or a weapon for one hand sends the second away. The main hand emptied: the other one's weapon goes there.
- The talent gone: the second goes into the bag. Bag full: it stays in his hand and does nothing at all, he is told once, and it goes as soon as there is room; also through a save.
- A card compares with the weaker of the two (`card.hand` says which). Loot counts a second one of his tier among what he lacks. `Sheet.outfit` lays a second one when he may hold it, so the points come first.

## To make it harder or easier: five numbers

At the top of `game/data/curves.json`, each with its line. Nothing else has to be touched, the cards and the numbers on the screen follow.

| Number | Now | What it turns |
| --- | --- | --- |
| `his_harm` | 0.5 | every blow, spell and bite of his, both classes, every level (Robin, 2026-12-30: "lower damage by like half") |
| `mobs_harm` | 1.0 | what mobs, rare ones and bosses do to him; his shields go with it |
| `mobs_health` | 1.0 | their health |
| `experience` | 1.35 | what a kill teaches; quests stay a share of the level |
| `falls` | 1.3 | coins, pieces and materials a kill; prices do not move |

The last two make up for fewer kills an hour, about 98 instead of 130 (mine). With the harm halved a spell costs her 0.55 of what its row says (`costs` in `classes.json`) and a swing gives him 4.6 rage instead of 3.7 (mine), so that both last through the longer fight.
**Whoever turns `his_harm` looks at `rules_check` (what three bold scrolls make of a weapon) and measures the bosses again.**

**Quest things** (Dale): `quests.json`, `things`: `Items.make(id)` finds them (name, icon, text), though they never go into the bag.
**Prices**: a stall asks `Items.price(item)`, four times what it pays (`worth`); at the first levels the rounding makes it a little less or more.
**Trinkets**: nineteen from the bosses, nine from quests (`from`). One he left lying at a quest may fall to him by chance from ten levels after it.
**For the play words** (Roland, GD): `Sheet.make(name, cls, look)`, `Sheet.set_level(l)`, `Sheet.outfit(level, rarity, two_hands, element)`, `Sheet.learn_all()`.
**`Sheet.start()`** at the start of every scene, after `Save.load_settings()` (`main.gd`): it listens to `Bus` and tells Save of "sheet"; called again it changes nothing. A test without the game needs no call: `Sheet.make` does it. Never out of a `_static_init`: Save may not stand yet, and the hero is not saved. Xp comes from `Bus.felled`; coins and pieces from whoever calls `Loot.roll` once for each fallen one.

## Loot, materials, bags, scrolls (Robin's additions, 2026-12-30)

What was promised stands in `docs/additions.md`; here is how it is made.

- **What falls** (`loot.gd`): a piece from one in seven, **always of his class** (Robin, 2026-12-30: "if you play warrior, mageloot shouldnt drop"): weapons, armour, orbs, from mobs, bosses, chests and quests; `Loot.of` and so the Book of Beasts show only his. Trinkets and scrolls serve both classes, shops go on selling all (mine). Six of ten pieces of the two or three sorts its kind leans to (`leans` in `mobs.json`: `hands`, `weapon`, or a kind of weapon such as `axe`). What he lacks still comes first. A boss leaves two or three pieces, rare at least (74 % rare, 22 epic, 4 legendary). `Items.flies(item)`: what leaps out of the body.
- **Materials**: kind `material`, ids `junk_...`, from eight of ten, each kind of mob has two; so three of one material are about eight fells. They sell for what they sold before, taken together.
- **Made pieces**: `made_` before the id of the found one, tiers 1 to 12, always uncommon, the same each time. Names in `items.json` (`made`), what they want in `recipes.json`. A piece wears the look and the icon of the found one until its own file is there (`models/armor/made_warrior_04.glb`, `models/weapons/made_sword_04.glb`, `ui/icons/made_sword_04.png`). `rules_check.gd` looks that every material falls from somebody of that level and that somebody wants every one.
- **Bags**: `Sheet.bag` is one row, the main 48 first, then the places of each peg; `Sheet.BAG` is the main bag only, count to `Sheet.bag.size()`. `Sheet.windows()` says where each begins. What cannot be done changes nothing.
- **Scrolls** (`items.json`, `scrolls`): `each` is what one plus adds, reckoned from the piece's tier; a sure one counts 1, a bold one 2, a mad one 6. **Whole points, and never fewer than `least`: 1, 2 and 4** (on a weapon: damage a blow), so the first one is felt; that least counts up to about level 35 for sure ones, 25 for bold ones. A whole suit of bold ones, three of five taken: 28 % stronger at 10, 16 at 20, 7 to 14 from 30 on. The bonus is laid in by `Items.whole`, so a new number reaches old saves. The heart is Stamina's picture, the fist Strength's; `icon` names a picture, `or` the one used until that file is there.
- **Elixirs** (`goods.json`): the strong ones all lay the aura `elixir`, so one at a time; the odd ones each their own. All sizes are equally strong for their level; `upto` ends the small ones at 29 and the middle ones at 49 (`Sheet.why_not` says so). `keeps`: it stays through a save, the sheet lays it again. `calm`: its stats count only out of battle.
- **The little dragon**: a tenth of her harm at every level, on the mean of the three schools; its ranks come by themselves.
- **What an hour brings and costs** (`sh tools/rules.sh sim coins`; reckoned, not played): about 98 fells and the quests of that hour, everything sold. 1650 coins at 10, 3400 at 25, 14100 at 45, 29600 at 60 (with his whole harm and 130 fells: 1570, 3490, 15240, 28400). Pieces he can wear: 14 an hour, 11 to 12 before; a third of it lies in the bodies, a third is pieces sold, the rest materials and quests. In minutes of that hour: five potions 1 to 2, two elixirs 2 to 5, the trainer 2 to 5, one made chest 3 to 4, a bag 3 to 7, five bold scrolls 6 to 12: together about a quarter to a half of the hour. The big wish is a whole suit of bold scrolls, 40 of them: 51 to 94 minutes. Tightest at 20, where one hour pays for just about all of it.
- **Made pieces beside what falls** (`sim made`): a fifth better than a white one, as good as a green one, 0.81 to 0.87 of a blue one of the same level, a tenth better than the blue one of the tier before. The stuff for a chest is some 20 fells; waiting until that place gets something as good by itself takes 90 to 230 on the mean, over 400 for the unlucky. So: worth it for the place he lacks. On the smallest boots and shoulders (levels 5 to 10) whole numbers make it equal to the very worst blue one, never better.

## What `numbers` gives

`cost power cast cd shared range min_range min max school crit crit_mult every` (a swing's seconds) and, where the skill has them: `aoe {r, most, fall}`, `lays` (auras for whoever is struck), `own` (auras for himself), `goes {of, every, min, max, r, most, n}` (what goes on by itself after it), `burst {min, max, r, most}`,
`extra {each, most}` (Headsman's Due: each further rage; Discharge: each charge), `jump {n, r, share}`, `gain`, `uses` (how often before he must wait), `heal` percent, `shield`, `under`, `silence`, `breaks`, `charges`, `hits` with `hit_every`, `leech`, `len`, `wide`, `delay`, `main` (true: one of the ten that Executioner makes stronger), `worth` (what the card says in percent), `off {min, max, every}` (only `w_attack`, with a second weapon), `more` (Cinderbrand: so many foes besides), `full` (Discharge at five and more).
Auras out of it are whole: hand them to `Combat.lay`. Their fields: `of`, `tick` with `dot` (harm each bite) or `heal_pct` (percent each bite), `bleed`, `slow`, `root`, `frozen`, `stun`, `most`, `armour` (share of armour gone, each stack), `takes {school or "bleed" or "all": share more}`, `guard` (share of harm kept off), `power` (rage or mana each `tick`), `breathes`, `big` (how much he grows), `throws`, `shield`, `free` (nothing holds him), `still`, `stats` and `mods` (they work by lying on him: `Sheet` reads the hero's auras).
`Bus.aura_on` and `aura_off` of the hero make the sheet reckon anew; whoever changes stacks or lays one without telling Bus calls `Sheet.stale()`.

## Her own attack: staff and wand (Robin, 2026-12-31)

"Wand is faster but do less damage, staff is slow but does more damage. They both do way less than spells tho." How it goes on by itself: `combat.md` (Neil). How much it does: `shot` of staff and wand in `items.json`, the share of her power that goes into the sparks (`Sheet.shot()`). The shares are mine.

| Level | Staff: one spark | every | a second, of her basic spell | Wand (with an orb): one spark | every | a second, of her basic spell |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 8 | 3.0 s | 20 % | 4 | 1.8 s | 17 % |
| 20 | 19 | 3.0 s | 20 % | 10 | 1.8 s | 16 % |
| 40 | 59 | 3.0 s | 18 % | 29 | 1.8 s | 15 % |
| 60 | 182 | 3.0 s | 18 % | 90 | 1.8 s | 15 % |

- In common things, no talents. Her basic spell: of Fireball, Frostbolt and Thunderbolt the one that does most (`Rules.basic_spell()`, `Rules.a_second(id)`), its burn reckoned in. The skill's card says the share as she is now: talents for her spells make it smaller.
- The staff's spark is twice the wand's and a fifth more a second; the orb gives wand and orb the same harm in spells as the staff.
- The card of a staff, wand or orb says what it adds to her weapon damage ("+143 weapon damage"): her spells draw on it, the sparks take only their share. A scroll on it likewise.
- `rules_check` holds the numbers at 5, 20, 40 and 60 (`sh tools/rules.sh shot` prints them). `sim` does not see the sparks at all: its magician never runs out of mana. Only real fights tell (`life`, with `shot=0.6` for the old share, `hands=one` for wand and orb).
- Whole fights are no quicker for it (fifteen each in the six areas of 5, 6, 25, 26, 45 and 46): 14.6 s and 25 % of her health a fight with the staff on Neil's auto-attack; just before it 13.8 s and 26 %, with wand and orb 14.0 s and 27 %, with the old share 13.9 s and 23 %. The sparks are 3 to 15 % of what she does there. The warrior the same, before and after his attack went by itself again: 12.1 s and 30 %, 11.4 s and 30 % from level 25 on.
- Against bosses it was felt where helpers keep coming: `mobs.md`, "Why newcomers fell".

## Hooks: what Combat plays itself (Neil)

`Rules.hook(id)`; talents give `v`, `w`, `dmg` where harm is meant, what stands under `does` in their row, and `aura`, whole for `Combat.lay`. Trinkets give their own numbers.

| Talent | What |
| --- | --- |
| `weapon_lore` | axes (`Sheet.holds("axe")`): a critical blow bleeds for `w` % of its harm over 6 s; maces: `v` % of blows stun for `stun` s. Each hand by its own weapon (`Sheet.holds("mace", "offhand")`). Swords are reckoned already |
| `gorestorm` | whoever Cyclone Slash strikes gets the aura of Open Wounds, `v` % of the time (if he knows it) |
| `executioner` | a kill, at most once in `every` s: `aura` on him for `of` s; its `v` % more on the main skills is reckoned by its lying there. The next main skill (`numbers(id).main`) takes it off and heals `w` % of what it did |
| `warcrime` | nothing: ask `Sheet.two_great()` |
| `bloodthirst` | a critical blow heals `v` % of his health |
| `battle_trance` | a critical blow: `v` % chance that the next Crushing Blow costs nothing |
| `frenzy` | a critical blow lays `{"id": "frenzy", "of": 8, "stats": {"swing_haste": v}}` on him |
| `rampage` | each skill that lands lays `{"id": "rampage", "of": 5, "most": 5, "mods": [{"to": "all", "what": "harm", "how": "%", "v": v}]}` |
| `unstoppable` | `v` s after Charge nothing slows or holds him: an aura of that name; the `w` % less harm hangs on it and is reckoned |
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
| `sunfire` | the little dragon is one of fire whatever she casts, and its breath lays the burn and `v` % more from fire on its target: all in `Rules.dragon()` |
| `heart_of_the_phoenix` | a Fireball on a target under `w` % health: `v` % chance of a wild phoenix, which strikes every `every` s for a Fireball (`strike(numbers("m_fireball"))`) until target or she is dead |
| `cold_blood` | frost harm of hers: `chance` % to lay `aura` for `of` s (`power`: mana each second); Frozen Heart's armour waits for it by itself |
| `grounded` | stands still `still` s: `aura` until she moves; the less harm is reckoned by its lying there |
| `static_overload` | each jump of a thunder skill: `v` % chance of a bolt for `w` % of what the jump did |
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
An older save whose points no longer stand by the rules gets those points back, the rest stay, and `Sheet.news` says so once. The six trees as they were before 2026-12-31, each full, are opened in `rules_check`: one point comes back in Warlord and Berserker, three in Pyromancer, none in the others; 258 other old builds at 12 to 60 lost nothing either, at most 26 points came back (a Pyromancer without the ten points that Kindling now asks before it).

## What falls, and when

`Loot.roll` once for each fallen one. One mob in seven leaves a piece, the fifteenth without one surely (`promise.dry`). **While he still wears what the tier behind him made**, a second promise counts (`promise.late`): after 3 to 14 felled foes, a fifth of what his level takes, falls a piece of his own tier for a slot that lags, the weapon first (`Loot.lags()`; an epic one a tier lower is good enough). Only foes no more than three levels under him count. Until level 5 the promised weapon is an uncommon one of another kind than the one in his hand.
`sh tools/rules.sh sim loot` (5 s) walks through all thirteen tiers and finds fault when the weapon takes more than 20 felled or less than half of the tier is there one level after it opens.

## How the numbers of mobs came to be

**They are measured in the real game, not reckoned.** In sums a mob strikes about three times as often as it really does at low levels, and nobody walks, hides or is out of sight. So `hp` and `dmg` in `mobs.json` come from the survey:

- `sh tools/survey.sh C:/folder`: both classes fight ten times in each of the 41 areas, each time at its level, in the real game (`tests/life.gd`, `taste=`), 25 to 60 minutes. Prints the table; `python tools/survey.py C:/folder write` moves each kind of mob a good part of the way to what is wanted, `page` writes the table below. `PIECES="8-14"`, `CLS=warrior`: only a part.
- `sh tools/play.sh life C:/folder class=warrior duel=4v5:goblin_scavenger,goblin_scavenger`: him of level 4 against just those two of level 5, ten times.
- `T=590 MOST=570 FLAGS=--headless sh tools/play.sh life C:/folder class=warrior from=1 to=12`: he lives it, level by level, with what falls and what quests give.
- `sh tools/play.sh afar C:/folder`: every kind that fights from afar must harm one who stands at its full reach. A bolt without `from` in `minds.gd` flies 14 m and no farther; that was the fault.
- Wanted (Robin, 2026-12-30: "way too easy"; the numbers mine): 9 to 13 s and 25 to 40 % of his health a fight with one of his level, the first three levels kinder but not free; two at once dangerous, three a mistake. `want_t` and `want_c` in `tools/survey.py`.
- Bosses: their row in `bosses.json` is a sum; Curt's three factors in `minds.json` (health, plain blows, told blows), measured in real fights (`tests/bosses.gd`), lie over it.
- `cloth` in a boss's row: how much of its plain blow meets a magician (`Rules.on_cloth`; King 0.3, Bristleback 0.6, Honeymaw 0.41, Vexweave 0.23, Elderbark 0.5, Gorrok 0.3, Zithrael 1.2). `steel`: which of its blows armour holds off though they have a school (`Rules.is_steel`; Zithrael's sword). Why: `docs/state/mobs.md`, "Why newcomers fell".
- **Who comes to a boss has his points and plays them** (Roland, GD, 2026-12-30): `boss_more` in `curves.json` gives a boss from level 20 on more health by level, blows 1.1 times as hard and 360 s of patience; `own` in it is what one of them has instead (nine have). The results: `docs/state/mobs.md`. `Rules.mob` has it in already, `Rules.boss_more(id, level)` tells it by itself.
- **Whoever changes a number of the classes or of `curves.json` tells Curt first**: all nineteen bosses are measured on them.

A foe's `resist` counts once: `Combat.harm` takes it off for whoever lives in the world, `Rules.against` only for one that has none on itself (the sums).

## Every area, both classes, in the real game (2026-12-30, after his harm was halved)

Ten fights each at the area's level (the middle of those who live there), a berserker and a pyromancer who play their trees (`tree=main`), in uncommon things, under level 8 in common ones, all skills learned, five potions in the bag; the bot heeds four of five shapes and dodges what it cannot walk out of. Seconds from setting out until all who came are down. Health: struck off him in a fight, shield and potions not reckoned. After it the common mobs from level 13 on were turned down by a sixteenth, so from there on it costs a little less than stands here.

| Level | Area | Warrior: seconds | Health | Falls | Magician: seconds | Health | Falls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | Dewdrop Glade | 8 | 10 % | 0 of 10 | 8 | 1 % | 0 of 10 |
| 3 | Bramble Run | 12 | 10 % | 0 of 10 | 10 | 29 % | 0 of 10 |
| 4 | Humming Meadow | 9 | 14 % | 0 of 10 | 11 | 42 % | 1 of 10 |
| 4 | Windmill Fields | 11 | 45 % | 0 of 10 | 10 | 37 % | 1 of 10 |
| 5 | Goblin Tors | 14 | 35 % | 0 of 10 | 14 | 20 % | 0 of 10 |
| 6 | Bristle Hollow | 9 | 22 % | 0 of 10 | 15 | 45 % | 1 of 10 |
| 9 | Gleamcap Path | 12 | 24 % | 0 of 10 | 14 | 23 % | 0 of 10 |
| 10 | Hunter's Rise | 12 | 11 % | 0 of 10 | 13 | 29 % | 1 of 10 |
| 11 | Silkwood | 14 | 48 % | 1 of 10 | 13 | 27 % | 0 of 10 |
| 12 | The Moonpool | 12 | 12 % | 0 of 10 | 13 | 14 % | 0 of 10 |
| 14 | Elder Grove | 14 | 34 % | 1 of 10 | 17 | 35 % | 2 of 10 |
| 14 | Fairy Ring Ruins | 11 | 20 % | 0 of 10 | 12 | 18 % | 0 of 10 |
| 17 | Copperdig Mines | 13 | 20 % | 0 of 10 | 16 | 21 % | 0 of 10 |
| 18 | Feather Crags | 9 | 17 % | 0 of 10 | 12 | 30 % | 0 of 10 |
| 20 | Trollbridge Pass | 10 | 38 % | 0 of 10 | 14 | 22 % | 0 of 10 |
| 21 | Crystal Hollow | 13 | 59 % | 0 of 10 | 15 | 2 % | 0 of 10 |
| 22 | Wyvern Roost | 10 | 25 % | 0 of 10 | 11 | 32 % | 0 of 10 |
| 25 | Scarab Dunes | 11 | 36 % | 0 of 10 | 11 | 5 % | 0 of 10 |
| 26 | Caravan Wreck | 17 | 46 % | 0 of 10 | 17 | 34 % | 0 of 10 |
| 27 | Whispering Waste | 10 | 44 % | 1 of 10 | 13 | 42 % | 1 of 10 |
| 28 | Stinger Canyon | 13 | 55 % | 1 of 10 | 14 | 35 % | 1 of 10 |
| 30 | The Necropolis | 11 | 38 % | 1 of 10 | 12 | 15 % | 0 of 10 |
| 33 | Leech Shallows | 12 | 29 % | 0 of 10 | 16 | 50 % | 2 of 10 |
| 34 | Scaleback Huts | 15 | 28 % | 0 of 10 | 14 | 37 % | 0 of 10 |
| 35 | Sunken Graves | 13 | 28 % | 0 of 10 | 13 | 17 % | 0 of 10 |
| 37 | Bogtroll Mounds | 12 | 55 % | 0 of 10 | 10 | 17 % | 0 of 10 |
| 37 | Witchlight Fen | 10 | 40 % | 0 of 10 | 12 | 30 % | 0 of 10 |
| 41 | Howling Firs | 15 | 33 % | 0 of 10 | 14 | 14 % | 0 of 10 |
| 42 | Yeti Terraces | 12 | 44 % | 0 of 10 | 11 | 21 % | 0 of 10 |
| 43 | Mirror Lake | 11 | 25 % | 1 of 10 | 11 | 20 % | 0 of 10 |
| 45 | Giants' Steading | 11 | 29 % | 0 of 10 | 16 | 30 % | 0 of 10 |
| 46 | Castle Rime | 11 | 36 % | 1 of 10 | 13 | 16 % | 0 of 10 |
| 49 | Screaming Cliffs | 11 | 36 % | 0 of 10 | 16 | 37 % | 2 of 10 |
| 49 | Wreckers' Beach | 12 | 36 % | 0 of 10 | 11 | 12 % | 0 of 10 |
| 51 | Blackwake Cove | 14 | 27 % | 0 of 10 | 16 | 18 % | 0 of 10 |
| 51 | The Tidepools | 10 | 26 % | 0 of 10 | 13 | 24 % | 0 of 10 |
| 52 | Siren Skerries | 9 | 18 % | 0 of 10 | 12 | 20 % | 0 of 10 |
| 53 | Serpent Sound | 11 | 36 % | 0 of 10 | 13 | 30 % | 0 of 10 |
| 56 | Ashen March | 10 | 12 % | 0 of 10 | 14 | 11 % | 0 of 10 |
| 56 | Fallen Abbey | 14 | 39 % | 1 of 10 | 12 | 45 % | 3 of 10 |
| 57 | Field of Knights | 10 | 52 % | 1 of 10 | 14 | 4 % | 0 of 10 |
| 58 | Shattered Gardens | 14 | 29 % | 0 of 10 | 13 | 32 % | 0 of 10 |
| 59 | Dragons' Graves | 32 | 64 % | 2 of 10 | 35 | 75 % | 3 of 10 |
| 60 | Evernight Castle | 9 | 26 % | 0 of 10 | 11 | 13 % | 0 of 10 |

**Before and after, played by the same bot.** The table of before (in the history of this file) was made by a bot that presses its skills in any order, the one above by one that plays its tree: they cannot be laid beside each other. So the final numbers were measured once more with the first bot (sixteen areas, ten fights each, the last sixteenth taken off):

| Level | Warrior before | after | Magician before | after |
| --- | --- | --- | --- | --- |
| 5 | 9 s, 11 % | 9 s, 23 % | 8 s, 1 % | 12 s, 5 % |
| 14 (two areas) | 12 s, 26 % | 14 s, 32 % | 14 s, 23 % | 17 s, 32 % |
| 25 | 11 s, 25 % | 13 s, 42 % | 12 s, 17 % | 14 s, 30 % |
| 35 | 14 s, 21 % | 11 s, 26 % | 16 s, 22 % | 16 s, 26 % |
| 45 | 10 s, 24 % | 14 s, 41 % | 15 s, 13 % | 17 s, 33 % |
| 60 | 10 s, 17 % | 12 s, 41 %, 1 fall | 12 s, 9 % | 14 s, 26 %, 1 fall |
| all fourteen from 14 on | 13 s, 24 %, 1 fall in 140 | 15 s, 39 %, 5 in 140 | 15 s, 23 %, 3 in 138 | 19 s, 43 %, 13 in 140 |

So a fight costs him well over half as much again, but takes only a fifth longer: the mobs' own health (`hp` in `mobs.json`) came down by a quarter on the mean, or a fight would have been 17 to 34 s. Whoever wants it longer turns `mobs_health`.

**One, two, three at once** (`duel=`, eight times each, whole and rested, every skill ready, all of his own level): health struck off him, and falls.

| Who | Warrior: one | two | three | Magician: one | two | three |
| --- | --- | --- | --- | --- | --- | --- |
| Goblin Scavenger, 5 | 8 s, 20 % | 16 s, 64 %, 1 fall | 8 of 8 fell | 10 s, 9 % | 21 s, 83 % | 8 of 8 fell |
| Kobold Digger, 17 | 7 s, 6 % | 15 s, 44 % | 17 s, 65 % | 7 s, 0 % | 16 s, 24 % | 25 s, 95 %, 2 falls |
| Mummy, 30 | 10 s, 12 % | 21 s, 85 % | 8 of 8 fell | 4 s, 1 % | 10 s, 19 % | 12 s, 71 %, 3 falls |
| Ice Wolf, 41 | 7 s, 6 % | 13 s, 23 % | 14 s, 31 % | 8 s, 4 % | 12 s, 9 % | 14 s, 41 % |
| Dark Knight, 60 | 3 s, 1 % | 5 s, 11 % | 7 s, 13 % | 3 s, 0 % | 4 s, 0 % | 4 s, 4 % |

So the first fight after a rest is quick and cheap, for the great skills are ready; the table of areas is what a string of fights costs. **At 60, with every great skill ready, three at once are no danger**: Worldbreaker, Cataclysm, Meteor and Phoenix fell them in 4 to 7 s, and then they wait up to three minutes. Whoever wants that harder turns those skills in `abilities.json`, not the mobs.

**An elite two levels over him** (heeds four of five, potions in the bag, eight fights): Treant 14 at 12: the warrior fell 3 times, struck off him 104 %, 30 s; the magician never, 45 %. Scorpion 28 at 26: 1 and 0, 101 and 76 %. Bog Troll 37 at 35: 6 and 0, 156 and 70 %. Ancient Dragon 59 at 57: 0 and 0, 57 and 22 % (a tenth harder since).

**Sixty fights in one place** (`camp_falls`, level of the place, before the last sixteenth was taken off): Necropolis 3 falls in 77 kills (berserker) and 2 in 72 (pyromancer), 34 and 25 % a fight; Silkwood 2 in 73, 1 in 67; Evernight Castle 2 in 79, 0 in 69; Goblin Tors 0 in 87, 3 in 68; Scarab Dunes, Giants' Steading and Sunken Graves none in 467. Two levels under the Necropolis, at 28: 10 in 63 and 17 in 54: come there at 30.

## Level by level, in the real game (2026-12-30)

`life.gd`: he hunts what is of his level, wears what falls and what the quests of the level give, eats, drinks, buys four potions if he can, rises at the next town. Levels 1 to 9 are one life, begun in trousers only; the others are one level each, begun in uncommon things of it and with an empty purse. Minutes with the ways at a run.

| Level | Warrior: minutes | Felled | Falls | Health a fight | Wears, on the mean | Magician: minutes | Felled | Falls | Health a fight | Wears |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.2 | 4 | 0 | 24 % | level 1 | 1.8 | 4 | 0 | 0 % | level 1 |
| 2 | 1.7 | 5 | 0 | 14 % | level 1 | 1.8 | 5 | 0 | 0 % | level 1 |
| 3 | 3.4 | 7 | 0 | 7 % | level 1 | 4.0 | 7 | 0 | 36 % | level 1 |
| 4 | 3.0 | 8 | 0 | 24 % | level 2 | 3.5 | 7 | 0 | 21 % | level 2 |
| 5 | 4.5 | 10 | 0 | 23 % | level 3 | 5.7 | 12 | 1 | 17 % | level 4 |
| 6 | 5.2 | 10 | 0 | 19 % | level 4 | 5.3 | 10 | 0 | 21 % | level 5 |
| 7 | 3.7 | 13 | 0 | 14 % | level 4 | 4.3 | 13 | 0 | 24 % | level 5 |
| 8 | 9.1 | 23 | 0 | 18 % | level 5 | 10.5 | 21 | 0 | 36 % | level 5 |
| 9 | 7.7 | 28 | 0 | 18 % | level 5 | 9.5 | 28 | 0 | 26 % | level 5 |
| 10 | 10.0 | 26 | 1 | 15 % | level 9 | 12.4 | 26 | 0 | 24 % | level 8 |
| 11 | 9.4 | 22 | 1 | 34 % | level 10 | 11.4 | 22 | 2 | 36 % | level 9 |
| 14 | 16.2 | 26 | 3 | 36 % | level 10 | 12.4 | 29 | 1 | 18 % | level 10 |
| 17 | 8.3 | 31 | 2 | 34 % | level 15 | 10.0 | 30 | 2 | 25 % | level 15 |
| 22 | 7.4 | 23 | 0 | 37 % | level 20 | 10.4 | 18 | 2 | 39 % | level 20 |
| 30 | 8.7 | 29 | 0 | 24 % | level 30 | 19.9 | 29 | 6 | 48 % | level 30 |
| 36 | 8.4 | 30 | 0 | 15 % | level 35 | 12.5 | 33 | 2 | 25 % | level 35 |
| 40 | 8.2 | 29 | 0 | 32 % | level 40 | 11.5 | 30 | 2 | 44 % | level 40 |
| 45 | 12.3 | 28 | 0 | 38 % | level 45 | 21.8 | 29 | 3 | 44 % | level 45 |
| 50 | 9.3 | 31 | 0 | 24 % | level 50 | 13.1 | 31 | 0 | 26 % | level 50 |
| 59 | 17.9 | 34 | 3 | 41 % | level 56 | - | - | - | - | - |

Between these levels reckoned out: 5 in 10 minutes, 10 in 40 to 46, 20 in 2.5 to 2.7 hours, 40 in 5.2 (warrior) and 7.4 (magician, who here presses whatever is ready), 60 in 9.3 and 12.4. With his whole harm and `experience` 1.0 it was 10, 39 to 45, 2.1 to 2.4, 5.6 to 5.9, 9.4 to 10.3: the pace has stayed for him, she is a fifth slower. **That is a bot that never talks, reads, looks about or gets lost, and does no quest** (their experience is added to each kill). If a person does three quarters of that, which is a guess, he is at 60 in 12 to 14 hours, and the bosses come on top; 15 was meant. The first who plays it will tell.
To make the way longer or shorter turn `experience` at the top of `curves.json`, no fight changes by it.

## Everything at once (2026-12-30)

`sim all`: rare pieces of his tier and nothing else, against the same with five bold scrolls taken on every piece, an elixir of Might and one of Bigly, the two trinkets that do most for him, and the little dragon. Reckoned against an ordinary mob, an elite and the boss of that level; "stands" is how long he lasts without a potion before a boss who strikes so hard that the plain one falls after 80 s (warrior) or 100 (magician).

| level | berserker: mob, elite, boss as quick; stands | worth in tiers | pyromancer: the same | worth | the dragon's part |
|---|---|---|---|---|---|
| 20 | 1.40 1.32 1.23; 1.45 | 1.4 | 1.26 1.47 1.37; 1.45 | 1.3 | |
| 30 | 1.38 1.22 1.28; 1.32 | 1.4 | 1.09 1.32 1.33; 1.56 | 1.5 | 8.5 % |
| 40 | 1.19 1.12 1.17; 1.38 | 0.9 | 1.49 1.13 1.41; 1.32 | 1.0 | 11.3 % |
| 50 | 1.19 1.08 1.06; 1.72 | 1.4 | 1.30 1.31 1.37; 1.36 | 1.2 | 9.6 % |
| 60 | 1.33 1.42 1.25; 1.68 | 1.4 | 1.38 1.03 1.59; 1.66 | 1.7 | 10.6 % |

The other trees at 20, 40, 60 (measured with fewer bouts): warlord 1.1, 0.9, 1.3; guardian 1.7, 1.1, 1.5; cryomancer 1.2, 1.5, 1.5; stormweaver 1.8, 0.7, 1.9 (the dragon 12.1 % of hers at 60). The bounds of `sim all`: 0.6 to 1.55, at 60 up to 1.8, where the last bosses' own trinkets count.

- **The aim** (Roland, GD): about one tier of gear, not two; the dragon 8 to 12 parts in a hundred and never the best thing she has (her best own skill does 17 to 52). A tier is a third more of everything he wears: a fifth more harm and a third longer on his feet.
- **Five levels are not one tier.** They are worth five to ten: three to four times as quick at the boss, six to eight times as long on his feet, because a foe above him hits harder and is hit less. So the aim is one tier.
- **What broke it was four trinkets that heal or shield.** By itself the Heart of the Zite let a warrior of 60 stand 6.6 times as long, the Pearl a stormweaver 2.1 times. Now: the Heart gives 0.5 % of his health with each great skill (was 6) and a wave of 1.0 (2.0), its shorter waits as they were; the Pearl 0.5 % for a charge (1.6) and 3 % for 100 rage (5); Royal Honey 16 % (24); Frozen Tear 14 % (22). The others stand as they were.
- **The dragon**: 0.83 a breath from 40 on (it was 1.02 at 50 and 1.15 at 60: 14 parts in a hundred).
- **A new trinket that heals or shields** goes through `sim all` first, with every tree that can use it: alone not more than a third longer on his feet.
- **How sure:** a tenth either way with `bouts=3`. How he moves counts for much: as long as the sums let him stand still, the Acorn that asks him to stand still looked four times too good. Webs, prisms, the shadow's pull and the horseshoe are not reckoned.

**In the real game** (`bosses how=real hand=0.7 gear=rare n=5`, without and with `all=1`; every one of the 40 fights won):

| boss | who | plain: time, health it cost | everything: the same | as quick |
|---|---|---|---|---|
| Gorrok, 20 | berserker | 92 s, 1.07 | 71 s, 0.73 | 1.30 |
| Gorrok, 20 | pyromancer | 87 s, 0.77 | 65 s, 0.50 | 1.34 |
| Hrimgar, 45 | berserker | 110 s, 1.34 | 91 s, 0.96 | 1.21 |
| Hrimgar, 45 | pyromancer | 121 s, 0.73 | 96 s, 0.41 | 1.26 |

1.00 is one whole bar of health. The dragon did 9 % of her harm at Hrimgar. The sums say 1.23 and 1.37 for Gorrok, 1.17 and 1.41 for the boss at 40. Trinkets: honey with the crown, honey with the tear.

## The six trees side by side, in the real game (2026-12-30)

`life` with `trees=`: each tree with its own points and its own play (`tests/plays.gd`), uncommon things. Fights: 30, in two areas of the level. A level: lived three times (magicians once), falls and the rest after them in it.

| tree | level | one fight | health it takes | falls | a level | of it on the way | falls in it |
|---|---|---|---|---|---|---|---|
| warlord | 24 | 9.9 s | 33 % | 2 of 30 | 6.9 min | 1.4 | 4 of 107 |
| berserker | 24 | 8.6 s | 28 % | 0 of 30 | 6.7 min | 1.2 | 4 of 112 |
| guardian | 24 | 8.2 s | 15 % | 0 of 30 | 4.4 min | 0.3 | 0 of 108 |
| warlord | 44 | 8.5 s | 25 % | 0 of 30 | 11.1 min | 0.2 | 0 of 105 |
| berserker | 44 | 10.4 s | 31 % | 1 of 30 | 12.5 min | 0.1 | 0 of 104 |
| guardian | 44 | 12.0 s | 17 % | 0 of 30 | 12.3 min | 0.2 | 0 of 106 |
| warlord | 59 | 8.1 s | 16 % | 0 of 30 | 8.7 min | 1.0 | 1 of 126 |
| berserker | 59 | 9.7 s | 20 % | 0 of 30 | 8.9 min | 0.4 | 0 of 138 |
| guardian | 59 | 11.4 s | 18 % | 0 of 30 | 10.5 min | 0.4 | 0 of 129 |
| pyromancer | 24 | 12.8 s | 28 % | 2 of 30 | 8.2 min | 1.8 | 2 of 35 |
| cryomancer | 24 | 11.3 s | 18 % | 0 of 30 | 8.3 min | 2.4 | 3 of 36 |
| stormweaver | 24 | 11.3 s | 28 % | 1 of 30 | 7.1 min | 1.6 | 2 of 35 |
| pyromancer | 44 | 11.0 s | 17 % | 1 of 30 | 11.7 min | 0.4 | 0 of 35 |
| cryomancer | 44 | 11.8 s | 4 % | 0 of 30 | 11.5 min | 0.8 | 0 of 35 |
| stormweaver | 44 | 9.9 s | 6 % | 0 of 30 | 12.0 min | 1.8 | 1 of 35 |
| pyromancer | 59 | 11.0 s | 16 % | 0 of 30 | 10.1 min | 0.7 | 0 of 41 |
| cryomancer | 59 | 10.2 s | 13 % | 0 of 30 | 9.5 min | 0.8 | 0 of 41 |
| stormweaver | 59 | 10.2 s | 10 % | 0 of 30 | 9.1 min | 0.8 | 0 of 46 |

The rule (Roland, GD): none more than a quarter slower, deadlier or quicker than the best of its class; the shield may be slower if it falls less.

- **What stays outside it, left so:** the warlord at 24. Without the ways his level takes 5.5 minutes, the guardian's 4.1: a third more (the berserker's 5.5 too). And he falls most: 13 of 252 in two rounds, the berserker 4 of 259, the guardian 0 of 256. Nearly all of it in the Scarab Dunes, with three or four scarabs at him.
- **The guardian** needs four tenths longer for one fight than the warlord at 44 and 59, a tenth to a fifth longer for a level, and never fell. That is the shield.
- **How sure:** little. The berserker at 24, measured twice within the hour with his own numbers untouched (the loot had changed between): 5.0 and 6.7 minutes, 0 and 4 falls. The magicians were measured two hours earlier; none of their numbers has changed since.
- **At bosses** (`bosses how=real hand=0.7`, won of five: Vyrathax, Hrimgar, Nyxaroth): warlord 5, 4, 4; guardian 5, 5, 5; cryomancer 4, 3, 5; stormweaver 4, 5, 3. The berserker and the pyromancer are in `mobs.md`.

## The six trees against each other, in sums (2026-12-31, `sh tools/rules.sh sim trees`)

What he does a second, in seconds of his power; rare and uncommon things, all skills. One foe for two minutes; three, and five, for 25 s with everything ready.

| Level | Warlord | Berserker | Guardian | Pyromancer | Cryomancer | Stormweaver |
| --- | --- | --- | --- | --- | --- | --- |
| 15 | 2.84, 3.66, 4.10 | 2.66, 3.09, 3.72 | 3.06, 3.62, 4.38 | 2.65, 3.39, 4.01 | 2.44, 2.89, 3.47 | 2.27, 4.91, 7.60 |
| 25 | 3.25, 4.96, 6.43 | 3.88, 5.41, 7.31 | 3.41, 5.29, 7.23 | 3.21, 6.44, 9.70 | 3.11, 6.35, 10.46 | 2.55, 6.47, 11.79 |
| 35 | 3.94, 9.91, 15.21 | 4.63, 6.33, 9.66 | 3.50, 6.16, 8.71 | 3.98, 9.16, 13.44 | 3.40, 7.97, 13.48 | 3.22, 9.03, 13.97 |
| 45 | 4.73, 13.74, 21.97 | 5.65, 8.73, 13.27 | 4.12, 8.46, 12.92 | 4.86, 10.15, 15.08 | 4.59, 11.00, 17.93 | 4.61, 12.79, 19.01 |
| 60 | 6.90, 17.78, 27.15 | 7.55, 12.68, 19.08 | 4.66, 11.48, 16.88 | 5.67, 18.25, 29.06 | 4.81, 15.07, 25.50 | 4.82, 17.71, 26.80 |

Before round 3:

| Level | Warlord | Berserker | Guardian | Pyromancer | Cryomancer | Stormweaver |
| --- | --- | --- | --- | --- | --- | --- |
| 15 | 2.77, 3.68, 4.20 | 2.59, 3.00, 3.61 | 3.02, 3.58, 4.32 | 2.38, 3.14, 3.85 | 2.37, 2.67, 3.28 | 2.29, 4.96, 7.69 |
| 25 | 3.58, 4.81, 6.26 | 4.29, 5.23, 7.07 | 3.73, 5.24, 7.16 | 3.01, 6.81, 10.10 | 2.92, 5.02, 8.49 | 2.57, 6.31, 11.53 |
| 35 | 3.67, 6.02, 6.76 | 4.23, 6.40, 9.11 | 3.57, 5.93, 8.04 | 3.78, 9.53, 14.01 | 3.21, 6.40, 10.88 | 3.26, 8.96, 13.78 |
| 45 | 4.95, 9.14, 13.96 | 4.89, 8.55, 12.56 | 4.09, 7.79, 11.45 | 4.73, 10.25, 15.19 | 4.34, 9.72, 16.13 | 4.67, 13.27, 19.25 |
| 60 | 6.76, 13.08, 18.93 | 6.79, 12.61, 18.26 | 4.96, 10.35, 14.85 | 5.24, 18.71, 29.49 | 4.80, 13.66, 23.39 | 4.94, 18.60, 26.99 |

- **The Berserker's power is 3 % more besides**: his second weapon's Strength. So from 31 on he is 13 to 23 % ahead of the Warlord on one foe.
- **The Warlord is the tree for many** (Roland, GD, 2026-12-31): Bladestorm, 40 % each half second for 8 s, once a minute. Among three foes over a whole minute he does 1.24 to 1.33 times the Berserker's damage, in a short fight with it ready 1.36 to 1.52 times. On one foe a Bladestorm is worth 1.45 times his ordinary eight seconds at 35, 1.2 at 45, 1.0 at 60; among five 6.3, 4.0 and 2.9 times.
- **Storm of Steel** every 10 s instead of 45 (Robin) makes every warrior stronger among many, by up to a tenth, though each strike of it is now 18 %.
- **From 25 on, before the capstones, warriors do 9 to 10 % less on one foe** that lives long: Armorbreaker takes 10, 20, 30 % of its armour once (Robin), no longer in stacks. War Cry's percents (Robin) are on all damage instead of Strength.
- **The Guardian is lower, as ever**: his shield.
- **Magicians**: within a tenth of the mean of the three on one foe, but for the Pyromancer at 35 and 60 (12 %) and the Stormweaver at 25 (14 % under, and 8 % over among many). At 15 the Stormweaver does half as much again among many: Chain Lightning, as before.
- Frost got more of what it lacked among many, out of the skills and not out of the talents' percents: Blizzard 1.75 seconds of her power each second, Ice Lance 1.96, Icicles 0.5, Absolute Zero 5.0 (mine). Hoarfrost's 8, 16, 24 % are Robin's.
- Words after `trees`: `spell` (what each skill does), `without=w_bladestorm`, `one` (no second weapon), `secs=60`.

## The tests and the balance bot

`sh tools/run.sh bot=rules_saved`: the sheet through a real save in the game.

`sh tools/rules.sh`: some 104,000 small checks in a few seconds (tables, giving, wearing, full bag, limits, learning, talents, save and load, every thing and every word). `sh tools/rules.sh sim`: the bot, half a minute; words after it: `quick mobs trees loot bosses boss=skarn only=warlord level=30 spell`. A line with `!!` is out of its bounds and the run ends with 1.
It is a fight in sums (`tests/rules_fight.gd`): the same `Rules` as the game, tenths of a second, distances as a number, a sensible order of skills for each tree, ordinary things (white, green, a blue one). No figure moves in it, so it knows nothing of lag, sight, corners or a hand that is slow.
**What the sums are for now:** the six trees beside each other, and whether something falls out of line after a change. They make the warlord the quickest everywhere (4.3 s on the mean; nobody walks in them), the real game does not at 24: so his lower bound there is 4.2 s, it was 4.5. `fit`, `fitmobs` and `fitboss`, which write numbers, are set aside (above); they ask for the word `anyway`. `bosses` only when named.

**Since his harm was halved the sums find faults that the real game does not** (`sim mobs`, 2026-12-30): pyromancer and stormweaver of 3 and 5, berserker of 40, pyromancer of 45 fall or pay too much there, for nobody steps aside in them and mobs strike far more often. Judge by the survey. `sim bosses` likewise: since then it has him lose to nearly every boss, with the same rows as before 2026-12-31 too; judge by `bosses how=real`.

**Known, and let be:** in the sums the cryomancer is hardly touched by a single mob (she slows it and walks), the magicians are far better than warriors against five at once, warriors quicker against one (warlord 5 s, pyromancer 8).
