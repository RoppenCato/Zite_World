# Drop 3t: the Goldsands' creatures and their two bosses (Percy, AD, 2026-12-30)

**What:** `out/game/models/mobs/`: scarab, rare_khepri, giant_scorpion, desert_bandit, bandit_archer, sand_spirit, mummy, mummy_priest; `bosses/`: sekhar, ankhamet. Mobs at most 12,900 triangles, bosses 37,600 and 38,200. The ideas are mine:
- the scarab pushes a carved sun wheel with its child on its back; Khepri carries a burning sun between the horns
- the scorpion's sting is a lantern with a moth at it
- a tall bandit with a laughing mask and a stolen teapot; a small archer on thick soles whose falcon wears a mask too
- the sand spirit is a whirl with a cracked golden mask, and a lizard on a sandal rides in it
- the mummy carries its wrapped cat, which swipes in the second blow; somebody looks out of one of the priest's jars, and he taps it shut
- **Sekhar** carries a ruined temple, a lost wagon and a young camel; at first only the ruin stands in the sand, then it rises
- **Ankhamet** wears the halves of his coffin like wings; when he dies he shuts himself in, falls, and one hand comes out and counts

**When each blow lands**, seconds (length of the movement)

| Creature | Blows and specials | Others |
|---|---|---|
| scarab, khepri | attack .41 (.90), attack2 .66 (1.17), cast shell open .42 to 1.28 (1.63), windup (.93), roll loop (.33, one turn about 2.6 m) | dazed loop 2.00, hit .53, death 1.63 / khepri 1.93 |
| giant_scorpion | attack .42 to .47 (.97), attack2 .55 (1.13), tail_strike .77 to .85 (1.73) | cast 1.63, hit .50, death 1.93 |
| desert_bandit | attack right .32 to .37, left .42 (.93); attack2 .42 to .53 (1.13); sand .52 to .60 (1.23) | cast 1.43, hit .53, death 1.63 |
| bandit_archer | shoot lets go .54 (1.17), arrow_rain lets go 1.08 (1.80), attack .28 to .33 (.87), attack2 .32 to .37 (.90) | cast 1.53, hit .53, death 1.63 |
| sand_spirit | attack .44 to .53 (.97), attack2 .49 to .60 (1.10), cast_go .15 (.53) | cast loop 1.20, whirl loop 1.20, hit .53, death 1.93 |
| mummy | attack .53 (1.17), attack2 .48 and .64 to .74 (1.17), drain .55 (1.23) | cast loop 1.23, hit .60, death 1.93 |
| mummy_priest | attack .47 to .50 (1.10), attack2 .50 (1.13), cast_go .08 to .17 (.53), mend pours .7 to 1.2 (1.73), curse .75 (1.53) | cast loop 1.53, hit .53, death 1.93 |
| sekhar | attack .64 (1.37), attack2 .63 (1.43), tail_line .95 (2.13), poison_pool .63 to .66 (1.43), burrow all under 1.0 (1.23), emerge out .6 (1.43), cast deepest .76 to 1.0 (1.83) | roar 1.83, enter 3.23, hit .63, death 3.03 (tail down at 2.2) |
| ankhamet | attack .50 (1.13), attack2 .60 (1.33), cast_go .15 (.53), sun_beams open .87 (1.93), raise_guards knocks .27 and .59, hands up .81 (1.83), royal_curse .76 to .90 (2.03) | cast loop 2.40, roar 1.93, enter 3.43, hit .63, death 4.23 |

**Speed at which the foot stands still** (walk / run, m/s, for `paces`): scarab and khepri .53 / 3.12; giant_scorpion .66 / 2.59; desert_bandit 1.78 / 8.1 (rough); bandit_archer 1.20 / 3.95; mummy .84 / 3.26; mummy_priest 1.36 / 4.32; sekhar 1.33 / 5.60. The sand spirit and Ankhamet float: their lowest point is at nought, so the game's hover lifts them.

**Weak:** the claws of Sekhar and the scorpion sink a little into the ground in death; the priest's robe lies stiff when he is dead; the archer's quiver stands a little off her back; Ankhamet's counting hand is small from afar.
**Not tested:** nothing seen in the game, and nobody has seen them move, only stills of each movement. Bandit, archer, scorpion and spirit were built once more at the end to get bones for the game's effects; after that they were seen only standing.
**What the game can do so that they show as made:** `out/FOR-THE-GAME.md`, points 1, 7 and 8.
**Origin:** made here by script (`tools/zite/make/mobs_a/`, one a creature).
