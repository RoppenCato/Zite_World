# Pipeline: the commands, from a source to a delivery

What good sound is, and which way to make it: `C:\dev\Baldr\craft\sound.md` and `music.md`. This page only says how it is done here. `tools\README.md` lists every tool. Nothing here touches
`C:\dev\Zite World\Game Developer`.

## How Zite World's own are made (since 2026-12-30; the ways further down still work)

- **Effects:** `python sfx\zw\<set>.py [names]` (the sets: `sfx\zw\README.md`), then `python tools\pack.py`. The anchor: the starter's `hit` (the sword) in the game's `index.json`.
- **Songs:** written in `music\hall\lands.py` and `foes.py`; `python music\hall\dry.py <song>`, `python music\hall\rubs.py <song>`, then `python music\hall\make.py <song>` (two minutes each, three at a time) and `python tools\pack.py`.
- **Check:** `python tools\seam.py music_ air_`. **A drop in one MP3:** `python tools\tour.py out\<drop>\<name>.mp3 names ...`.
- The recorded instruments lie in an older game's `work\samples` (path at the top of `music\hall\band.py`), all free ones (VSCO 2 CE, VCSL); our own four are made anew by `python music\hall\made.py`.

## A set of effects from recordings (the usual way, in Node, no engine)

1. `node tools\fetch-common-sounds.mjs --list <words>`, then `... <names> --to sfx\<set>\ref\library`.
2. What the library lacks: recordings into `sfx\<set>\ref\<pack>\`, unchanged, with a README of whose they are; or soundbox into `work\`.
3. **Measure each before using it:** `python C:\dev\Baldr\tools\soundbox.py measure FILES --against <one he likes>`, or `node tools\sfxkit.js env FILE` for its shape. Look for silence at its head.
4. One that only needs cutting: `python C:\dev\Baldr\tools\soundbox.py finish IN OUT [--cut 0.2 1.4] [--loop]`; takes of it: `vary IN OUT --takes 4`.
5. Layers: `sfx\<set>\build.js` with `tools\sfxkit.js` (`K.load, cut, onset, hp, lp, rate, mix, fade, norm, save`): one function a sound, three seeds, WAV masters to `out\sfx\<set>\`.
6. **Level:** `node tools\sfx-level.js out\sfx\<set> sfx\<set>\_levels.json --weighted --anchor <file>:<gain>`. The spec: `{ "<name>": { "target": dB against the anchor, "max": seconds, "use": "..." } }`.
   It writes a gain per sound into `<set>.json`; every file peaks at -1 dBFS. **This game's anchor: `hit`, the starter's sword (2026-12-30, mine).**
7. **Pack:** `node tools\sfx-ogg.js out\sfx\<set>` (one OGG a sound, with where its loudest moment lies), or for the web one file a wave: `node tools\sprite.js sfx\<set>\_sprite.json out\sfx\<set>\game`.
8. **Check** a loop's packed file with `node tools\loop-joins.js FILE`, and the whole set's preview: `node tools\sfx-preview.js out\sfx\<set> out\sfx\<set>\preview.wav sfx\<set>\_tour.json`, then `tools\mp3.js`.

## A song by the band (the usual way)

1. Copy `music\band\songs\village.js` (calm) or `quick-hands.js` (quick) to `music\band\songs\<name>.js`: tempo, chords, rows, tune. The signs are explained at the top of `play.js`.
2. `node music\band\play.js <name>`: 20 s, silent. It writes `work\music\<name>.wav` and `.ogg`, a loop of whole bars at -18 LUFS, and prints each bar's loudness: mend a bar 4 dB under its neighbours.
3. `SOLO="flute" RAW=1` before it renders one player alone: to measure, or for soundbox to play anew
   (`python C:\dev\Baldr\tools\soundbox.py cover work\music\<name>.wav "words" work\music\<name>-strings.ogg --stay 0.15 --bpm 84 --key "F major"`).
4. `node tools\loop-joins.js work\music\<name>.ogg`, then `node tools\mp3.js` for the chat, and deliver.

## Music or sound in Sonic Pi

For electronic music and tones. Sonic Pi 5.0.0 with its own Ruby, the engine at 48 kHz, **real time, and it needs an awake sound device**. `tools\paths.json` says where it is.

| Command | What it does |
| --- | --- |
| `tools\sonicpi-play.cmd FILE.rb [SECONDS] [--silent]` | boots a headless engine, plays the file **audibly** for N seconds (default 20), prints every log and error line; exit 1 on any error; `--silent` for an error check without sound. |
| `tools\sonicpi-gui.cmd FILE.rb` / `-e CODE` / `--stop` | sends code into Robin's **open Sonic Pi app**. Use it instead of the player while his app is open: two engines fight over the sound device. |
| `node tools\render-track.js FILE.rb [--quick] [--deliver] [--out DIR]` | the track renderer: records two passes, cuts the seamless loop, measures, prints every bar's loudness, writes `manifest.json`; `--quick` one pass and no seam; `--deliver` copies into `out\music\<name>\`. |
| `node tools\render-sfx.js FILE.rb [--deliver]` | records a sound file, splits it at the silences into its variations, trims and normalises each, writes `<name>_N.wav` and a manifest. |
| `node tools\wavtool.js info\|onset\|loopcut\|cut\|seam\|bars\|trim\|split\|diff\|sum ...` | the measurements and cuts (run it bare for the list). |

`tools\record.rb` is the recorder behind the renderers. Sonic Pi's own `headless-record.rb` writes nothing on Windows (it
talks UDP to an engine that records over TCP), so ours asks the spider to record the way the app's Rec button does. The
sound starts about 0.9 s into the file (1.4 s with `set_sched_ahead_time! 1`, which the tracks set so a heavy first bar
is not late). After the stop the engine takes seconds to close a big take; the recorder waits and asks again until
the file is there. The boot gets 45 s; "the engine did not come up" means the audio device is busy or gone.

**Silence (Robin, 2026-10-14: no sound while the studio works).** `--silent` (the renderers pass it by default;
`--audible` to hear a render) mutes the engine's own Windows audio session right after boot (`tools\appmute.ps1`) and
unmutes it at the end; the record tap sits before the mute. Windows remembers an app's mute, so a run that died before
unmuting leaves the engine silent until `tools\unmute.cmd` is run with an engine running. Silent runs use the studio's
own Sonic Pi home (`work\sp-home`) so their logs stay apart from Robin's.

### A track

The source is `music\<place>\<name>.rb`, started from `music\_template.rb`. Its shape:

1. **A header** in comments: the place and what the piece is for, then the lines the renderer reads (`# name:`, `# bpm:`,
   `# bars:`, `# beats:`, `# stems: full`), then the form as a table of bars, the hook as note names, and what changed
   from any earlier version.
