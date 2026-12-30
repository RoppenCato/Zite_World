# Drop 8: the mix, measured in the running game

By Melvin, SD, 2026-12-30. **Nobody has heard it.** The game was recorded by itself, silently, and weighed; every level is mine.

**Hear it:** the game's own sound, as it comes out of the speakers at the standard sliders:
- `fight.mp3` (1:58): a level 5 warrior against wolves and goblins; from 0:42 Skarn, the Crystal Colossus.
- `zithrael.mp3` (2:00): King Zithrael, the newest and truest of the three: 0:02 the first act, 0:46 the second, 1:32 the third. `fight.mp3` is from before the pauses: Skarn cries far oftener there than in the game now.
- `walk.mp3` (4:02): the camp; 0:39 the road on foot; 1:24 he calls the stag and rides; 1:47 Millbrook; 2:42 the Crownlands; 3:23 he gets off; 3:28 Aurenhal.
  (The hooves were turned down 3 dB after the recording, here and in the game's files alike.)
**The game's files:** `out/game/sounds/` (`index.json`, `CREDITS.md`, two new files `mount_cast_*.ogg`, two more takes of every boss's cry of pain).

## What was wrong

| Found | Before | Now |
| --- | --- | --- |
| The music was no louder than the wind and the birds of the place | 0 to 1 dB over the air; on the stormy coast 3 under it | 6 to 7 dB over |
| In a fight the music was gone | 15 dB under the blows | 8 dB under |
| With a boss the same | 13 dB under | 6 under with Skarn, 9 to 10 with Zithrael and Vexweave |
| One's own steps could not be heard | -47 on grass | -43: heard when it is quiet, not in a fight |
| The city had no people in it | the crowd 11 dB under the air | 3 under |
| No sea at the water's edge | 17 dB under the air | 9 under, the waves 4 up |
| Thunder was a mutter | -46 | -36 |
| A burn, a wound, a full charge: never heard | 8 to 16 dB under the rest | 5 dB up |
| A mob's cry of pain lay over the spell that hit it | | 2 dB down |
| A boss had two cries of pain, 40 in a minute | 2 takes | 4 takes, 16 in a minute |
| Four hooves a second lay nearly as loud as the song | 4 dB under it | 7 under |
| Calling a mount was silent (`mount_cast`) | no sound | two notes whistled while light gathers |

The numbers are decibels as the ear weighs them; 10 is about twice as loud.

**Good as it was:** nothing cuts off: the limiter hardly works: most with King Zithrael, 13 thousandths of a second in two minutes, 3 dB at the most. At most 20 sounds at once
of 24. Every name asked for in these scenes has a sound now. Most great spells stand 10 to 20 dB clear of the fight round them; Frost Ring, Chain Lightning and
Crystal Tomb only 1 to 3, which I leave until Robin has heard them.

## The pauses and the song in a fight (after Roland, GD's 024e937)

Recorded again with both lines in the game: Skarn, Vexweave, King Zithrael through his three acts, and a warrior who goes from fight to fight for three minutes.

| | Before | Now |
| --- | --- | --- |
| Skarn's cries of pain | 38 to 41 a minute | 16 (17 were reckoned) |
| Vexweave's, King Zithrael's | not recorded | 17 and 18 a minute, never sooner than 2.5 s |
| A song for him who never stops fighting | none in the magician's minute | from 0:42 on, in 72 % of the fighting |
| King Zithrael's songs | not recorded | each begins with its act, no hole between |

What that showed, put right in my index: a boss's cry, now that it is rare, 3 dB up (it lay 4 to 5 under the blow); Zithrael's songs up 1, 3.5 and 1 dB and the
Evernight's air 1.5 down (his songs stood only 3.5 over it); `slowed` at most every 5 s (Vexweave's web laid it on 75 times in 75 seconds); one bite every 0.3 s
from a brood (her young bit 51 times a minute; it is still 45, for they are many).
Recorded once more with these levels: his songs 7 dB over the air in all three acts, the cries level with the blow, `slowed` 7 times a minute and not 60.

**One line more, if you will** (`snd-long.patch`): the song in a fight comes after 40 to 44 seconds and not after 25, since every frame of the fight pushes it another 6 to
14 seconds on until the 25th. So it would be 27 to 30. Reckoned, not tried in the game:

```gdscript
	if fighting and not great and clock < due + LONG: rest = minf(maxf(rest, clock + randf_range(6.0, 14.0)), due + LONG)
```

Vexweave has no song of their own: every boss but King Zithrael shares three (`boss_1` to `boss_3`).

## To know

- The level a sound has in `index.json` is now its render's plus the mix's: `tools/mix/mix.json`, with a reason for each.
- A level taken over by hand in the game's `index.json` for one of our sounds is overwritten the next time I pack; tell me instead.

**How it was measured:** `tools/mix/` (`docs/pipeline.md`, "The mix"). Camp by day, a level 5 warrior with wolves, boars and goblins, a level 60 magician with every
great spell, Skarn, the city, a stormy night on the coast, riding: a minute each before. After: the warrior, the magician, Skarn, the coast, and the walk from the camp to the city.

**Not tested:** the other sixteen bosses; a phone or a headset; the ear.

**Origin and licence:** nothing new from outside. `mount_cast` is the band's flute (Versilian, CC0) and our own reckoned light; the bosses' cries are cut from
the same sources as before, name by name in `out/game/sounds/CREDITS.md`.
