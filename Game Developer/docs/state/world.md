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
| plants | `plants.gd`, `plant_many crystal_many far` | 104,000, in blocks of 64 m; far off a picture on a card, taken at the start from eight sides. What stands between the eye and the hero thins out; what stands as a wall before the eye goes as a whole (`aside.gd`) |
| shade | `crown.gd` | a map from above, 1 m a point: less sky under crowns and along walls; past the real shadows it stands for them; where blossom hangs, petals fall and lie |
| water | `water.gd`, `water` | lakes, rivers, sea, the marsh as a dark mirror (sky, clouds and a dark line of wood lie in it; the wood is painted, not what really stands there), ice, glowing pools; surf only on flat shores |
| air | `motes.gd`, `motes shaft` | pollen, petals, fireflies, wisps, snow, sand, rain; shafts of light where a wood is thick |
| under the water | `deep.gd`, `water_below deep weed fish` | see "Under the water" below |
| weather | `weather.gd`, `motes.gd`, `heaven.gd`, `bow shimmer` | fifteen kinds, see "Weather" below |
| lamps | `lamps.gd fire.gd` | the nearest lamps and fires get a real light; `color`, `always` |
| landmarks | `landmarks.gd` | the Zite over the city, the isles in the north |

## Numbers and why (all mine)

- Pale stone, snow and paving are held under white (`most` in `ground` and `thing.gdshaderinc`): at noon they burnt out and lost their drawing.
- `him` in `sky.gd`: a faint light beside the hero where it is dark, so that he and his foe read in Moonwhisper, Evernight and at night.
- Nothing that glows may take the power of a number under 0: it gives white squares through the glow. Always `max(0., ...)`.
- **What floats is little and small** (Robin, 2026-12-30: "Theres too much pedals blowing, should be maybe half of it at most"): 40 % of the petals he saw (Roland, GD), in the still air, about the blossom trees and in the petal wind; about 60 % of the snow near the eye, the sand, embers, spores and ice dust. None is larger on the picture than a hundredth of its height (a petal), it fades from 4 m on to the eye, and along the way from the eye to the hero, and where he fights, three quarters of it are not drawn (snow and sand: half). All of it in `motes.gdshaderinc`.
- **What grows and what lies under it have one edge**: the ground's edges are ragged, up to 2 m from where the maps have them. Grass, clover, flowers and pebbles ask the same `ragged()` (`land.gdshaderinc`), and nothing grows on paving; before, grass stood on the stones.
- **A shader's own number (`uniform`) may not have the name of a number inside a shared sum** (`low` in `air_from`): the engine takes the one for the other, says nothing, and every daisy stood white in thick fog.
- **What stands before the eye thins out in dots** (`dither`, for leaves, walls and lamps alike): a thing nearly gone is gone and one nearly whole is whole, so no lone dots hang in the air. Really see-through costs a sorting of all of it and light reckoned twice.
- A corner's colour is bounded where it is read (`clamp(COLOR, 0., 1.)`): with smoothed edges (MSAA) a tiny triangle hands on colours far under 0, and one pixel of it is black. There were 5 to 10 such dots in every picture.
- **A plant that stands as a wall before the eye goes as a whole** (Roland, GD: "whatever is nearer to the eye than about half the way to him, anywhere in the picture"; `aside.gd`). Point by point alone, the far side of a crown was left as a dark mass over a third of a wide picture. Each plant has a rough shape, an egg about its leaves and one about its trunk (`world/eggs.json`; after new trees `woods eggs=1` writes it anew). 55 rays through the picture and a little past its edges: if three or more meet it nearer than half the way to him, it goes in half a second as an even veil, the leaves a touch before the wood; it comes back when the eye is further from it than 0.62 of the way, wherever he looks meanwhile (else it would come and go with every turn). Its shadow stays. Eight at once. Crystals keep Stan's own rule, houses Neil's; cliffs, spires and mesas stop the eye.
  In a thick wood, on the run, one goes every one to two and a half seconds, each about a third of the picture as it begins (`woods walk=40`); a smaller limit hardly makes them fewer. Our own code 0.015 ms a frame. The card, others beside it: two measurements in one run disagree in most of 15 places; in two, where a giant had filled the picture, it was 2 to 4 ms dearer both times, for the wood behind it is drawn then.
