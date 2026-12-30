# Sound direction

The rules for Zite World's sound. Decided by Melvin, SD on 2026-12-30 ("mine") unless a name stands beside it, for Robin wanted no questions asked in the big build. All of it may be changed when he has heard it.
What holds for every game is in `C:\dev\Baldr\craft\sound.md` and `music.md`.

## The sentence

**Wonder.** Harp, wooden flute, strings, a soft choir, celesta and hand drums; each zone has a voice, a key and a step of its own and a tune one can hum; and the same four notes, **the call of the Zite**, are hidden in every piece (Roland, GD, 2026-12-30).

**The call of the Zite:** the 1st, 5th, 9th and 10th step upward: D A E F# (in minor the last a half step lower). It lies on celesta or harp in every song, opens the title, is what a level, a legendary find, a quest done and a waystone play, and comes back broken in Evernight. Zithrael's own tune is the call turned round and falling.

## Sounds

- Magic is rich and bright, never harsh: it is heard thousands of times. Fire breathes and cracks, frost rings like glass, thunder snaps and hums (Roland, GD).
- Steel has weight: real recordings, the slap first and loudest, within 25 ms. What the blade meets decides the sound: flesh, wood, stone, armour, slime, bone, ghost.
- All tones of the magic lie in D, so that ten spells at once are still sweet.
- A mob is known by its throat: call, attack, hurt, death. A boss is heard over its whole lair. **What is coming is heard before it comes**: every special has a tell that rises until it happens.
- The boards: glass over wood, soft. The greater the joy, the further it goes into the call.
- How loud: a common blow is as loud as the starter's sword (`hit`); a cast 7 to 9 dB under it; a great spell or a boss's blow 4 to 8 over it; the boards 10 to 20 under; the air of a place 14 to 17 under.

## Places

| Place | Key, beats a minute | Who leads | The step |
| --- | --- | --- | --- |
| Title | D, 78 | celesta, flute, then violins, horns and choir | broad, it grows to the full band |
| Sunblossom Valley | G, 104 | wooden flute over a harp | walks |
| Hearthglade | C, 96, in three | tenor recorder, ocarina, kalimba | by the fire |
| Moonwhisper Woods | E Dorian, six eighths | ocarina and celesta | sways, half in the dark |
| Dragonspine Mountains | C minor, 92 | horns over a cello that marches | climbs |
| The Crownlands | B flat, in three | oboe, flute, harp | the city's tune out in the fields |
| Aurenhal | B flat, 88 | cellos, violins, horns, choir | the great theme |
| Golden Sands | D with a flat second and a sharp third, 108 | oboe, strumstick, hand drums | a caravan |
| Mistveil Marshes | B minor, in five | low clarinet, kalimba | limps, one foot in water |
| Frostfang Peaks | F sharp minor, 80 | psaltery, chimes, glasses, a far horn | stands still and wide |
| Stormbreaker Coast | A minor, six eighths, quick | fiddle, then all | under sail |
| Evernight Kingdom | B flat minor, 66 | a cello, soft piano, choir | slow, a night that hums |
| Small hubs | F, 138 in three | clarinet, fiddle, strumstick | a dance |
| Bosses 1: beasts | D minor, 146 | horns, violins, war drums | the hunt |
| Bosses 2: giants, stone | G minor, 116 | trombones, men's choir, anvil | heavy |
| Bosses 3: the dark ones | E minor, 134 | plucked psaltery, strings that tremble, choir | creeps, then runs |
| Zithrael, three acts | C minor, 140; 100; 152 | choir and horns; glass and a heart; then the title's tune breaks through in C major | the end of the story |
| The ending | D, 70 | piano, recorder, cello, then all | the title come home |

## Composing

- The tune first; one leads at a time; the lead 5 to 8 dB over the rest; something new every 8 bars.
- A song is 100 to 175 s and is made as a circle: its last bar leads into its first. The lands' pieces end quietly, for the game lets them out and rests half a minute; boss pieces and the title go round.
- Real drums in a fight, no drum machine; no lullaby drift.
- Before it is rendered a song is read on paper: `python music\hall\dry.py` (has each instrument each note), `python music\hall\rubs.py` (do held notes rub).
