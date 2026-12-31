# Round 3: Robin's talents and skills (Roland, GD, 2026-12-31)

His plan: `talents-and-skills.md` beside this (saved 11:45, 71 wishes). His word that goes with it (chat, 2026-12-31): "I change lots of talents and skills. Also i change the word "harm" to "damage" so keep that in mind if i missed any. In general, skills/spells should scale with the weapon equipped, so that it does better damage with a better weapon."

**His numbers and words are law**; spelling is put right, his sense is kept. What he left open is decided here, marked (mine). Whoever knows better says "this instead" with a number, and goes on.

## 1. "Damage", never "harm"

Every word a player can read: abilities, talents, trinkets, items, goods, scrolls, classes, quests, boards, refusals, the character page, floating words. Names in the code (`Combat.harm`, the mod `what: "harm"`, `his_harm`) stay. `rules_check` fails when a text that is shown says harm.

## 2. A better weapon is a better skill

Today about 40 % of a skill comes from the weapon (35 with one hand), 37 from Strength or Intellect, 23 from the rank, and no card says so. From now on:

    a skill = so many percent of WEAPON DAMAGE + X (X by the rank)

- **Weapon damage** is a number he can read on his page. Warrior: the mean blow of the weapon in his hand (what the card of Attack says). Magician: a number of its own from staff, or wand and orb: her power times 3 s (mine), on her page and on the card of the piece; her sparks go on taking their small share.
- **The card says it**: "Puts all your weight behind one blow: 51 to 60 damage (75 % weapon damage and 14 more)." The sum must come out right against the number on his page. Whole numbers: no "8.69 more".
- **The weight** (mine): in common things of the level about 55 to 60 % of a skill hangs on the weapon itself, about 25 on Strength or Intellect, 15 to 20 on the rank's X. Reached by shifting weight from Strength/Intellect and rank to the weapon's own damage, **with the whole at par gear unchanged** (within 3 %, both classes, two hands and one, levels 5 to 60), so the mobs and bosses stay as they were measured. One hand: a bigger percent by one fixed factor, so a shield costs no more than today.
- The rule holds for every skill that hurts, its burns and bleeds, what goes on by itself, companions, talents and trinkets with `per`, Frost Ward too. Not a list of exceptions.
- **Shield Slam** hangs on the shield's armour instead of the weapon, + X.

## 3. New ids

| Was | Now |
| --- | --- |
| talent `red_harvest` | `bladestorm`, gives the skill `w_bladestorm` (talent skill, one rank at 31, then 41, 51, 60) |
| talent `endless_rage` | `warcrime` |
| new | `static_overload` (Stormweaver, row 4, col 0, 3 points) |

A save with points where they no longer hold: those points come back free, he is told once, nothing else is lost. `w_red_harvest` and the like go. The bar keeps its places.

## 4. What each thing does

**Warrior**
- **Executioner** 5/10/15 and 2/4/6. A kill lays the aura `executioner` (20 s, seen among his auras, a quiet glow on the weapon). His next main skill does X % more and heals him Y % of what it does; then it is gone. Not laid again for 5 s after it was laid. Main skills (mine): Crushing Blow, Cyclone Slash, Mortal Wound, Headsman's Due, Blood Frenzy (all four blows), Shield Slam, Earthshaker, Skyfall Leap, Faultline, Worldbreaker. Those keys glow while he has it. Not used up by the others.
- **Weapon Lore**: maces: X % of blows stun for 2 s; the "half as hard again" is gone. Bosses are not stunned, as ever.
- **Bladestorm** (capstone, no arrow): 8 s, 1 minute wait, no other skill meanwhile (mine). X and the beat are ours: every 0.5 s, all within 6.5 m; over its 8 s clearly more than Storm of Steel, about 2.5 times Storm of Steel's whole on one foe (mine). "Less controlled": he runs where he likes, but it cannot be stopped early and he turns wide, about a second late (mine: a heavy thing in motion); nothing holds or slows him. Words his: "You spin around, doing X % weapon damage to all targets around for 8 seconds."
- **Storm of Steel**: 3 s, wait 10 s, can be stopped; `goes` balanced to it. Steel Tempest stays +1/2/3 s.
- **Warcrime** (capstone): a two-handed weapon in the off hand as well. It brings its stats, its scrolls and its element; the off hand swings by its own speed for half its damage (mine) and gives half the rage; skills take the main hand's weapon damage. With one hand free of a two-hander nothing changes. Talent gone: the second weapon goes into the bag; bag full: it stays in hand but does nothing until there is room (said once). Cards compare with the weaker of the two, and shift-click (or the drag) puts it in the other hand. Worth about 15 to 20 % more damage than one weapon (mine).
- **War Cry**: 4/6/8/10/12/15 % **damage** (his note), not Strength.
- **Second Wind**: 6 s, heals as before, he walks 60 % slower and breathes: a movement and a sound of his own. Nothing takes this slowness off, Charge and the dodge end it and the healing with it (mine).
- **Armorbreaker**: 10/20/30 % of the target's armour gone for 30 s, one of it at a time, no stacks, no "takes more"; no wait.
- **Titan's Wrath**: he grows by 20 %, and it is **seen**. Find out why he did not see the 45 % of today (the eye that follows? it ends at once?), a picture before and during from the player's eye.
- **Unbroken** 30 min, **Worldbreaker** 5 min: waits this long must stand through a save.