- **The land keeps up with the fastest mount** (17.5 m a second): plants are asked for 13 m ahead of him and each ring of grass is laid for where he will be when its turn comes again. `towns pace=17.5` tells what came late: nothing at a hundred frames a second, at thirty grass in 2 frames of 723, by 0.2 m (before: in 332, by 2.3 m).
- `LEANS` in `plants.gd`: the coast's wind pines and sea grass turn only 25 degrees either way. `world/places/cut.json`: plants left out because a house stands there.
- `clear` in `moods.json`: so many metres from the eye the low mist leaves alone, at the least (thick mist: more, see "Weather"); 5, in Mistveil 25, so that Mawgrim keeps his colours (asked by Percy, AD). `volume` there is 0.0045: the air that takes the light has no such start, so it must be thin.
- `DUST` in `weather.gd`: a sandstorm is apricot low down, coral away from the sun, and leaves the blue overhead (Percy, AD). It takes colour and distance, never the way ahead: 40 m stay plain.
- Evernight: a cold white light from above, pale moonstone paths, grass from violet to magenta. Path, grass and rock must stay three colours; one violet over all of them made the zone flat (Percy, AD).

## Weather

Robin: "There should be weather effects" (2026-12-30). The kinds, the shares and the looks are mine.

- **Dealt, not thrown.** An hour is twelve pieces of time of 200 to 400 s. `moods.json`, a zone's "weather", says how many of the twelve each kind has; `Weather.card` shuffles them, so that every hour has some of everything, clear is the most common and nothing else comes twice running. Which it is goes by the day and the hour: a game opened again has the weather it had. The first hour in Sunblossom is laid by hand (`FIRST`; the weather test asks for it): clear, petal wind, clear, a shower with its rainbow.
- It comes and goes over half a minute (`SLOW`: roofs dry in two minutes, snow gathers in two).
- `weather=<kind>` holds one; in `play=` the words `weather heat; hour 23`. Its sound (Melvin, SD's beds, `BEDS` in `weather.gd`) is as loud as it is strong here; the beams and the heat have none, for they are light. The thunder comes as late after its flash as it is far; under 400 m it is the near one.
- It takes no foe away: at 25 m the air takes under 40 % of him, in every kind that a land is dealt, whichever way he looks, seen from the usual height of the eye. The mist sees to it itself: the thicker and deeper it is, the further from the eye it begins (`M.clear` at the end of `_own`). It costs no health (`weather` in `docs/tests.md`).
- What it takes of the card's time beside clear weather in the same place (3440x1440, high, RTX 5070 Ti, 9 ms a picture): rain 0.4 to 0.5 ms, snow, diamonds and starfall up to 0.3, heat, rainbow, cloud sea, storm and witch light up to 0.2, the others 0.1 or less. Low, 1920x1080: 0.1 or less, each. Our own code: 0.3 to 0.4 ms a step in all, as in clear weather.

| kind | where | what one sees |
| --- | --- | --- |
| `rain`, `storm` | Sunblossom, Moonwhisper, Mistveil, Stormbreaker Coast | lines near and in bundles further off; drops burst on stone and planks; rings on water and puddles; paths and paving stand in puddles that mirror sky and lamps; grey clouds, lit from within by lightning far out, with a thin bolt; the land takes only a breath of it |
| `rainbow` | 150 s after any rain, by itself; the Crownlands also as a shower in the sun | an arch across from the sun, before far hills, behind near ones; by moonlight pale. It is never lower than so that the whole of it stands in the picture (a real one sinks under the ground at noon) |
| `snow` | Frostfang, Dragonspine | flakes of three sizes; it settles on roofs, trees, shoulders and hats |
| `sand` | Golden Sands | as before |
| `mist`, `clouds` | several | as before |
| `petalwind` | Sunblossom | blossom goes over the meadows with the gusts |
| `sporelight` | Moonwhisper | balls of light rise from the ground, and a slow wave of brightness goes through the wood |
| `cloudsea` | Dragonspine | clouds hang on the mountains' sides and fill what lies more than 15 m under him; nothing within 45 m |
| `crownlight` | Crownlands | beams of the sun stand where the clouds let it through, and go over the land with them; none within 28 m; some strong, some faint; many behind one another come to gold and never to white |
| `heat` | Golden Sands | far things tremble (nothing within 30 m), tongues of light rise in it, so that one sees it over even sand too, and the sky lies on the sand as water; not on low |
| `witchlight` | Mistveil | the low mist shines from within, in slow waves |
| `diamonds` | Frostfang | ice dust glitters, and a ring with two dogs stands round the sun; by night a pillar of its own light stands over every lamp (`pillar.gdshader`, the 26 nearest) |
| `starfall` | Evernight | stars come down slowly, near and far; each goes out in a ring of light on the ground |

- **Gusts** are seen: silver over the grass, the pale side of the leaves, a dark breath over the water (`gust` in `light.gdshaderinc`, from a wind of about 1.3 on).
- **What floats fades before the lens**: under a metre there is nothing of it, larger things go earlier (`motes.gdshaderinc`, `deep.gdshader`; weed too). A petal at half a metre was a pale sheet over the picture (found by Neil).
- **What goes with the wind goes by `w_own.zw`**, how far it has blown, never by time times wind: after an hour of play a change of the wind made all that floats fly about at tens of metres a second, and the clouds' shadows race.
- **What shines through is air**: the background is the colour of the air, not black (`background_color`, `sky.gd`), for the shimmer takes from a picture that has no sky in it yet.
- **The Dawn Stair**: `Fx.gold` (Stan) takes the sky to `scenes.dawn_stair` in `moods.json`, whatever the hour is, and calms the weather. The sun does not walk there, or every shadow would sweep: its light goes out at 0.38 and comes up again in the east. `Fx.hush` takes that light back to a third, blue, without a sun: the breath before the first bird. `gold=0.7`, `hush=1` try them without the scene.

## Under the water

Robin: he dives (2026-12-30). The diving, his breath and its bubbles are Neil's; how it looks down there is `deep.gd`, all of it mine.

- `Deep.under` (0 the eye is in the air, 1 it is under) and `Deep.depth` go by where the eye is, for whoever asks. The change takes 0.2 s; `Deep.wet` is so at once.
- **The edge going over the picture** (`lens.gdshader` tints, `lens_murk.gdshader` after it lays the distance over): for the few frames in which the eye goes through the face, what lies under the edge has the water's light at once. Before, one saw the bed bare and dry for a tenth of a second. The sea's swell is reckoned in (`Deep.swell`).
- **Light:** each land's own water colours (`moods.json`, "water") over the hour's light, darker and bluer with the depth, with two fifths of the hour's own colour (by night it is bluer). Black water, as in the marsh, is lifted from within, or its chests could not be found. A foe at 25 m keeps more than three fifths of himself (`SEES`).
- **The face from below** (`water_below.gdshader` takes the place of `water.gdshader` while the eye is under; what both share is in `water_face.gdshaderinc`): overhead a round window with the sky in it, past it the water throws the deep back, with a net of light on it. The same net runs over the bed.
- **Rays, bubbles in strings, what floats** (`deep.gdshader`): in a box that goes with the eye, as the motes.
- **Weed** stands in beds with open sand between them, up to 34 m off, bends aside from him in one bow, thins out before the lens and between the eye and him, stands on no wall and leaves 3 m about a sunken chest open; it is the same whenever he comes back; laid two rows a frame. None in Frostfang. **Shoals** of thirty fish keep to their place and scatter before him: eight at once, four on middle, two on low. Both are seen from above too.
- A square of water reaches as high as its water (`_top` in `water.gd`): with the ground's own box the sea was left out when one looked up.
- The card at 3440x1440, high: 4.6 to 5.4 ms below, 5.2 to 7.0 above in the same places. Our own code 0.2 to 0.3 ms a step in all.

## The woods and the card (2026-12-30)

Lanternroot took 11 to 12 ms on the card, half of it for the sun's shadows. Not the plants that throw them (0.9 of it), nor how far they reach (0.5): their soft edge, reckoned for every point of the picture, and twice, because one shadow map is laid over the next.

- **Where the sun is hardly brighter than the shade** (less than 1.6 times; back at 2.0) the edge is reckoned with half the samples and out of one map (`Sky3._edges`). Moonwhisper always (0.6 to 1.3 times), elsewhere for a while at dusk. Over the border at 17.5 m a second the switch makes no longer frame than others on the way have (`woods cross=1`). In the sun (3.5 to 6 times) it stays as fine as it was: there one sees the difference, a line across the steps of Aurenhal.
- Tried and left out: far pictures on cards from 0.6 of the distance on in the thick of a wood. 0.2 to 0.7 ms, but the crowns at 80 to 130 m were blurred.
- What did not help: a smaller shadow map, coarser shapes, small plants or the ground throwing none, no shadows of the lamps. Each 0.0 to 0.3 ms.

At dusk and by night the same: Lanternroot 9.8 to 7.9 and 9.7 to 7.6, the elder grove 9.0 to 7.1 and 8.6 to 6.9. In ms on the card, 3440x1440, high, noon, four ways round, both in one run five times over (`woods`, `what=old`):

| | before | after |
| --- | --- | --- |
| Lanternroot | 11.4 | 8.3 |
| the moon pool | 9.0 | 7.0 |
| the elder grove | 8.8 | 7.0 |
| the wood where Moonwhisper meets Sunblossom | 7.6 | 7.6 |
| Sunblossom, the thickest | 7.3 | 7.3 |
| the marsh, the thickest | 6.7 | 6.8 |
| the palms of the sands, the thickest | 6.2 | 6.2 |

The last four have a true sun and keep its fine edges; nothing is gained there by day, and they are within the budget.

## Low, middle, high

`World.set_picture("low" | "middle" | "high")`, at once, one to two seconds. A test: `picture=low`.

| | low | middle | high |
| --- | --- | --- | --- |
| real shadows to | 70 m | 130 m | 190 m, softer the further from what throws them; simpler edges where the sun is weak |
| finest ground to | 170 m | 230 m | 300 m |
| grass, how many; how far | 0.42; 0.7 | 0.72; 0.85 | 1; 1 |
| plants in their real shape | 0.42 | 0.7 | 1.15 |
| dark corners (SSAO); air that takes the light | no; no | yes; no | yes; yes |
| real lamps; motes | 4; 0.4 | 6; 0.7 | 10; 1 |

Beside it `Pace` (`Save.settings.fine`) draws coarser by itself when the card is too busy.

## How it is tested

- Frame time: `W=3440 H=1440 T=400 MOST=380 sh tools/play.sh frames C:/folder` (`levels=1` the three pictures, `spots=a,b`, `run=0` without the rides). The numbers: `docs/tests.md`. The budget is 12 ms on the card; the world keeps under 10, the rest is for fights.
- What a wood costs, piece by piece, and against how it was: `W=3440 H=1440 T=600 MOST=580 sh tools/play.sh woods C:/folder`; the card is shared, so everything is measured in one run and the quietest of five rounds counts.
- A picture: `sh tools/run.sh looks="a:0,1120,200,-8,8" clock=17 weather=storm picture=low hud=0 out=C:/folder` (x, z, way, up or down, how far off).
- `pictures=C:/folder` writes the far pictures and the map of shade.
- After new models: `sh tools/check.sh` first. A model that is not imported yet is drawn as its stand-in.

## Riding into a town

No frame of our own code may take more than 8 ms on the way in (Roland, GD). What is wanted is read ahead or spread over frames: files beside the game (`Models.ahead`, `Snd`: `sound.md`), the townspeople's movements 0.7 ms a frame from 200 m on (`Lent.ready`), what turns or floats a little before it can be seen (`Places`), the water one frame after the ground.

Rides at 14 m/s along the road, 420 m (Aurenhal 600), 2026-12-30: `sh tools/play.sh towns`, each time in three orders. The longest frame of our own code in ms, ride by ride; in brackets how many were over 8, where any were. The second ride before ended after seven towns.

| town | before | after |
| --- | --- | --- |
| hearthglade | 16.7 (10), 10.9 (2) | 6.4, 8.8 (1), 5.3 |
| millbrook | 12.7 (2), 10.5 (2) | 5.4, 5.5, 5.4 |
| lanternroot | 15.5 (4), 10.9 (2) | 6.2, 5.1, 5.0 |
| anvilrest | 16.7 (4), 8.8 (3), 11.0 (3) | 5.6, 3.9, 6.0 |
| aurenhal | 22.7 (4), 13.2 (3), 12.2 (4) | 6.2, 4.8, 6.3 |
| saffra | 10.2 (3), 9.5 (4), 11.3 (4) | 6.5, 6.0, 6.4 |
| stiltmere | 13.0 (4), 8.8 (1), 9.0 (2) | 7.5, 5.7, 5.4 |
| emberhall | 15.2 (3), 9.5 (4), 9.0 (2) | 6.5, 4.8, 6.5 |
| gullsrest | 10.9 (3), 13.8 (3), 12.8 (3) | 7.2, 5.0, 5.3 |
| lastlight | 18.3 (3), 10.6 (5), 10.4 (2) | 7.0, 4.5, 4.4 |

The longest whole frame of a ride, drawing and all: 72 ms before, 22 after.

- **What it was:** a song, a bed or a first bird read from the disk in the frame that wanted it (up to 40 ms); the first person of a new height, whose movements were all lifted to his hips at once (6 to 7 ms).
- Nothing came into being where it could already be seen: no person under 72 m, no thing within its distance. Who steps out at his own door does not count.
- **The stall that was none of ours:** once a run, after about 110 s of riding, one whole frame of 65 to 80 ms (seven of nine rides). It comes when about 30 MB of figures have been read, whichever they are, and whoever makes a small thing for the card in that moment waits (71 ms in the plants at Aurenhal). `Folk` therefore reads all 135 figures from the first moment on, one after another, while the title stands: about 2 s, 60 MB on the card. Why the engine does it was not found; ruled out: the number of objects, one certain model, new ways of drawing, its cache on the disk, too little room on the card (kept free as buffers, pictures and meshes).
- What is left over 8 has no cause of ours that I could find: 8.8 at Hearthglade, and in six rides on the way here 9.2, 11.8 and 12.2, each time another part (the sky, which does the same in every frame; one chimney's smoke). The computer was busy with others.

All nine zones at dawn (6.3), late afternoon (16.5) and night (23) on high; noon in Aurenhal, Hearthglade, Millbrook and Lastlight; six places on low and middle; storm at the coast, snow in Frostfang, mist in Sunblossom and at Mawgrim's shrine, sand in the Goldsands at noon, evening and night; the marsh water by day, evening and night. At 1280x720 and 1600x900, eleven places at 3440x1440.

## Nobody has tried

- Any other card than Robin's RTX 5070 Ti; "low" on a middling card at 1920x1080 is a guess from 3.3 ms here.
- The card alone: every number was taken while other games ran beside it.
- A whole day of 40 minutes watched through, weather changing while one plays, riding from zone to zone by hand.
- An exported game.
- The eye 20 m off in a wood (in my pictures the trees behind pushed it nearer).
- `world/places/cut.json` for good: a trial list of 315 plants was read without a fault, but none lies in the game yet.

## Known weak

- The far pictures come 2 to 9 s after the start (9 with other games running): until then far woods are missing.
- Single steps of 10 to 20 ms when new plants come in; between lastlight and fallen_abbey each time. Which plant makes it was not found.
- At the foot of Aurenhal's terrace walls the ground sticks out in teeth (told Chuck).
- Triangles in sight are 4 to 10 million, over the 3 million of `contracts.md`, 7: the card has the time for it on high; low has 2.5.
