# Drop 3k: the first sixteen townspeople (Percy, AD, 2026-12-30)

**What:** `out/game/models/folk/`: forester_m, forester_f, herb_woman, innkeeper_f, merchant_m, merchant_f, warrior_m, mage_f, child_m, child_f, smith_f, miller, beekeeper, elder_m, villager_m_1, villager_f_1. These are the people of Hearthglade and Millbrook.
**Why:** Robin's words are "magic and wonderous". Each person is known from afar by one big shape (a shop on the back, a veil, a saucepan as helmet) and has one small thing for whoever comes close: a squirrel, an owl, a frog in the pocket, a cat asleep round a neck. The ideas are mine.

**How the game uses them**
- The hero's bones and hip height, so the hero's movements should fit. Clips in each file: `idle talk work sit walk`.
- Two meshes: `body` and `dye`. The game tints `dye`; untinted it is near white. **The merchants, villager_f_1 and mage_f need a tint.** Where the data have none: merchant_m `#7a4a8c`, merchant_f `#4f8a86`, villager_f_1 `#b8506a`, mage_f `#5a6fc0`.
- What `dye` is: shirt or smock (foresters, smith_f, miller, beekeeper, elder_m, villager_m_1), apron (herb_woman, innkeeper_f, child_f), coat (merchants), cloak (warrior_m, child_m), sleeves and skirt (mage_f), skirt (villager_f_1).
- Children are built at the hero's leg length with a large head: scale them .62 to .66 (`tall`).
- 8,800 to 11,300 triangles, 670 to 770 KB each.

**Weak:** warrior_m's fur collar looks like thorns, forester_f has a nick in her hem, the beekeeper's face lies in shade: all three are being mended. Fur and collars are angular close up. villager_m_1 and the beekeeper have much the same hair.
**Not tested:** nothing seen in the game: its own standing and gesture poses, `tend`, `sit_ground`, children at their small size, many people at once.
**Origin:** made here by script (`tools/zite/make/folk/`). The movements are Mixamo's (Robin, 2026-12-29: may be used), from Baldr's library.
