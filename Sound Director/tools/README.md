# The tools

One line and the command for each. `tools\paths.json` says where Sonic Pi and ffmpeg are on this PC and which port the viewer uses; the `.cmd` files carry the Sonic Pi folder in a line at their top. Everything else is relative to the studio folder. `docs\pipeline.md` says how they fit together.

| Tool | What it does | Command |
| --- | --- | --- |
| `fetch-common-sounds.mjs` | takes sounds and music out of Baldr's library with their levels and credit lines | `node tools\fetch-common-sounds.mjs --list wolf`, then `... wolf_howl world/steps --to DIR` |
| soundbox, in Baldr | a sound or a song from a sentence, our tune played anew; also cuts, levels, varies and measures any file | `python C:\dev\Baldr\tools\soundbox.py --help` |
| `music\band\play.js` | a song written as rows of signs, played on recorded instruments | `node music\band\play.js village` |
| `sfxkit.js` | the kit an effect is built with in Node: cut, filter, pitch, mix, fade, level, save; also measures | `node tools\sfxkit.js env FILE`; in a `build.js`: `require('../../tools/sfxkit.js')` |
| `sfx-ogg.js` | a levelled set as the game's files, one OGG a sound, with where its loudest moment lies | `node tools\sfx-ogg.js out\sfx\<set>` |
| `loop-joins.js` | whether a packed loop ticks where it closes | `node tools\loop-joins.js FILE.ogg ...` |
| `sonicpi-play.cmd` (+ `.rb`) | plays a Sonic Pi file through a headless engine, audibly, for N seconds; prints every log and error line; exit 1 on an error. `--silent` to check for errors without sound. | `tools\sonicpi-play.cmd FILE.rb [SECONDS] [--silent]`, `-e "play 60"`, `-` for stdin |
| `sonicpi-gui.cmd` (+ `.rb`) | sends code into Robin's open Sonic Pi app (ports and token from its `gui.log`); use it while his app is open, since two engines fight over the sound device | `tools\sonicpi-gui.cmd FILE.rb`, `-e CODE`, `--stop` |
| `sonicpi-record.cmd` | records a file to a 48 kHz 24-bit WAV in real time through `record.rb` | `tools\sonicpi-record.cmd OUT.wav SECONDS FILE.rb [SEED]` |
| `record.rb` | the studio's recorder: asks the spider to record the way the app's Rec button does (Sonic Pi's own `headless-record.rb` writes nothing); `--silent` mutes the engine's audio session while it records | `ruby.exe tools\record.rb -o OUT.wav -d SECONDS -f FILE.rb [-s SEED] [--silent]` |
| `appmute.ps1` | mutes or unmutes one program's Windows audio session (the per-app volume), nothing else | `powershell -ExecutionPolicy Bypass -File tools\appmute.ps1 mute\|unmute\|list "Sonic Pi - SuperSonic"` |
| `unmute.cmd` | unmutes the engine after a silent run that died before unmuting (an engine must be running) | `tools\unmute.cmd` |
| `render-track.js` | the track renderer: records two passes, cuts the seamless loop at the marker, measures, prints the loudness of every bar, writes `manifest.json`; `--quick` one pass, no seam; `--deliver` copies to `out\music\<name>\` | `node tools\render-track.js music\<place>\<name>.rb [--quick] [--deliver] [--out DIR] [--audible]` |
| `render-sfx.js` | records a sound source once, splits it at the silences into its variations, trims and normalises each, writes a manifest; `--deliver` copies to `out\sfx\<category>\` | `node tools\render-sfx.js sfx\<category>\<name>.rb [--deliver]` |
| `wavtool.js` | the measurements and cuts: info, onset, loopcut, cut, seam, bars, trim, split, diff, sum (run it bare for the list) | `node tools\wavtool.js info FILE.wav` |
| `sfx-level.js` | levels a set against itself: mono, held to length, peak -1 dBFS, a gain per sound from a spec of targets; `--weighted` as the ear hears, `--anchor FILE:GAIN` against a sound the game already plays | `node tools\sfx-level.js out\sfx\<set> sfx\<set>\_levels.json --weighted --anchor out\sfx\<first>\<name>_1.wav:1.0` |
| `sfx-measure.js` | the numbers a strike is judged by: length, attack, decay, centre, the four band shares, weighted loudness | `node tools\sfx-measure.js work\sfx\<set>\<name>_*.wav` |
| `sfx-preview.js` | lays a set's sounds on a timeline at their gains, for listening | `node tools\sfx-preview.js out\sfx\<set> out\sfx\<set>\preview.wav sfx\<set>\_tour.json` |
| `mp3.js` | WAV to MP3 for listening (ffmpeg when lamejs is not installed) | `node tools\mp3.js IN.wav [OUT.mp3] [KBPS=160]` |
| `sprite.js` | packs a wave's levelled sounds into one OGG audio sprite with a spritemap JSON, plus every sound as a loose OGG | `node tools\sprite.js sfx\<set>\_sprite.json out\sfx\<set>\game` |
| `serve.js`, `viewer.cmd` | the local viewer on http://localhost:<port>/ (serves `viewer\index.html` and `out\`) | `tools\viewer.cmd` or `node tools\serve.js [PORT]` |
| `transcribe.js` | an inspiration track to notes (Basic Pitch on the CPU, about two minutes a song; needs `npm install`) | `node tools\transcribe.js "Inspiration\<file>.mp3"` |
| `study.js` | the notes to the piece's structure: tempo, key, chords, bass, lead, phrases, as Sonic Pi code and a report | `node tools\study.js work\study\<slug> [--bpm N]` |
| `recreate.js` | a study's notes played with the studio's own voices, to hear a transcription | `node tools\recreate.js work\study\<slug>` |
| `transcribe-all.cmd` | transcribes and studies every track in `Inspiration\` not yet done | `tools\transcribe-all.cmd` |
| `test-hello.rb` | four bell notes: the smallest test that the engine works | `tools\sonicpi-play.cmd tools\test-hello.rb 3` |

Not in this folder: `work\queue.sh` (made per game, `docs\pipeline.md`) runs renders one after another, since only one engine can run at a time.

Zite World's own, in Python (2026-12-30):

| Tool | What it does | Command |
| --- | --- | --- |
| `lab.py` | cutting, filtering, measuring; the others stand on it | (imported) |
| `pack.py` | the game's `index.json` and `CREDITS.md` with ours laid over; says what is still silent | `python tools\pack.py`, `python tools\pack.py lacks` |
| `whole.py` | opens every file of the delivery: whole, right length, within the budget | `python tools\whole.py` |
| `seam.py` | songs and beds: the join, holes, left against right | `python tools\seam.py music_ air_` |
| `tour.py` | many effects in one MP3, each as loud as in the game | `python tools\tour.py out\<drop>\x.mp3 [--gap .45] [--loops 9] name "pattern*"` |
| `..\music\hall\medley.py` | a taste of many songs in one MP3 | `python music\hall\medley.py out\<drop>\x.mp3 title sunblossom:c` |
| `mix\record.sh` | the running game on tape, silently: whole, effects, world, music apart, and a list of every sound that began (scenes in `mix\mixbot.gd`: stair stairsand seastorm sunk legend scrolls millrain pet mounts alone; his blows: weapons longfight axefight sparks, and `keys` for dodge, ring and map by the real keys; `COPY=1` runs in the copy of the game under `work\copy`, robocopy it there first; `stairsand` in a run of its own; camp city coast warrior5 mage60 boss_<id> ride grind walk) | `sh tools/mix/record.sh camp 60`; new levels: `TO=after_ sh tools/mix/record.sh mage60,boss 60 mine=1`. `LIGHT=1`: beside somebody who plays, no window and no film, in real time. Drop 18: storms bladestorm twohands wildfire |
| `mix\blades.py`, `mix\peaks.py` | does the whoosh go with the blade, and the hit with the landing (of the scene `weapons`); when each take of a sound is loudest | `python tools/mix/blades.py weapons`; `python tools/mix/peaks.py swing_light` |
| `mix\measure.py` | weighs a recording: music, air and effects against each other, what is drowned, the limiter, repeats, names without a sound; `--mp3` for listening | `python tools\mix\measure.py mage60 after_mage60 [--mp3 out\<drop>\x.mp3]` |
| `mix\mix.json` | the mix: how much each family goes up or down over its render; the starter's own rows; the gaps. `pack.py` lays it on | (edited by hand) |
| `mix\songs.py` | from a recording: which song from when to when, how much of the fighting has one, and whether a voice comes sooner than its pause allows | `python tools\mix\songs.py grind boss_zithrael` |
| `mix\test_over.py` | is a sound heard over a fight: lays it on an old recording at 40 places and says how far its best octave stands out | `python tools\mix\test_over.py after_warrior5 "drop_.*"` |
| `mix\story.py` | a listening file told in order, over a recording of the game or over nothing | `from story import tell` (its head shows how) |
