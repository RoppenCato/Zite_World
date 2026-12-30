# Drop 8: the mix, measured in the running game

By Melvin, SD, 2026-12-30. **Nobody has heard it.** The game was recorded by itself, silently, and weighed; every level is mine.

**Hear it:** the game's own sound, as it comes out of the speakers at the standard sliders:
- `fight.mp3` (1:58): a level 5 warrior against wolves and goblins; from 0:42 Skarn, the Crystal Colossus.
- `walk.mp3` (4:02): the camp; 0:39 the road on foot; 1:24 he calls the stag and rides; 1:47 Millbrook; 2:42 the Crownlands; 3:23 he gets off; 3:28 Aurenhal.
  (The hooves were turned down 3 dB after the recording, here and in the game's files alike.)
**The game's files:** `out/game/sounds/` (`index.json`, `CREDITS.md`, two new files `mount_cast_*.ogg`, two more takes of every boss's cry of pain).

## What was wrong

| Found | Before | Now |
| --- | --- | --- |
| The music was no louder than the wind and the birds of the place | 0 to 1 dB over the air; on the stormy coast 3 under it | 6 to 7 dB over |
| In a fight the music was gone | 15 dB under the blows | 8 dB under |
| With a boss the same | 13 dB under | about 6 under |
| One's own steps could not be heard | -47 on grass | -43: heard when it is quiet, not in a fight |
| The city had no people in it | the crowd 11 dB under the air | 3 under |
| No sea at the water's edge | 17 dB under the air | 9 under, the waves 4 up |
| Thunder was a mutter | -46 | -36 |
| A burn, a wound, a full charge: never heard | 8 to 16 dB under the rest | 5 dB up |
| A mob's cry of pain lay over the spell that hit it | | 2 dB down |
| A boss had two cries of pain, 40 in a minute | 2 takes | 4 takes, and see the line below |
| Four hooves a second lay nearly as loud as the song | 4 dB under it | 7 under |
| Calling a mount was silent (`mount_cast`) | no sound | two notes whistled while light gathers |

The numbers are decibels as the ear weighs them; 10 is about twice as loud.

**Good as it was:** nothing cuts off: the limiter stepped in for less than a thousandth of a second in any scene, by 1.7 dB at the most. At most 20 sounds at once
of 24. Every name asked for in these scenes has a sound now. Most great spells stand 10 to 20 dB clear of the fight round them; Frost Ring, Chain Lightning and
Crystal Tomb only 1 to 3, which I leave until Robin has heard them.

## One line for `src/snd.gd` (Roland, GD)

`snd-gap.patch` beside this: `_play` reads a `gap` from the sound's row, so many seconds before the same name sounds again. My index has them already
(they do nothing without the line): a boss cries out every 2.5 s at the most (Skarn 41 times a minute becomes about 18), a pack that wakes calls once and not
as one great noise (`GAP` still names the animals of the starter: "wolf", "boar"), two mobs that strike in the same tick are heard once.

```gdscript
	if loud <= 0.0 or clock - float(said.get(n, -9.0)) < float(e.get("gap", GAP.get(n, 0.018))): return
```

Not tried in the game: I do not edit your files. The counts are reckoned from the recording.

## To know

- No new song begins in a fight; whoever goes from fight to fight in one place hears no music there. It is as the game was made; tell me if it should be otherwise.
- The level a sound has in `index.json` is now its render's plus the mix's: `tools/mix/mix.json`, with a reason for each.
- A level taken over by hand in the game's `index.json` for one of our sounds is overwritten the next time I pack; tell me instead.

**How it was measured:** `tools/mix/` (`docs/pipeline.md`, "The mix"). Camp by day, a level 5 warrior with wolves, boars and goblins, a level 60 magician with every
great spell, Skarn, the city, a stormy night on the coast, riding: a minute each before. After: the warrior, the magician, Skarn, the coast, and the walk from the camp to the city.

**Not tested:** other bosses than Skarn; a phone or a headset; the ear.

**Origin and licence:** nothing new from outside. `mount_cast` is the band's flute (Versilian, CC0) and our own reckoned light; the bosses' cries are cut from
the same sources as before, name by name in `out/game/sounds/CREDITS.md`.
