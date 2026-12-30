# Sound and music

Owner of the code: Roland, GD (`game/src/snd.gd`, `game/src/score.gd`). Owner of what is heard: Melvin, SD (`Sound Director/out/`, taken whole).

## How it works

- **Any sound:** `Snd.play("take")` for his own and the boards', `Snd.at("hit", where)` for the world. The names, their takes and loudness: `game/sounds/index.json` (1089 sounds, 35 pieces of music, about 111 MB). A name without a sound is silent and is told of once.
- **What is heard because of where he is or what happens:** `score.gd`, with its numbers in `game/data/airs.json`: one row for each zone, one for hubs, one for Aurenhal and Hearthglade laid over the zone's.
  - `round`: birds, wind, water and so on, 0 to 1. `beds`: the zone's own long air, by day and by night. `now`: single sounds from somewhere round him, each with its pause.
- **Music, in this order:** the title; a boss; the hub; the zone. A piece plays once, then a long quiet. A boss has its own song, or its zone's, or one of three; with a new act the song may change (`boss_<id>_<act>`).
- **In a fight** what plays goes on. A new piece waits for the end of the fight, 25 seconds at the most (`LONG`, mine): he who goes from fight to fight has music too.
- **A sound's own pause:** `gap` in its row of `index.json`, so many seconds before the same name sounds again (Skarn's cries of pain, a pack that wakes together).
- **The ending's song** plays once when King Zithrael falls, 150 seconds.
- **Small joys:** level, learning, coins, a find by its rarity, quests, waystones, rising again.
- **His loudness:** four bars in the settings: all, effects, world, music (0.8, 0.8, 0.7, 0.35 to begin with; mine).

## Rules that hold

- Never two songs at once; never silence cut hard: all goes over by itself.
- Every test is silent (`Snd.muted`), and `Snd.heard` says what was asked for.
- Everything is made for this game; origin and licence in `game/sounds/CREDITS.md`.

## How it is tested

`sh tools/play.sh sounds C:/folder`: every name asked for in the code and the data has a sound, every file opens, a fight, a boss, a town and a zone ask for what they should.

## Not tried

- **No human has heard the game.** Melvin, SD measures the mix from recordings; how it feels is Robin's to say.
- How it sounds with forty foes at once, and whether a song grows tiresome after an hour.
