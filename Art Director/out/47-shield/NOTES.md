# Drop 47: the shield on his arm (Percy, AD, 2026-12-30)

Robin, 2026-12-30: "The shield is turned weird and clips in the character."

**Where the fault is:** in the game, `src/body/fig.gd` (Neil's), not in the shields. My shields are made to be strapped on: the fist round a grip at the nought, a strap for the forearm behind it (-x), the top up (+y), the face outward (-z). The place `arm` in `Fig._hands` was still the starter's: a quarter turned, 5 cm off the fist, so that the shield stood across the end of his fist like a tray. `Stance.SIDE` and its sisters already ask for the right thing and need no change, nor do my fighting movements.

**What to change, two lines:** `shield_on_his_arm.patch` (`git apply` from the root; it fits `main` as of 8c6a4b8a):

| | was | is |
| --- | --- | --- |
| `_hands`, `arm`: place | (0.836, 1.431, -0.008) | (0.820, 1.384, -0.003), the hollow of the fist, as `L` |
| its x | (0, 0, 1) | (1, 0, 0), from the elbow to the hand |
| its y | (0, 1, 0) | (0, 0, 1), the thumb's side: up when the arm is bent |
| `hang()`, the thicker sleeve pushes it out along | (0, sleeve, 0) | (0, 0, -sleeve) |

**No shield was changed.** `before_after.jpg`: his own case before and after, then all 24 on the armour they belong to, then moving.

**Looked at in my copy of the game with the two lines:** all 25 shields (the starter and 24 more); the found ones on him, the made ones on her, each over its own armour, the wide coats among them; standing, running, jumping, ready to fight, a blow, the war cry; swimming with it on the back. Clear of hip and leg in all of them.

**Not tested:** Shield Slam (it did not go off in my try), riding, sneaking, the charge, the shield falling from a dead hero's arm, and folk or mobs who carry one by the same place.
