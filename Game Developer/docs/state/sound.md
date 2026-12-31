# Sound and music

Owner of the code: Roland, GD (`game/src/snd.gd`, `game/src/score.gd`). Owner of what is heard: Melvin, SD (`Sound Director/out/`, taken whole).

## How it works

- **Any sound:** `Snd.play("take")` for his own and the boards', `Snd.at("hit", where)` for the world. The names, their takes and loudness: `game/sounds/index.json` (1153 sounds, 35 pieces of music, 133 MB). A name without a sound is silent and is told of once.
- **What is heard because of where he is or what happens:** `score.gd`, with its numbers in `game/data/airs.json`: one row for each zone, one for hubs, one for Aurenhal and Hearthglade laid over the zone's.
  - `round`: birds, wind, water and so on, 0 to 1. `beds`: the zone's own long air, by day and by night. `now`: single sounds from somewhere round him, each with its pause.
- **Music, in this order:** the title; a boss; the hub; the zone. A piece plays once, then a long quiet. A boss has its own song, or its zone's, or one of three; with a new act the song may change (`boss_<id>_<act>`).
- **In a fight** what plays goes on. A new piece waits for the end of the fight, 25 seconds at the most (`LONG`, mine): he who goes from fight to fight has music too.
- **A sound's own pause:** `gap` in its row of `index.json`, so many seconds before the same name sounds again (Skarn's cries of pain, a pack that wakes together).
- **With his head under water** (Melvin, SD's numbers): his own bed `water_under`; everything else dulled to 700 Hz in a fifth of a second (`Effects`, `World`), the music at half. What belongs to the water (`WET` in `snd.gd`) has a bus of its own, `Water`, and is heard as it is. His heart every two seconds of the last six of his breath; the deep first breath when he was down for more than eight.
- **A name that only finds its stand-in** is a fault in the test `sounds` (2026-12-30: Neil asked for `dive_in`, Melvin, SD had delivered `water_dive`, and nobody noticed). The table is `LIKE` in `combat/heard.gd`.
- **The ending's song** plays once when King Zithrael falls, 150 seconds.
- **His blows** (Melvin, SD, drop 17, 2026-12-31; nobody has heard them in the game): the swing and the hit go by what he holds (`Hero.arms`; `SWINGS`, `BITES` in `combat/heard.gd`). `Heard.swing(loud, lands)` is given the seconds that `Moves.play` returns, and waits so that the swing is loudest just before it lands. Struck himself: `struck_plate`, `struck_cloth`.
- **A long fight must not tire:** small blows make him groan at most every 7 s, a foe cries at a plain blow every 4 to 7 s; at a hard one or a crit always.
- **Small joys:** level, learning, coins, a find by its rarity, quests, waystones, rising again.
- **His loudness:** four bars in the settings: all, effects, world, music (0.8, 0.8, 0.7, 0.35 to begin with; mine).

## How the files are read

- **No file is read in the middle of a frame** (Keith, 2026-12-30: a song or the first bird cost up to 40 ms on the way into a town). What is wanted and not there yet is read beside the game.
- **A bed and a song** begin when they are read: 28 ms after they were asked for, in the test. A song is chosen and read as soon as its turn is known, so in a long fight it still comes after 28.6 s.
- **What the hero, the fight and the boards use** is read in the first seconds of the game, the boards first (about 1,240 files). **A creature's voice** is read when he comes near its place (`camps.gd`).
- **What warns is never left out:** if it is not read yet it is heard late. Only small life (`SMALL` in `snd.gd`: steps, birds, crickets, drops) is left out for once, when it would come more than 0.15 s late.
- `Snd.ahead("name")`: read this sound, bed or piece now, it will be wanted. `Snd.waited` and `Snd.left_out` tell a test how long was waited and what was left out.
- **What is read stays read until the game is shut, as before.** In memory: 38 MB for the first reading (2 s, on a busy computer 12; no frame over 5 ms), a creature's voice about 0.3 MB, a song 2 to 3 MB; 154 MB if he hears every sound there is in one sitting.

## Rules that hold

- Never two songs at once; never silence cut hard: all goes over by itself.
- Every test is silent (`Snd.muted`), and `Snd.heard` says what was asked for.
- Everything is made for this game; origin and licence in `game/sounds/CREDITS.md`.

## How it is tested

`sh tools/play.sh sounds C:/folder`: every name asked for in the code and the data has a sound, every file opens, a fight, a boss, a town and a zone ask for what they should; a bed and a song nobody has read yet sound within a second, a warning a second late is still heard, the song in a long fight comes in time. `bosses` says of each boss whether every sound that warned was heard.

## Not tried

- **No human has heard the game.** Melvin, SD measures the mix from recordings; how it feels is Robin's to say.
- How it sounds with forty foes at once, and whether a song grows tiresome after an hour.