2. `eval File.read('C:\dev\Zite World\Sound Director\music\_lib.rb')` loads the shared library (single quotes, so the
   backslashes stay): the instruments as lambdas `|note, beats, amp|`, the percussion, the notation (`parse_notes` for
   `F5:q. E5:e r:e Bb4+D5:h@70`, `sym_chord` for `Dm7`, `F/A`, `C7`), `hum` (seeded jitter), `shape` (phrase loudness),
   `play_line`, `stem_on?` and `marker`. `run_file` cannot do this: it starts the library as a separate run and the
   definitions are not there in time. A fight piece loads `music\_fight.rb` after it.
3. `STEM = :full` and `PASSES = 1`, exactly so: the renderer rewrites them. `SEED`, `MASTER` (the whole mix's level),
   `use_bpm`, `set_sched_ahead_time! 1`, `BARS`, `TOTAL`, the chord list, `section(b)`.
4. **The written lines** as strings in the notation, eight bars to a string, and `written STR, BARS, INST, AMP` which
   checks the length (a wrong bar count prints `LINE LENGTH` in the log and would drift every part after it).
5. **The parts**: `part_lead`, `part_bass` ... Each runs all the bars of one pass, computes everything and calls `hum`
   for every event it could play, and sounds only when `stem_on?(:tag)`. The bass part prints `bar N` to the log.
6. **The piece**: `marker` (a 6 ms click at beat one of pass one, outside every FX, the renderer's anchor), then threads
   that each open an FX room, start their parts inside it and sleep until the end (an FX block that returns tears its
   reverb down under the parts). Parts loop `PASSES.times`.

The conventions learnt the hard way are in `docs\sonic-pi-notes.md`.

### Rendering a loop

`node tools\render-track.js music\<place>\<name>.rb`: rewrites `PASSES = 2`, records `2L + 5` seconds to
`work\<name>\full_raw.wav`, finds the marker (the first sample above -40 dBFS) and cuts the second pass `[t0 + L, t0 + 2L)`
to `work\<name>\full.wav` as 16-bit, so the tails of the last bar lie under the first bar. It prints the peak, the RMS,
the seam step and the loudness of every bar. Two passes of a 90-second loop take about three and a half minutes, in real
time. Run it in the background and read `work\<name>\render.log`.

The numbers to pass: peak under -1 dBFS, RMS -22 to -16 dBFS, the seam step under 0.5 %FS,
the bar table showing the form (intro quiet, A, A' louder, B loudest, the bridge quiet, A again). A section quieter than
its neighbour is a hole and goes back to the source. Then `ffmpeg -i work\<name>\full.wav -af ebur128 -f null -` for the
LUFS against the GD's number.

**The seam.** `loopcut` blends the loop's last 40 ms toward the end of pass one, which runs straight into the loop's
first sample, so the step is small whatever is sounding. Still, write the last bar so nothing with a strong fundamental
crosses the loop point: the last note as `h. r:q`, not `w`. `--quick` renders one pass and cuts from the onset: for a first listen and
the levels, in half the time; not seamless.

**Many renders in a row.** Only one engine can run at a time. A small `work\queue.sh` runs the lines of
`work\queue.txt` one after another (each a render command) and stops at a line `END`; lines are added before `END` while
it runs. Start it in the background with its log: `bash work\queue.sh > work\queue.log 2>&1`. Read each finished job's
bar table before writing its notes.

**A ramp and a loop.** A boss or a fight that ramps up is two sources: `<name>-intro.rb` (rendered with
`--quick --out work\<name>-intro`) and `<name>.rb` (rendered with `--deliver`); the delivery holds both and a
`listen.mp3` (the ramp, then the loop twice) so Robin hears the join.

### A sound effect in Sonic Pi

The source is `sfx\<category>\<name>.rb` from `sfx\_template.rb`: `use_bpm 60` (times in seconds), a
`define` per sound taking a variation number, three layers at most (`sfx\_kit.rb` has the strike layers; load it with
`eval File.read('C:\dev\Zite World\Sound Director\sfx\_kit.rb')`), and at the bottom the variations played in a row with
a second of silence between them. The header has `# name:`, `# seconds:` (the whole run) and `# count:`.
`node tools\render-sfx.js FILE.rb` records it once, splits at the silences (regions above -50 dBFS separated by at least
0.3 s), trims each to -60 dBFS with 2 ms before and 10 ms after, normalises the peak to -1 dBFS and writes
`work\sfx\<category>\<name>_N.wav` with a manifest; `--deliver` copies to `out\sfx\<category>\`. Then
`node tools\sfx-measure.js work\sfx\<category>\<name>_*.wav` and read the numbers against the brief. **Check every
sample path before a render**: Sonic Pi plays nothing and says little when a path is wrong.

**A set written from one spec.** `sfx\_make.py` is the pattern: one Python file holds every sound of a set (name,
description, gap, the layer calls) and writes `sfx\<category>\<name>.rb` for each, so every source has the same header,
kit and variation loop. `python -I sfx\<category>\_make.py`, then render each (the queue does all of them).

**Decoding recordings to measure them.** Sonic Pi plays WAV, FLAC and OGG (not MP3). Play the files one by one on a slot
grid in a small file under `work\decode\` (`load_sample` them first, `sleep 2`, then `at [k * slot]`, slots of 3 s or
more), render it with `render-sfx.js`, read piece N as recording N; cut the hits to layer into `ref\cut\`.

## Delivery

```
out\music\<name>\     full.mp3 (to listen), <name>.ogg (the game's file), manifest.json (bpm, bars, loop_seconds,
                      loop_frames, sample_rate, peak, rms), <name>.rb (the source), NOTES.md; intro.* for a ramp
out\sfx\<category>\   <name>_1.wav ... (the masters), <category>.json (every sound, its files, lengths, gain),
                      preview.mp3, NOTES.md, game\<wave>.ogg + <wave>.json (the sprite), ref\README.md (licences)
```

`NOTES.md` says what it is, what changed and why in Robin's words, the measurements (peak, RMS or LUFS, the seam, the
bar table or the band shares), every file's size, the loop length in samples, how the game plays it, what is for Robin's
ear, what he decided and when. Then: the files **into the chat** (SendUserFile), the phone page republished, a line in
`docs\log.md`, the rows in `docs\catalog.md` and `docs\feedback.md`, a message to Roland, GD with the paths and the
names. Roland, GD copies the folder whole into the game.

## The phone page and the viewer

**The phone page** is `viewer\listen.html`, published as a claude.ai artifact (the Artifact tool: this file as
`file_path`, the audio as `files`). Its JSON block lists the tabs and the rows; the comment at its top says how to publish
and update. Write the page's URL here once it exists: **(the URL)**. Republish the same file with the audio under
`files` to update it; files passed are added or replaced, files left out are kept, `null` removes one.

**The local viewer** (`tools\viewer.cmd`, http://localhost:8778/ or the port in `tools\paths.json`) serves
`viewer\index.html` with everything under `out\`: every track with a `manifest.json`, played as the game would, with the
bar count, the per-bar loudness, the notes and the source; every sound with a JSON, a button per variation; grouped by
`out\music\catalog.json` (group, title, status, verdict, a line per delivery; kept by hand). A delivery is complete when
it shows there and on the phone page.

## The mix, in the running game (2026-12-30)

A sound's own level says little: what counts is what lies beside it. So the game itself is recorded and weighed:

1. `sh tools/mix/record.sh warrior5 60` plays a scene by itself, out of sight and without a sound in the room, and writes the
   game's buses to `work\mix\warrior5\`. A second takes two, and one may wait minutes at the gate: several scenes go in one
   run, with commas between. Always in the background, never two of ours at once.
2. `python tools\mix\measure.py warrior5` says how loud each part usually is, and which sounds nobody can hear.
3. Levels: a family in `tools\mix\mix.json`, one sound in its own script. Then `python tools\pack.py`.
4. The same scene again with `mine=1` (our levels, not the game's) and `TO=after_`, and both compared.

What we aim at, in the measure of `lab.weighted` at Robin's standard sliders (mine, 2026-12-30): the air about -38, calm music
6 to 7 over the air, a fight about -24 with its music 6 to 9 under it, a blow 15 to 20 over his own steps, the limiter hardly
ever at work.

## Studies of the inspiration tracks

`node tools\transcribe.js "Inspiration\<file>.mp3"` then `node tools\study.js work\study\<slug>` (the skill
`study-song`). Transcription runs on the CPU (about two minutes a song); not beside a render, which needs the CPU to
keep time. `npm install` in the studio folder once.

## Known faults

- **No playback device, no engine.** When the only output is the monitor's audio and the display sleeps, Windows has no
  playback device, the engine logs `Error opening Primary Sound Driver: "No driver"` and renders fail with "the engine
  did not come up". Keep the screen awake; check with `Get-PnpDevice -Class AudioEndpoint` (an output must show `OK`).
  Nothing in the studio can fix it.
- **Two engines.** Robin's open Sonic Pi app and a studio render fight over the device: use `sonicpi-gui.cmd` while his
  app is open, or wait.
- **Long tracks and the log.** Sonic Pi logs every synth call; a long track writes more than 1 MB, which was Node's
  default buffer; the renderers allow 1 GB. A render that dies with no error in the log: look here first.
- **A very long take may not save** (a 555 s recording ran to the end and then failed to save). Keep a take under about
  200 s; decode long sources in several takes.
- **A quick and a full render start from different onsets**, so quick files are not comparable sample for sample.
- **`work\` is scratch**: renders, takes and logs can always be made again from the sources. When it grows, gather what
  is finished into `work\_old-renders-<date>\` with a README for Robin to delete; keep `work\sp-home\` and the queue.
