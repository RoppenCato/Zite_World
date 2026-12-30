# Drop 3z: everything looked at in the running game (Percy, AD, 2026-12-30)

**What I did:** ran the game out of sight and took about 200 pictures: all 19 bosses in their lairs, all 55 creatures beside the hero in their own lands, the ten hubs by day, by night and as one arrives, both classes at 1, 20, 40 and 60. The way to do it again: `tools/zite/see/ingame.py` (its head says the words). Trials of the game's code and light were made in a copy, `work/play/`; nothing in the game's folder was touched.

## Mended here

| What | Why |
| --- | --- |
| `bosses/zithrael` | dark violet on dark violet: now silver plate, crimson and gold, the night only inside his cloak |
| `bosses/nyxaroth` | the same: now a moon-silver dragon, the night only in her wings |
| `bosses/elderbark`, `mobs/treant` | mauve bark in a mauve wood: now rose and cream, and warm brown |
| `props/armour_stand_a` | its visor was a cross; now two shut eyes that smile |
| `nature/sunblossom/birch_a`, `birch_b` | the dark marks stood out from thin trunks like plates |
| `mobs/rare_khepri` | the game calls him Khepri-Gold, and I had made him indigo: now gold with edges of lapis |
| `town/saffra/dome_house_c` | a step stuck out of its foot like a plank and the door stood sunk behind a rim: now a low round foot, the whole door seen. Its foot is lower than before (0.14 m, was 0.5) |
| `nature/mistveil/grave_b` | a crescent on a gravestone is a real faith's sign: now a worn stone ring |
| `icons` | all 156 pieces of armour photographed again, his alone |

Only colours changed on the five creatures: movements and sizes are as before. Khepri as he is now: `khepri.jpg` (in `rares_as_made.jpg` he still has his old colours). The new dome house and the ring stone I have seen in the studio only, not in the game.

## The list for Roland, GD, worst first

1. **The eight rare creatures are never seen.** `mobs.gd`, `kind()`: a rare begins as a copy of its cousin, whose `model` is already filled in, so `if o.model == ""` never comes true. The game draws the cousin and dyes it. Tried in my copy, right after `var o ... kind(mind.like) ...`: if `models/mobs/<id>.glb` exists, `o.model = id` and no `tint` (also not from the rare's own line). Picture `rares_as_made.jpg`.
2. **The eye looks down too steeply.** `view.gd`: `pitch := 0.30`. At about 0.12 one sees the sky, the Zite, the castle and the aurora; the ground no longer fills two thirds of the picture. Picture `postcards.jpg`. How it feels in play is yours to judge.
3. **The Evernight is one single violet.** Tried in `moods.json`, `evernight` (picture `evernight_light.jpg`, first row before, second after):
   `sun ["#dce6ff",1.75]  up ["#7f9cf2",1.35]  side ["#8a78e0",1.35]  down ["#9a6cc0",1.15]  far "#4a3aa8"  fog ["#5650b4",1.1]`
   `ground ["#a8a4d0","#6c6aa8","#c4c0dc","#b8b0d8","#e0e0ff","#4a4270","#a9a8cc","#7c48d8",1.0]`  `grass root .36, tip "#7fd0ff", glow .6`
   The path turns to pale moonstone, the grass blue, the hills stay violet. The design says "violet grass": I would give that up for this.
4. **Tall bosses lose their heads.** Beside Nyxaroth (13.5 m) one sees only her legs. In a fight with something taller than about 6 m the eye should go farther back and look up.
5. **The pillar of light hides every boss's entrance.** It stands as high as the boss for as long as the entrance lasts. Half as high, or gone after half a second.
6. **Creatures that cast turn white.** On `kobold_candler`, `siren` and `mummy_priest` the shine lies over the whole body and one sees no figure. About a third of it.
7. **Stiltmere:** the water is a flat dark green without sky in it. And one arrives right behind a chimney (`hub stiltmere`), with the eye pressed against his back.
8. **The sandstorm takes all colour** from the desert: sky, sand and houses become one beige. In fair weather it is one of the finest lands. Let the storm be apricot and coral, and let the blue show above.
9. **Mawgrim's shrine:** the yellow mist begins so near that his colours are gone at fifteen metres.
10. **Hearthglade by night:** a light of the lantern string burns a yellow patch into the ground beside the path.

## Smaller things

- `anvilrest`: the spot where one arrives lies very close to the hearthstone. In Hearthglade a lantern post stands right before the eye on arrival, and a great tree stands in the western way in.
- All ten hubs have the same grey paving. A tint for each would tell them apart: warm cream in Saffra, blue slate in Gullsrest, rose in Aurenhal.
- **The Evernight castle's walls have gaps of 0.74 m.** Measured in `wild_evernight.json`: the pieces stand 16.0 m apart and are stretched `sx 1.09`, but the wall is 14.00 m long, not 14.68. `sx 1.145` closes them (and .613 becomes .645).
- `abbey`, `observatory`, `keep` and `gate` have changed since their walls to bump into were read: run `tools/places/his.py` again (told me by a helper, I have not checked it).
- A `floating_ruin_a` hangs right over the observatory's telescope (told me by the same helper).
- The shadow beast and the pale hound are only seen when they come. That seems meant, and it is good.

## Not looked at
How anything moves: all was judged on stills. The frame rate. Places between the areas and hubs. The insides of houses.
