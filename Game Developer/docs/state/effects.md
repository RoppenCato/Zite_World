# Effects

Owner: Stan. `game/src/fx/`, `game/data/fx.json` (368 rows), `game/shaders/`. Everything that flashes, burns, freezes, thunders or marks the ground.

## How it works

- One door: `Fx.play(id, {"at": where, ...})`. An id is a row in `fx.json` (school, colours, sizes, seconds) and a drawing in `book_*.gd`: the hero's, the mobs', the bosses', the plain ones, the joys.
- An id nobody has drawn gets a plain burst and says so once.
- Places call `crystal_hum`, `portal_evernight`, `fire_camp`, `fire_torch`, `fire_brazier`, `magic_lamp`, `chimney`, each with `{"at"}`.

## Rules that hold

- **The foe is read through it.** Of wards, pillars, whirling wind and standing fire the half between the eye and whoever stands inside is thin (mine and Stan's).
- **Nothing solid stands between the eye and her, or whom she has chosen.** Crystals and tongues of fire there grow to a third or half their height and are thin; smoke and bursts thin out too, and so does whatever is so large and near that it would fill the glass. The shaders do it by themselves (`way` and `fills` in `fx.gdshaderinc`; `fx.gd` tells them whom she has chosen). A recipe says `"round": true` for ice that grows about somebody.
- **What a boss lays over the ground never hides what is painted on it, nor him** (Ross's find 38). Smoke, dust, pollen, mist and breath are thin near the eye, thin under knee height, and give way before him and whom he fights; warnings are drawn above them. One place says so for all: `shaders/fx/seen.gdshaderinc` (`way`, `fills`, `low`), and whatever is new and cloudy asks it too, the motes left behind in the air as well: those of Queen Honeymaw's sting had never been told, and were the find.
- **A blade's blow on a small foe is small, and beside him** (the half of find 12 that is mine). Less than half the size and at the side the blow comes from, for whoever is under 1.4 m; as large as ever from 1.8 m on, and between the two it grows. Not 1.3 m sharp: goblins are 1.30 to 1.35 m tall, and two of a camp would have been struck in two ways.
- **Ice is glass** (`glass.gdshader`): seen through, bright at its rim and edges. What has a paint of its own, steel and earth stay solid (`ice.gdshader`).
- **What a blow leaves standing is gone within a second.** A light in the middle of a body burns it white: it hangs at the feet, small.
- **A boss's entrance** lies on the ground: rings outward from his feet, sparks below his knee, an arc of light behind him; over in 1.2 seconds.
- **A warning on the ground** is red with a pale rim, whatever the boss's colour; it fills as the blow comes near.
- Never a flash over the whole picture, never a shake of the eye (Robin's rule of old). Signs are our own: nobody's letters, nobody's emblem.

## The land's crystals (`shaders/crystal.gdshaderinc`; Roland, GD gave them to Stan on 2026-12-30)

- They burnt white near the eye because of their own light from within; the glow of the picture then carried it over whole faces. Now a face is never brighter than sunlit snow (`most`, 0.68); only the thin pale edges are, and those of a crystal close by less. The Zite over the city has a `most` of its own and shines as brightly as before.
- **They thin out as trees do**: before her, before whom she fights (`fx.gd` tells them), and within 3 m of the eye. A dotted outline and the snow at the foot stay.
- **The eye goes past them** as it goes past trunks (`places.gd`, `plants.gd`): it was pressed against her back by them, and that hid more than the crystals did. So a bolt too flies past a big crystal, as past a trunk.
- How to look: `sh tools/play.sh crystals C:/folder`, then `python tools/fx/crystals.py C:/folder [C:/older] sheet.jpg`: twelve fights, how much is burnt, how much of both is seen. `terms=a1` leaves each part of the light out in turn; `cost=1 old=C:/old.gdshaderinc` measures beside an older shader.
- Twelve fights on 2026-12-30, before and after: burnt 5.2 % of the picture on the mean (16 % at worst), now 0.1 %; hero and foe both seen in 6 of 12, now in 12 of 12.
- Cost at 3440x1440: 0.1 ms more than before; up to 1 ms more where a giant one used to fill the picture, for what stood hidden behind it is drawn now (0 to 0.5 ms more than with no crystals at all).
- Big ones (over 3 m) in Frostfang: 115. Four stand within 6 m of a road (-888,-1109; -898,-1114; -1134,-1190; -869,-1083), two within 5 m of a place where mobs live (-1085,-880; -834,-1110). Moving them is the bake's (`tools/places/wilds_lay.py`).

## What falls (Robin, 2026-12-30: "a flashy glow thats their rarity")

- `drop_fly` as it leaves the body, `loot_glow` from its first touch of the ground until it is taken, `drop_taken` as it goes into him (`src/combat/drops.gd` calls them, Neil). Common: a glint. Uncommon: a soft green light. Rare: rays that turn, a low beam, sparks. Epic: a pillar of 19 m, two rings of signs. Legendary: for two seconds the ground is gold ten metres round and stars come down into it, then a pillar of 34 m stays. Nothing is laid over the picture and the eye stands still.
- The flight (`drop_fly`): the piece shines itself (a coat of light), a ball of its colour is painted behind it, a broad arc of threads stays in the air behind it (trail kind 5); just before the top the light is drawn in, and at the top, at half of `t`, it opens, when Melvin, SD's sounds open. The legendary's arc stands whole until it lands and burns away from where it began.
- A light that is only light is lost at noon on snow and sand. So all of it is a third light and the rest paint (`add` 0.32), and common and rare have a darker shade of their colour on the ground under them.
- Twelve at once on the ground: 0.05 to 0.1 ms of the card, 0.25 when all twelve are legendary; our own code 0.15 to 0.4 ms (1600x900, 2026-12-30).
- A piece that has lain there before (a save is loaded, he comes back) stands without the two seconds: `loot_glow` is new only where a `drop_fly` has just come down, or with `old: false`.

## The ring under whom he has chosen (Robin's round 1, 9: "a red circle on the ground under it so you see that its targeted. Same with npcs")

- Before 30 December there was none: only the frame above and a brighter name told. `src/fx/fx_ring.gd` looks for itself ten times a second (`Combat.target`, `Does.under`, `Folk.near`, `Mobs.corpse`); nobody need call it.
- Red under a foe, gold under people, pale blue under what can be taken or touched. Whole when chosen, or when E would do something there; faint under the pointer, with an edge of light round the figure (`edge.gdshader`, laid behind it, so that it never paints a face). One ring under one.
- A thin whole ring with nothing in it, four thicker strokes going slowly round, an arrow where he looks (mine). A warning is a filled place with a pale rim: seen beside each other in the test's `crowd`.
- It lies on the slope, through short grass, on the water's face; under what flies or dives high above or deep below it, in the air at its feet. As thick from afar as from near. Whoever stands in it is not painted.
- `sh tools/play.sh ring C:/folder [only=grass,high,sand,snow,night,water,sizes,crowd,folk]`; `cost=1` with `W=3440 H=1440`: 0.1 ms for three rings and the edge.
- The key's sign over the person's head is Glenn's (`src/ui/plates.gd`), asked for on 30 December.

## The three mounts (Robin: "at 20, 40 and 60. Being faster and cooler at 40 and fastest and coolest at 60")

- `src/fx/book_ride.gd` looks at `Mounts.on` and at the animal's own bones; nobody need call it. A footfall is found from the foot itself: it came down and stands.
- 20, the Moonstag: a pale print, silver dust and glints under each hoof, dust that falls from the moon in its antlers. 40, the Emberlion: every paw leaves a small fire that burns a second and a half (steam in water), sparks from the mane, a burning tail. 60, the Starwyrm: two bands of night sky with stars in them out of the ribbons at its wings (Percy, AD), a river of stars behind its tail, light under its wings.
- Called, the wyrm comes as a star: it rises over the hills before him while he calls, falls to where he stands, and the ground rings with light. Each leaves in its own way.
- `sh tools/play.sh ride C:/folder [ground=grass,night,sand,snow] [only=starwyrm]`; `cost=1` with `W=3440 H=1440` measures them, by night, running: the wyrm about half a millisecond, the lion and the stag less than can be told from the noise (30 December, 50 turns with and without, while others used the card).

## The step aside

- `Fx.play("dodge", {"unit", "way", "far", "t"})`, `air` or `wet` if it is there: three streaks out of his back in the class's own colour and a little dust where he stood, over in half a second; in shallow water drops instead of the dust (`book_ride.gd`; `hero.gd` calls it).
- `sh tools/play.sh ride C:/folder ground=grass only=dodge,red [boss=gorrok]`: by the key, out of a run and out of the red of a boss's blow.

## Scrolls (Robin's additions, 4)

- Over a piece on a board: `FxBoard.play("scroll_read", over, its rectangle)` while it is read (0.8 s, or `secs`), then `scroll_took` (with `strong`: 0 sure, 1 bold, 2 mad) or `scroll_lost`. Each is gone by itself; what it gives back is the card, to be freed if the reading is broken off.
- The faint light of a weapon with five and more on it nobody need call: `fx.gd` looks twice a second at the weapon in his hand. Pale from +5, blue from +10, violet from +16, gold with stars from +22.
- `sh tools/play.sh charms C:/folder`.

## The talents of round 3 (Robin's plan of 2026-12-31; how each looks is mine)

- **Bladestorm** (`w_bladestorm_cast _aura _hit`): three rounds of swords of light fly about him, point ahead, the widest low and the narrowest over his head, each with a band of red light behind it (`storm.gdshader`, `e.blades(...)`); a faint red wind, dust and leaves drawn in to him. Deep red, gold, white edges. They come out of him in half a second and fly out when it ends. The swords between him and the eye are thin, so that he is seen. Storm of Steel is white wind and strokes; this is red and made of swords.
- **Its edge on the ground is gold, broken and empty** (`e.ground(13, ...)`), and shines a little at each half second. What is red and filled on the ground is a warning, and must never be taken for his own.
- A light in the middle of him burnt his head white: for both storms it now hangs over him.
- **The wild phoenix** (`wild_phoenix_cast _aura _fly _hit`): orange where the great one is gold, smaller, beats twice as fast, never flies straight, and leaves fire behind it. It springs out of the burst on `to`, wherever it is called from; the one that circles waits until it is up. While it stoops the circling one is hidden: there is only ever one. `unit` may be the called one or the foe: then it circles over his head.
- **Static Overload** (`static_overload_hit`): one thread out of the sky, four parts, over in a fifth of a second.
- **The little dragon of flame** (`dawnling_sunfire_aura`): flames on its back from its nape to a torch at its tail and along both wings, bent by the way it flies, embers, a warm rim. They stand on its back however it banks (reckoned from its own bones). Its face stays free, and its skin is the same. Whom it burns: `sunfire_burn_aura`, small flames low about him and one at his shoulder.
- **Executioner** (`executioner_aura`): a dark red gleam before and round the blade with a thin gold line, swelling slowly. **Cold Blood**: breath before her mouth, a few flakes. **Grounded**: thin arcs from her feet over the ground.
- **Second Wind breathes**: three seconds a breath, light rises to his breast as he draws it in and leaves his mouth as he lets it go. Before, two bands raced round him.
- `sh tools/play.sh talents C:/folder [only=storm,birds,dragon,quiet] [clock=12,23]`, then `python tools/fx/talents.py C:/folder`: a sheet of each. `cost=1` with `W=3440 H=1440`: Bladestorm among ten, beside Storm of Steel.

## The dawn scene (`book_dawn.gd`, first half)

- `dawn_answer {at, school, to}` as each small crystal is lit.
- `dawn_light {at, from, opens, falls, left}` is a scene of 46 seconds on the times of the song `dawn_opens`; the head of the file says what it calls and when. `src/folk/dawn.gd` (Dale) plays both.
- The sky follows two numbers, `Fx.gold` and `Fx.hush`; `sky.gd` reads them, and they glide back whatever ends the scene.
- Its waves over the land are light, not paint (`front.gdshader`): they brighten what stands there, him too. The rings close to him are made of the same (`_ring`).
- `dawnling_first`: the warm rim, the small sun behind it and the glints of the little dragon on its first rounds, put on by `dawn_light` until the song ends.
- `"hole"` in `e.ground(...)`: so many metres round the middle stay free, where a stone stands.
- If he goes 120 m away before the small one falls, it says `left`, ends, and can be played again.
- `sh tools/play.sh daybreak C:/folder [only=answers,scene,left] [clock=7.5] [back=1]`: the light alone, on the stair. The quest whole: `dawn`, Dale's.

## The little dragon (`book_dawn.gd`)

- `dawnling_breath_fire _frost _thunder {from, to, t}`: a small jet from its mouth and a ring as of a smoker who is proud of it; it lands with the hit. `dawnling_come {at}` as it is there.
- The light behind the tips of its wings (`dawnling_wings`) nobody need call: it is begun whenever it comes or breathes, takes the colour of what she last cast, shows only by its way, and ends with it.
- `sh tools/play.sh breath C:/folder [only=wings,breath] [clock=23]`.

## What it costs

- The dawn scene at 3440x1440: its lights at most 0.6 ms, the whole picture 5.6 (`W=3440 H=1440 sh tools/play.sh daybreak C:/folder cost=1`, 30 December). A test that measures the card sets `real = true`: else only every thirtieth step is drawn.
At 3440x1440 with 60 effects alive: 0.5 to 0.6 ms on the card spread before the hero, 1.8 to 2.2 ms all close to the eye; 0.6 to 1.0 ms of our own code. Measured in the gallery on 2026-12-30.

## How it is tested

- `sh tools/play.sh fx C:/folder only=m_meteor_hit,enrage` (pictures, evening and day), `cost=1` or `cost=near` with `W=3440 H=1440`.
- `sh tools/play.sh loot C:/folder [at=snow,night] [far=1] [many=1] [fly=1: the flight of real pieces]`, then `python tools/fx/loot.py C:/folder sheet.jpg`: all five rarities flying, lying and taken, and what twelve at once cost.
- Every spell from her own eye, three foes round her: `cls=magician play="lvl 60; gear 60 epic; learn all; dummy 1.2 2.9 60; dummy 1 -2.9 60; target dummy 3.6; use m_meteor target; secs 1.2; strip meteor 12,6"`; `act nearer` six times: the eye close behind her.
- What bosses lay over the ground, and a blow on a small foe: `sh tools/play.sh clouds C:/folder [who=queen_honeymaw,mawgrim|blows] [clock=0]`, then `python tools/fx/clouds.py C:/folder [C:/older] sheet.jpg`: how much is seen of the ground, of a mark's rim, of what lies there, of him and of the foe, with the clouds beside without. `!!` stands where less than a third of the ground, half of him or of the foe, or six tenths of a rim is left. Not faults: beams that are themselves the danger (Morvane's six hands, the lines of frost), and a rim that is just going out.
- In the game: `play="secs 2; fx m_meteor_hit 9; secs 0.3; snap a"`; the signs too (`mark_circle`, `mark_ring`).

## Weak, and not looked at

- Circles of signs under a caster are thin on sunlit grass, the gold ones most. Glacier Orb and Ball Lightning are small by day at 9 metres. Warnings are weakest on sand.
- A sign on the ground also paints the feet of who stands on it.
- Not seen in the real game: King Zithrael's third act; the new entrance on 15 of the 19 bosses; every effect by day.
