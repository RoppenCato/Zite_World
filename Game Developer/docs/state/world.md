# The land as seen: ground, grass, plants, water, sky, light, weather

Owner: Keith. Code `game/src/world/` (not `zones.gd`, `places.gd`), shaders `game/shaders/` (not `fx/`), the light of every zone `game/data/moods.json`. What others call stands in the head of `world.gd`. The land's data is Ross's (`tools/worldgen/README.md`), what is built is Chuck's (`places.md`), the models are Percy, AD's; for a name without a model `standin.gd` makes a plant by rule.

**The look** (mine, after Robin's "magic and wonderous", "lighting and color should look beautiful", "it should not look like my 3D survival game"): a painted storybook of light. No ink line. Warm sun, violet-blue shade, light through leaves and grass, a rim of light on whoever moves, far things paler and cooler. A spell is a real lamp and lights ground, grass and figures.

## What there is

| Part | Files | How |
| --- | --- | --- |
| light | `light.gdshaderinc`, `look.gd` | one answer to light for everything: two soft steps, a warm edge, coloured shade, the air, the wind. `Look.mat("thing" "built" "figure" "plant" "crystal")` |
| the hour | `sky.gd moods.gd`, `moods.json` | 40 minutes a day, sun up 5.8 to 20.8. Colours by the hour, over them each zone's own. Zones with a clock of their own: Moonwhisper stays between dusk and night, Evernight at midnight, the Crownlands keep their gold, Frostfang a low sun. Going from zone to zone the light follows in 2.5 s |
| sky | `heaven.gd`, `heaven cloud aurora` | painted clouds on cards, stars, galaxy, a great moon over Evernight, aurora |
| ground | `terrain.gd`, `ground` | squares of 32 x 32 cells, 2 m near the eye, larger far off; eight kinds of ground under the painted colour of the map; walls of rock in beds and blocks |
| grass | `grass.gd`, `grass clover flower pebble` | rings round the eye: fine turf, clover and small flowers to 17-24 m, blades to 34 m, tufts to 96, broad tufts to 240. Bends for wind and feet; none stands right before the eye |
| plants | `plants.gd`, `plant_many crystal_many far` | 104,000, in blocks of 64 m; far off a picture on a card, taken at the start from eight sides. What stands between the eye and the hero thins out |
| shade | `crown.gd` | a map from above, 1 m a point: less sky under crowns and along walls; past the real shadows it stands for them; where blossom hangs, petals fall and lie |
| water | `water.gd`, `water` | lakes, rivers, sea, the marsh as a dark mirror (sky, clouds and a dark line of wood lie in it; the wood is painted, not what really stands there), ice, glowing pools; surf only on flat shores |
| air | `motes.gd`, `motes shaft` | pollen, petals, fireflies, wisps, snow, sand, rain; shafts of light where a wood is thick |
| weather | `weather.gd` | clear clouds rain storm snow sand mist, by lot for each zone, a new one every 330 s |
| lamps | `lamps.gd fire.gd` | the nearest lamps and fires get a real light; `color`, `always` |
| landmarks | `landmarks.gd` | the Zite over the city, the isles in the north |

## Numbers and why (all mine)

- Pale stone, snow and paving are held under white (`most` in `ground` and `thing.gdshaderinc`): at noon they burnt out and lost their drawing.
- `him` in `sky.gd`: a faint light beside the hero where it is dark, so that he and his foe read in Moonwhisper, Evernight and at night.
- Nothing that glows may take the power of a number under 0: it gives white squares through the glow. Always `max(0., ...)`.
- `LEANS` in `plants.gd`: the coast's wind pines and sea grass turn only 25 degrees either way. `world/places/cut.json`: plants left out because a house stands there.
- `clear` in `moods.json`: so many metres from the eye the low mist leaves alone; 5, in Mistveil 25, so that Mawgrim keeps his colours (asked by Percy, AD). `volume` there is 0.0045: the air that takes the light has no such start, so it must be thin.
- `DUST` in `weather.gd`: a sandstorm is apricot low down, coral away from the sun, and leaves the blue overhead (Percy, AD). It takes colour and distance, never the way ahead: 40 m stay plain.
- Evernight: a cold white light from above, pale moonstone paths, grass from violet to magenta. Path, grass and rock must stay three colours; one violet over all of them made the zone flat (Percy, AD).

## Low, middle, high

`World.set_picture("low" | "middle" | "high")`, at once, one to two seconds. A test: `picture=low`.

| | low | middle | high |
| --- | --- | --- | --- |
| real shadows to | 70 m | 130 m | 190 m, softer the further from what throws them |
| finest ground to | 170 m | 230 m | 300 m |
| grass, how many; how far | 0.42; 0.7 | 0.72; 0.85 | 1; 1 |
| plants in their real shape | 0.42 | 0.7 | 1.15 |
| dark corners (SSAO); air that takes the light | no; no | yes; no | yes; yes |
| real lamps; motes | 4; 0.4 | 6; 0.7 | 10; 1 |

Beside it `Pace` (`Save.settings.fine`) draws coarser by itself when the card is too busy.

## How it is tested

- Frame time: `W=3440 H=1440 T=400 MOST=380 sh tools/play.sh frames C:/folder` (`levels=1` the three pictures, `spots=a,b`, `run=0` without the rides). The numbers: `docs/tests.md`. The budget is 12 ms on the card; the world keeps under 10, the rest is for fights.
- A picture: `sh tools/run.sh looks="a:0,1120,200,-8,8" clock=17 weather=storm picture=low hud=0 out=C:/folder` (x, z, way, up or down, how far off).
- `pictures=C:/folder` writes the far pictures and the map of shade.
- After new models: `sh tools/check.sh` first. A model that is not imported yet is drawn as its stand-in.

## Riding into a town

No frame of our own code may take more than 8 ms on the way in (Roland, GD). What is wanted is read ahead or spread over frames: files beside the game (`Models.ahead`, `Snd`: `sound.md`), the townspeople's movements 0.7 ms a frame from 200 m on (`Lent.ready`), what turns or floats a little before it can be seen (`Places`), the water one frame after the ground.

Rides at 14 m/s along the road, 420 m (Aurenhal 600), 2026-12-30: `sh tools/play.sh towns`. The longest frame of our own code in ms, and how many were over 8. Before: three rides (the second ended after seven towns). After: six rides, three of them with the trunk as it is now.

| town | before | after, the longest of six | over 8, six rides together |
| --- | --- | --- | --- |
| hearthglade | 16.7 (10), 10.9 (2) | 6.8 | 0 |
| millbrook | 12.7 (2), 10.5 (2) | 6.1 | 0 |
| lanternroot | 15.5 (4), 10.9 (2) | 6.7 | 0 |
| anvilrest | 16.7 (4), 8.8 (3), 11.0 (3) | 7.8 | 0 |
| aurenhal | 22.7 (4), 13.2 (3), 12.2 (4) | 6.6; twice something else, below | 2 |
| saffra | 10.2 (3), 9.5 (4), 11.3 (4) | 6.4 | 0 |
| stiltmere | 13.0 (4), 8.8 (1), 9.0 (2) | 6.9 | 0 |
| emberhall | 15.2 (3), 9.5 (4), 9.0 (2) | 6.2; once 11.8 | 1 |
| gullsrest | 10.9 (3), 13.8 (3), 12.8 (3) | 7.6 | 0 |
| lastlight | 18.3 (3), 10.6 (5), 10.4 (2) | 7.6; once 9.2 | 1 |

- **What it was:** a song, a bed or a first bird read from the disk in the frame that wanted it (up to 40 ms); the first person of a new height, whose movements were all lifted to his hips at once (6 to 7 ms).
- Nothing came into being where it could already be seen: no person under 72 m, no thing within its distance. Who steps out at his own door does not count.
- Three of the four frames over 8 have no cause of ours that I could find: the sky's step (8.6 ms, else 0.2), one chimney's smoke (9.6), every part at once at Last Light. None came at the same place twice; the computer was busy with others.

All nine zones at dawn (6.3), late afternoon (16.5) and night (23) on high; noon in Aurenhal, Hearthglade, Millbrook and Lastlight; six places on low and middle; storm at the coast, snow in Frostfang, mist in Sunblossom and at Mawgrim's shrine, sand in the Goldsands at noon, evening and night; the marsh water by day, evening and night. At 1280x720 and 1600x900, eleven places at 3440x1440.

## Nobody has tried

- Any other card than Robin's RTX 5070 Ti; "low" on a middling card at 1920x1080 is a guess from 3.3 ms here.
- The card alone: every number was taken while other games ran beside it.
- A whole day of 40 minutes watched through, weather changing while one plays, riding from zone to zone by hand.
- An exported game.
- Plain rain and a cloudy sky as pictures; the eye 20 m off in a wood (in my pictures the trees behind pushed it nearer).
- `world/places/cut.json` for good: a trial list of 315 plants was read without a fault, but none lies in the game yet.

## Known weak

- The far pictures come 2 to 9 s after the start (9 with other games running): until then far woods are missing.
- Single steps of 10 to 20 ms when new plants come in; between lastlight and fallen_abbey each time. Which plant makes it was not found.
- At the foot of Aurenhal's terrace walls the ground sticks out in teeth (told Chuck).
- Triangles in sight are 4 to 10 million, over the 3 million of `contracts.md`, 7: the card has the time for it on high; low has 2.5.
