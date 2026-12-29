---
name: make-sfx
description: Make or find a sound effect for Zite World (a tap, a step, a hit, a swing, a spell, a monster's cry, a pickup, a chest, a menu sound, a place's air). Baldr's library first, then a free recording, soundbox for beasts and crowds, layers of recordings where no single one will do. Use when Robin or Roland, GD says "make a sound for X", "the hit needs more weight", "we need a dragon roar", "the tap is too sharp", or a wave of the game's sound-demands.md is due.
---

# A sound effect

Never touch `C:\dev\Zite World\Game Developer`. `C:\dev\Baldr\craft\sound.md` holds the method and the numbers, `docs\pipeline.md` the commands. Names, count, length and size come from the game's `docs\sound-demands.md`.

## 1. What it must do

One line in the source's head: what happens on screen, when it plays, how long it may be, what must be heard first. If the game has a sound for it already, what is wrong with that one, in Robin's words.

## 2. Find it

1. `node tools\fetch-common-sounds.mjs --list <words>`: a sound that fits is **taken, not remade**. Say in the notes which came from the library.
2. A free recording (section 2 of `craft\sound.md` says from where, and which sites a script may not fetch from). **List each download for Robin and wait for his yes.**
3. A beast, a bird, a crowd, a monster: soundbox, six takes of one whole sentence (section 3 there has words that worked). Measure, keep the best, throw the rest away.
4. **A reference he likes** stands beside whatever is made new. No reference: offer two or three, the plain recording among them.

## 3. Build and measure

- Measure every single recording before it is layered: its head's silence, its attack, its bands. Bring them to one level first.
- Layer in `sfx\<set>\build.js` with `tools\sfxkit.js`, body first, attacks on the same millisecond, the slap the loudest. Three to eight takes of what repeats.
- `python C:\dev\Baldr\tools\soundbox.py measure NEW --against REF`. A slow attack beside a fast front means a low layer is louder than the knock: turn it down. A second peak 10 ms later is a layer that starts late.
- For a phone: not nine tenths under 250 Hz.

## 4. Deliver

- Level against this game's anchor, pack, check the loops (`docs\pipeline.md`, steps 6 to 8).
- `NOTES.md`: why, what it is made of, the measures, the gains, origin and licence, what is for Robin's ear.
- The preview into the chat, the sounds on his phone page, the paths and names to Roland, GD; log, catalog, feedback.
- Tell him where to hear it in the game once it is wired. His pick goes in; the others move to `out\_archive\`. Never rename a file the game plays without telling Roland, GD.
