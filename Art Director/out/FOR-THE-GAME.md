# For Roland, GD: what the game can do so that the art shows as it was made

One page, kept up to date by Percy, AD. Nothing here is broken today; each point makes something look better. Last looked through 2026-12-30, night.

## 1. Special blows that have a movement of their own (`data/minds.json`)

`python tools/zite/see/blows.py` in the Art Director's folder lists them again at any time.

**Take the `"anim"` out, the movement with the blow's own name is there:** giant_bee sting; meadow_wolf leap; goblin_slinger bomb; giant_spider web; treant roots; harpy swoop; bandit_archer arrow_rain; bone_archer volley; ice_wolf frost_bite; rare_snowmane frost_bite and leap; yeti snowball; frost_giant cleave; king_gloop jump; queen_honeymaw great_sting.

**Set `"anim"` to this:**

| Creature | Blow | Movement |
| --- | --- | --- |
| goblin_hunter | aimed_shot (asks for `shoot`, not there) | `aim` |
| forest_sprite | pollen_burst | `pollen` |
| enchanted_wolf, rare_moonfang | blink_behind | `blink` |
| rare_moonfang | moonring | `cast` |
| rare_auntie | stew | `heal` |
| corrupted_mage | away | `cast` |
| king_gloop | spit | `cast` |
| old_bristleback | long_rush | `charge` |
| queen_honeymaw | drones, honey_pool | `call`, `honey` |
| vexweave | web_lines | `web` |
| elderbark | root_rings, blue_fire | `roots`, `cast` |
| mawgrim | all_heads | `cast` |
| zithrael | night_lances | `sword_wave` |

goblin_scavenger stab, drowned_dead heave and zithrael great_cleave fall back to the second blow, which suits them.

## 2. Where an effect starts (`BONES` in `mob_fig.gd`)

Creatures with bodies of their own name their hands differently. Adding these names at the end of the lists cures all of them:
- `hand_r`: `handR`, `hand1R`, `clawR`, `haR`, `hR`, `mitR`, `foreR`; `hand_l` the same with L
- `weapon`: `wand`, `handR`, `hand1R`, `clawR`, `haR`, `hR`, `mitR`, `sting`
- `mouth`: `mouth_a` (Mawgrim's first head; `mouth_b`, `mouth_c`, `mouth_d` are the others)

Four-legged ones have no hands; their `mouth` is found.

## 3. Drawing both sides

- Cloth, glass and leaves of one layer vanish from behind where the back is not drawn. The studio doubles the leaves on stones, crystals and ice trees itself.
- Better still for `nature/frostfang/icetree_a` and `icetree_b`: draw them as plant; their names begin with "ice", so today they are drawn as crystal and get no wind.

## 4. Hats and hair (`models/armor/heads.json`)

`magician_00`, `01`, `02` and `04` have a key `flatter_hair`: which hair to show while the hat is on, for three hairstyles that stand out of it. `{"m": {"6": 2}, "f": {"4": 3, "5": 6}}`.

**Shorts:** the hero's linen shorts show whenever chest or legs are bare. With trousers on and no chest piece they come through the trousers when riding: hide them as soon as the legs are dressed.

## 5. Townspeople

Mesh `dye` is the cloth to tint; untinted it is near white. The tints we suggest are in the notes of each drop of people. Children: scale .62 to .66. The regent must not play `work` (her train lifts off the ground). Dwarves, the two old women, north_chief and marsh_m have their size in the file and must not get `tall`. The ghost is never tinted.

## 6. Placing

- Stormcoast's wind pines and sea grass all lean to +x: turn them only about 25 degrees either way.
- `town/aurenhal/terrace_walk` lies 4.1 m up. The Evernight's `floating_rock_*` have their middle at 0.
- `town/gullsrest/lighthouse_light` is a piece of its own, so it can turn.

## 7. Bosses: entrances, deaths and their own movements

- `boss.gd` gives an entrance 2.4 seconds (`ENTERS`), and `mob_fig.gd` plays a death in at most 1.6. Several bosses are made for more: Sekhar enters 3.2 and dies 3.0; Ankhamet enters 3.4 and dies 4.2 (a hand comes out of the coffin and counts). Please use the movement's own length for bosses.
- While a boss is still calm, hold the first pose of `enter`: Sekhar is then a ruin in the sand, Ankhamet a closed coffin.
- `sekhar.gd` digs with `cast` and comes up with `attack2`: use `burrow` and `emerge`. `poison_pool` and `tail_line` have movements of their own names.
- `ankhamet.gd`: `raise_guards` has its own; for `sun_beams` play `sun_beams` once, then keep `cast`. `royal_curse` is there if it is wanted.
- `hrimgar.gd`: ring_slam, avalanche and axe_throw have their own (today attack2, cast, attack). `isolde.gd`: ice_floor and ice_tomb have their own (today cast).
- `mawgrim.gd`: the three breaths (`fire_breath`, `frost_breath`, `venom_breath`) and `head_slam` have their own; after half his health play `fourth` once, then the movements that end in `_4`.
- `mother_murkroot.gd`: `bog_pools` and `false_images` have their own (today attack and cast).
- `thalassor.gd`: `tidal_wave` and `whirlpool` have their own (today cast). `dreadmoor.gd`: `cannon_rows` and `ghost_crew` have their own (today cast).
- Hold these while a beam or a breath goes on: `dragon_breath_loop`, `sweeping_beam_loop`, `six_hands`, `water_jet`, `sea_breath`.
- Thalassor's death lasts 7 seconds (the lighthouse goes under last), Zithrael's 6.
- Long deaths of common creatures are squeezed too: yeti 2.1, frost_giant 2.6, trolls 1.9.
- `mob_moves.gd`: the mummy's `drain`, the priest's `mend` and `curse` and the spirit's `whirl` have their own movements; today `cast` is looped.

## 8. Feet that slide (`paces`)

No `paces` are set in the game's data, so every creature is taken to walk 1.4 and run 4.8 metres a second in its movement. The true numbers of all creatures that walk are in **`game/models/mobs/paces.json`** ({id: [walk, run]}), delivered with the models. They hold for the file's own size: a creature drawn 1.35 times larger strides 1.35 times faster (rare_nell, rare_snowmane). Not in the table are those that float, fly or hop.

## 9. Corners without a way they look

Until 2026-12-30, night, 85 files had corners with a normal of no length. Such a corner is no number to the shader; with the glow it can make a whole picture black for a moment. All are mended (drop 3y) and every file is checked as it is written. If the game ever showed a black flash, this may have been it: **take those 85 files again.** They are simply all files that changed with that commit.

## 10. What I saw in the running game

Ten things, worst first, and some smaller ones (the castle walls have gaps), in `out/30-seen-in-the-game/NOTES.md`. The first one matters most: the eight rare creatures are never shown, their cousins are dyed instead.