**Magician**
- **Slow Burn** 1 to 5 **seconds** longer. A burn's last bite may be a part of one, so every second counts: total = bite x seconds / beat.
- **Pyre**: Fireball's burn twice over.
- **Conflagration** 2/4/6.
- **Sunfire** 5/10: Dawnling turns into a dragon of flame (seen: fire along the spine, wings and tail, embers behind it), its breath is always fire (mine), and whomever it attacks burns as long as it is at it. X: her fire does X % more to that target (mine: it keeps his numbers). Words: "Your Dawnling turns into a dragon of flame. The target it attacks is always burning, and your fire does X % more damage to it."
- **Heart of the Phoenix**: target under 30 %: each Fireball that lands has 30 % to call a wild phoenix; it strikes that target for what a Fireball does, every 3 s (mine), until the target or she is dead. One at a time (mine).
- **Cold Blood** 3/5: frost damage has 30 % chance for the aura `cold_blood`, X % of her mana over 10 s, laid anew, no stacks. **Frozen Heart** 10/20/30 % armour while it lasts.
- **Grounded**: only while she stands still (from half a second on, mine); a small aura `grounded` shows it. Casting on the spot counts as standing.
- **Static Overload**: each time a thunder spell jumps to another target (Chain Lightning, a critical Thunderbolt, Dawnling's thunder), 15/30/45 % that a bolt from the sky hits that one too for 50 % (mine) of what the spell did there. The bolt calls no other.
- **Time Warp** 20 s. **Bitter Wind** 5/10/15. **Quick Spark** 5 points, 0.1 s each. The rest as in his table.

## 5. Who

| Who | What | Files |
| --- | --- | --- |
| Norm | 1, 2, 3, the tables, words, equipping two, saves, `rules_check`, `sim`; the balance | `src/rules/`, `data/*.json`, `tests/rules_*` |
| Neil | 4: all that is played; `gifts`, `fight`, `strike` | `src/combat/`, `hero.gd`, `src/body/`, `moves.json`, their tests |
| Glenn | 1 on the glass, the page (weapon damage, two two-handers), comparing cards, glow, long waits, the talent board | `src/ui/` |
| Stan | the looks: Bladestorm, wild phoenix, flaming Dawnling, bolt of Static Overload, Cold Blood, Executioner, Second Wind's breath | `src/fx/` |
| Percy, AD | icons (Bladestorm first), Dawnling's fire form if Stan needs a texture, movements: two two-handers, the breathing walk | his `out/` |
| Melvin, SD | sounds for the same | his `out/` |
| Curt | after the first four have landed: mobs' and bosses' fights measured again | `minds.json`, `bosses.json`, `tests/bosses.gd` |

**The seam between Norm and Neil**: the ids above; `Rules.numbers("w_bladestorm")` has `goes {of: 8, every: 0.5, r: 6.5}` like Storm of Steel; `Rules.hook(id)` gives `v`, `w` for every hook talent here (static_overload: `v` chance, `w` percent); `Sheet.stats().off` is `{}` or `[least, most, seconds]` of the off hand's swing; `Rules.element("offhand")` its element. Norm lands a first version of the tables with these ids **early**, then balances.
