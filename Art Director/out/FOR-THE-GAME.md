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

Mesh `dye` is the cloth to tint; untinted it is near white. The tints we suggest are in the notes of each drop of people. Children: scale .62 to .66. The regent must not play `work` (her train lifts off the ground).

## 6. Placing

- Stormcoast's wind pines and sea grass all lean to +x: turn them only about 25 degrees either way.
- `town/aurenhal/terrace_walk` lies 4.1 m up. The Evernight's `floating_rock_*` have their middle at 0.
- `town/gullsrest/lighthouse_light` is a piece of its own, so it can turn.
