# What art the game needs, in what order, for Percy, AD

Names, looks and ids: `design.md`. Files, formats and triangles: `contracts.md`, 6 and 7. Robin's words on the look: the brief. The art direction is chosen (mine, 2026-12-30: a painted storybook of light; see the brief): **no rounds of three this time** (Robin, 2026-12-30: "You dont have to ask me once you have decided"). Decide, make, show.
Look first in `C:\dev\Baldr\library\models` (249 models), its rigs and movements, and `library\tools\sculpt`; dress anew, never leave it looking as it did in his survival game.

**How it is delivered:** the files go where the game wants them, mirrored: `Art Director/out/game/models/...`, `Art Director/out/game/ui/icons/...`. `sh tools/take.sh` copies all that is new into `game/`. A sheet picture and a `NOTES.md` for each drop in `Art Director/out/<drop>/`. Small drops, often: the first models of a kind as soon as they are good, so that they are seen in the game.

## Drop 1: enough for the first valley
1. **Hero** `hero_m`, `hero_f` with faces, hair, beards and the movements for both classes (list below), `warrior_00 _01`, `magician_00 _01`. A storybook hero: a little larger head and hands than life, strong outline, expressive face; not a child, not a doll.
2. **Weapons** tiers 00 to 02, all ten kinds.
3. **Mobs of Sunblossom and Moonwhisper** (13 kinds), then their five bosses.
4. **Nature** for sunblossom and moonwhisper: 5 to 6 trees each in 2 to 3 shapes, bushes, flowers, ferns, mushrooms, rocks, logs, standing stones, lily pads, reeds.
5. **Hearthglade and Millbrook** kits (tents, fire place, tree house, cottage in 3 shapes, windmill, bridge, fence, well, stall, sign, lanterns, barrels, crates, banners), waystone, quest board.
6. **Icons:** abilities and talents of both classes, tiers 00 to 02, potions, coins.
7. **The Zite** (the great crystal) and the far floating isles, for they are seen from everywhere.

## Drop 2: the city, the mountains, the desert
Aurenhal's kit (white stone, turquoise roofs, gold; walls, gates, bridges, towers, houses in 6 shapes, market, smithy, mages' tower, warriors' hall, inn, stables, fountain, statues, plaza), Anvilrest and Copperdig, Saffra and the tombs; nature for crownlands, dragonspine, goldsands; mobs and bosses of both zones; armour and weapons 03 to 06; the moonstag; folk.

## Drop 3: the marsh, the ice, the coast, the night
Kits for Stiltmere, Emberhall, Castle Rime, Gull's Rest, the ships, Last Light, Evernight's castle and floating ruins; nature for four zones; mobs and bosses of four zones; armour and weapons 07 to 12; the emberlion, the starwyrm; all icons left.

## The hero's movements
The starter's 44 stay. New ones, on the same bones: `ready_1h ready_2h ready_staff ready_wand` (stands to fight), `swing_1h_a swing_1h_b swing_2h_a swing_2h_b stab shield_bash`, `charge_run`, `spin_loop`, `leap_up leap_air leap_land`, `slam` (stamps), `ground_cleave`, `shout`, `kneel_rise` (called upon), `cast_loop_1h cast_loop_staff` (gathers, held), `cast_throw_1h cast_throw_staff`, `cast_up` (calls from the sky), `cast_around` (ring), `channel_loop`, `blink_out blink_in`, `ride_idle ride_run`, `drink`, `cheer`, `fall_dead`.

## Judged
At 3440 by 1440 and 1600 by 900 from where the player's eye is: the hero is about a fifth of the picture's height, a mob less. Shapes must read there.
