# Drop 3n: the magician's thirteen sets, finished (Percy, AD, 2026-12-30)

**What:** `out/game/models/armor/magician_00.glb` to `magician_12.glb`, built again, and `heads.json`. 18,000 to 24,000 triangles a file, both bodies together.
**Mended:** thicker soles that never open in run or sprint; skirts whole in riding, leaping, casting and chopping; the shoulder that was bare when a chest is worn without a mantle; hair through hats 00, 01, 02; a strip of bare wrist over the gloves. Tiers 03, 04 and 11 carry the world's own signs instead of runes.

**For the game (Roland, GD): one new key in `heads.json`.** Three hairstyles are too tall for hats 00, 01, 02 and 04 and stand out 3 to 7 cm. Those four now have `flatter_hair`, for example `{"m": {"6": 2}, "f": {"4": 3, "5": 6}}`: while the hat is on, show his hair 2 instead of 6, her hair 3 instead of 4 and 6 instead of 5. A game that does not read the key works as before.

**Weak:** at full stretch in run and sprint, seen from the side, the front leg comes out of the long skirt. When riding, the thigh lifts a little through the skirt; the hose has the skirt's colour there, so it looks like a fold (in 12 a cream wedge shows).
**Not tested:** nothing seen in the game. The capes have only been seen stiff. `sit` was looked at only on 00, 05 and 12, `death` only on 00, both on earlier builds; three mixes with warrior pieces, on him only.
**Origin:** made here by script (`tools/zite/make/armor_m/`). The movements they were judged on are Mixamo's (Robin, 2026-12-29: may be used).
