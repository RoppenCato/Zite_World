# What the places need modelled, beyond Percy, AD's names

By Chuck, 2026-12-30. The names in `Art Director/docs/names.md` stand and are used as they are; here is only what they do not cover, in order of importance. Everything below has a stand-in of the right size already (`tools/places/`), so nothing waits.
Size: width (x) x depth (z) x height, metres. Front and door to +z, nought in the middle on the ground, footings 1.5 m down, `.glb` as in `contracts.md` 6. "Way through" is the clear width: keep it, the walls beside it are solid in the game.

## Four small things about names that stand already

- `town/aurenhal/terrace_wall` (10 long, 4 high): its top is at y = 4; two stand one above the other with a garden band between. Please let it go 1 m below 0 and carry a coping 0.4 thick.
- `town/aurenhal/bridge` (40 x 9): two are set end to end over the lake, the deck at y = 0, its feet 9 m down.
- `town/blackwake/galleon`: used 1.45 times as large as the wreck of the Black Wake; she lies on the beach with her side to the fight, so her side and her stern are what one sees.
- Cloth that waves (banners, awnings, flags, washing, sails): a mesh of its own named `cloth`, `UV.x` 0 where it is held and 1 at its free end.

## 1. The city (first: it is seen from everywhere)

| Id | Size | What |
| --- | --- | --- |
| `town/aurenhal/spire` | 6 x 6 x 30 | a slender white tower with a bell-shaped turquoise roof and a gold point. Nine stand among the houses: they make the silhouette |
| `town/aurenhal/bell_tower` | 8 x 8 x 32 | an open belfry with a gold bell; door in front |
| `town/aurenhal/crown_hall` | 30 x 22 x 44 | the great hall behind the plaza, seen under the crystal: rose window, five spires, the middle one highest; a great shut door up five steps |
| `town/aurenhal/arch_house` | 10 x 8 x 13 | a town house with a passage right through along z, way through 4.4, 5 high |
| `town/aurenhal/house_narrow` | 5.5 x 8 x 12 | a narrow one that leans out over the lane, for rows |
| `town/aurenhal/canal_bridge` | 3.4 x 8 x 2.4 | a small high arched bridge along z, deck from 0 to 1.3 |
| `town/aurenhal/pergola` | 4 x 3.4 x 3.4 | wisteria on white posts, joins end to end along x |
| `town/aurenhal/glasshouse` | 11 x 7 x 8 | gold ribs, glowing flowers inside |
| `town/aurenhal/book_ring` | 5 x 5 x 2 | open books that float in a ring, pages shine; nought in its middle, the game turns it |
| `town/aurenhal/orrery` | 5 x 5 x 5 | gold rings and shining balls round a little sun; nought in its middle, the game turns it |
| `town/aurenhal/swan_boat` | 2.2 x 5.6 x 3.2 | a white boat with a swan's neck |

## 2. The first two zones

| Id | Size | What |
| --- | --- | --- |
| `ruins/sunblossom/goblin_hut` | 4.8 x 4.8 x 4.4 | sticks, hides, a stolen shutter |
| `ruins/sunblossom/goblin_totem` | 1.3 x 1.3 x 4.6 | a grinning face, pots, feathers |
| `ruins/sunblossom/goblin_fence` | 3 x 0.5 x 2 | crooked pointed sticks, joins end to end |
| `ruins/sunblossom/grotto_mouth` | 20 x 12 x 14 | Gloop Grotto: rounded wet rock, ferns, green slime that shines; way through 7 wide, 7 high, along z |
| `ruins/sunblossom/gloop_throne` | 9 x 7 x 6 | gold, bones, a bath tub and a broken cart in shining slime |
| `ruins/sunblossom/root_arch` | 14 x 5 x 9 | Bristleback's Den: a fallen giant's root as a gate, way through 6 |
| `ruins/sunblossom/ram_stone` | 3 x 2.6 x 3.6 | a boulder scarred by tusks (he runs into it) |
| `ruins/sunblossom/comb_arch` | 13 x 5 x 12 | Honeycomb Cliffs: an arch of comb, honey shines, way through 6 |
| `ruins/sunblossom/comb_throne` | 9 x 6 x 11 | a crown of comb |
| `ruins/moonwhisper/moon_well` | 6 x 6 x 1.4 | a round basin on two steps, water like moonlight |
| `ruins/moonwhisper/web_arch` | 16 x 4 x 14 | Silk Cathedral: two dead trees joined by webs like stained glass, way through 6 |
| `ruins/moonwhisper/web_pillar` | 4 x 4 x 13 | a trunk wrapped in silk |
| `ruins/moonwhisper/eggs` | 3 x 3 x 2.2 | eggs that shine through |
| `ruins/moonwhisper/hollow_tree` | 40 x 34 x 40 | Hollow Heart: the dead husk of the oldest tree, open to +z 9 wide and 14 high, hollow within r 13; blue light in its cracks |
| `ruins/moonwhisper/heart_root` | 8 x 8 x 5 | roots knotted round a blue light |

## 3. The other lairs and wilds

| Id | Size | What |
| --- | --- | --- |
| `ruins/dragonspine/skull_gate` | 14 x 5 x 11 | Gorrok's gate: tusks and skulls, way through 6 |
| `ruins/dragonspine/gorrok_throne` | 9 x 8 x 10 | rock and skulls |
| `ruins/dragonspine/vault_gate` | 24 x 8 x 20 | the Colossus Vault: a dwarf portal grown through by pink crystal, way through 8 |
| `ruins/dragonspine/vault_pillar` | 4 x 4 x 14 | a cut pillar with a shining crystal heart |
| `ruins/dragonspine/storm_nest` | 22 x 22 x 4.6 | a rim of whole trees and bones, open 7 wide to +z, within r 8 |
| `ruins/dragonspine/storm_spike` | 4 x 4 x 18 | a needle with copper veins, its tip shines |
| `ruins/goldsands/wagon_wreck` | 3.6 x 6 x 3 | a broken caravan wagon |
| `ruins/goldsands/rock_gate` | 26 x 9 x 18 | an arch of red rock, way through 10 |
| `ruins/goldsands/colossus` | 9 x 11 x 25 | a standing king, one arm lost |
| `ruins/goldsands/sun_throne` | 9 x 7 x 13 | a gold throne under a great sun disc that shines |
| `ruins/mistveil/troll_mound` | 9 x 9 x 5.4 | mud, logs and bones with a hole in front |
| `ruins/mistveil/witch_hat_hut` | 6 x 6 x 9.6 | a hut like a hat on a stump |
| `ruins/mistveil/bell_tower` | 7 x 7 x 16 | a drowned church's tower, leaning |
| `ruins/mistveil/cauldron_great` | 3.4 x 3.4 x 3.4 | bubbling green, shines |
| `ruins/stormcoast/pirate_tower` | 7 x 7 x 13 | a barrel-shaped lookout with a ship's wheel, black flag |
| `ruins/stormcoast/wreck_ribs` | 9 x 18 x 7 | a ship's ribs, one walks through |
| `ruins/stormcoast/siren_shell` | 5 x 4 x 5 | an open shell with a pearl that shines |
| `ruins/stormcoast/sea_arch` | 24 x 9 x 19 | an arch of dark green rock, way through 11 |
| `ruins/stormcoast/maw_gate` | 30 x 9 x 21 | Leviathan's Maw: the jaws of a sea dragon as a gate, way through 11 |
| `ruins/evernight/dragon_skull` | 7 x 10 x 6 | violet light in the eyes |
| `ruins/evernight/great_sword` | 2.4 x 1 x 13 | a sword as high as a house, stuck in the ground |
| `ruins/evernight/moon_gate` | 16 x 4 x 17 | Nyx' Eyrie: a ring of black stone, way through 9 |
| `ruins/evernight/armillary` | 12 x 12 x 12 | silver rings round a dead star; nought in its middle, the game turns it |
| `ruins/evernight/safe_light` | 1.6 x 1.6 x 3.6 | a pillar with a pale light |

## 4. Shared by all

| Id | Size | What |
| --- | --- | --- |
| `props/sign_arm` | 1.5 x 0.12 x 0.34 | one arrow board, its root at x = 0, pointing to +x, plain: the game writes on it |
| `props/signpost` | 0.5 x 0.5 x 3 | the post alone |
| `props/milestone` | 0.6 x 0.5 x 1.1 | a rounded stone with a small rune that shines |
| `props/shrine` | 1.8 x 1.5 x 2.8 | a wayside shrine: a little roof over a splinter of the Zite, candles, flowers |
| `props/forge` | 2.8 x 2.2 x 3.4 | hearth with hood and chimney, coals shine |
| `props/bridge_wood` | 4.4 x 14 x 1.6 | a timber road bridge along z, deck from 0 at the ends to 0.7 |
| `props/bridge_stone` | 5.6 x 20 x 2.4 | a stone road bridge, deck from 0 to 1.4, feet 7 m down |
| `props/footbridge` | 2.4 x 8 x 1.4 | a small arched one |
| `props/laundry` | 4 x 0.5 x 2.2 | shirts and sheets on a line |
| `props/bunting` | 6 x 0.2 x 0.8 | little flags on a cord, ends at y = 0 |
| `props/wagon` | 2.3 x 5 x 3 | a covered travelling wagon with a lantern |
| `props/orb` | 0.8 x 0.8 x 1.6 | a shining glass ball on a gold stand |

## Small things for the squares

My own, small and simple (`tools/places/small.py`); they serve until Percy, AD makes finer ones.

| Name | About, m (w x d x h) | What |
| --- | --- | --- |
| `props/cat_a`, `_b`, `_c` | 0.7 x 0.6 x 0.4 | a cat asleep, curled: ginger, dark, of three colours |
| `props/chess_table` | 0.9 x 0.9 x 0.95 | a round foot, a board, a game left standing |
| `props/cups` | 0.75 x 0.45 x 0.15 | three mugs and a loaf on a board, for the top of a table |
| `props/fruit_crate_a`, `_b`, `_c` | 0.9 x 0.6 x 0.4 | an open crate: apples; pumpkins and cabbages; fish on ice |
| `props/flower_tub_a`, `_b`, `_c` | 1.1 x 1.1 x 0.95 | half a barrel full of flowers |
| `props/snowman_a`, `_b` | 1.7 x 1.0 x 2.2; 1.1 x 0.6 x 1.4 | a snow man with a hat; a small one with a cap |
| `props/snow_lantern` | 0.8 x 0.8 x 0.7 | a pail of ice turned over, a candle in it, shines |

## Added while laying out

| Id | Size | What |
| --- | --- | --- |
| `town/aurenhal/terrace_walk` | 10 x 3 x 4.1 | the paved strip on a terrace's edge, joins end to end along x |
| `town/aurenhal/canal` | 5 x 8 x 0.6 | a length of canal with a stone rim, joins along z |
| `town/aurenhal/canal_basin` | 9 x 9 x 0.6 | the round basin where canals meet |
| `town/aurenhal/bridge_pier` | 7 x 7 x 0.0 | a pier with a lamp for the lake bridges |
| `town/stiltmere/deck` | 8 x 8 x 1.2 | a square of boards on poles; Stiltmere's streets are laid of these |
| `town/anvilrest/great_bell` | 5 x 2 x 6.1 | the great bell before the hold's gate |

## Later: out of the water at Gull's Rest (Chuck)

- `town/gullsrest/sea_stair`, `town/gullsrest/jetty_stair`: steps down into the harbour, of the quay's stone and of the jetty's wood, 2.6 and 2.2 m wide, the top at y 0, 7 m of steps down to a flat shelf 1.4 m long at y -4.6 (one metre under the water), two posts in red and white rings with a lamp beside its foot. They serve until Percy, AD makes finer ones; the shelf must stay as deep as it is.

## Later: the tailor's and the scribe's stalls (Robin's additions, 2; Chuck)

All have stand-ins of the right size (`tools/places/trades.py`). Used in every town from Millbrook on; the same loom and desk everywhere, the roof is the town's own.

| Id | Size | What |
| --- | --- | --- |
| `props/loom_a` | 1.6 x 1.0 x 1.9 | a loom, what is being woven on it in bright stripes, a shuttle, two treadles; the weaver sits at +z |
| `props/cloth_rolls` | 1.3 x 0.9 x 1.7 | bolts of cloth in all colours on two boards, one hanging down, a basket of yarn before it |
| `props/scribe_desk` | 1.9 x 0.8 x 1.5 | he stands at -z: a slope with an open leaf, ink and a white quill, a small lamp with a green shade that shines; five rolls with ribbons lie to the buyer |
| `props/scroll_rack` | 1.4 x 0.4 x 1.9 | lozenges full of rolls, a shining ball and two books on top |
| `props/sign_tailor`, `props/sign_scribe` | 0.6 x 0.2 x 0.75 | hang from a beam, y 0 above: a spool with its needle; a roll with its quill |
| `town/<hub>/booth` | 3.6 x 2.8 x 3.5 to 4.5 | the roof over them, open to +z, posts at x 1.6, z 1.2; under its front edge at least 2.3 m free, for it hangs before him who stands there. **millbrook** green shingles, blue posts, flower boxes on the eaves; **lanternroot** the cap of a great mushroom on four roots, shining below; **anvilrest** hewn stone and slates; **aurenhal** a turquoise and white tent roof that rises to a gold point; **saffra** orange and cream cloth over a high pole, carpets for a back wall; **stiltmere** reed on crooked poles, floats on a line; **emberhall** crossed beams, furs, snow; **gullsrest** a boat turned over upon four posts; **lastlight** night-blue canvas with stars sewn on, a shard for a lamp |

## Later: the Dawn Stair in the Golden Sands (Robin's additions, 6; Chuck)

Stand-ins in `tools/places/dawn.py`. Made are all (drops 40 and 44) but the needle and the landing; those would be a gift. Sandstone, lapis, gold; the way up a mesa 60 m high, seen from the road to Gull's Rest.

| Id | Size | What |
| --- | --- | --- |
| `ruins/goldsands/dawn_great`, `dawn_fire`, `dawn_frost`, `dawn_thunder` | 6.8 x 6.4 x 6.5; 2.6 x 2.6 x 2.3 | made (drop 40): each holds the meshes `dead` and `lit`; the great one has bones and opens |
| `ruins/goldsands/dawn_shell` | 1.1 x 0.8 x 0.35 | made (drop 40): half an eggshell; the scene sets it down, nobody else |
| `ruins/goldsands/dawn_step_a` to `_c` | 3.6 x 0.72 x 0.4 | made (drop 44): one step, top at y 0: whole, of two stones, broken. The game turns it by a quarter (`his.py`): it lies along z there and comes up towards -x, so that it can lean with the ground across the way |
| `ruins/goldsands/dawn_landing` | 5.7 x 4.8, top at y 0 | three great slabs between the last step and the round floor, a band of lapis; a low kerb with two suns on the side that falls away (-x) and round its corner at -z |
| `ruins/goldsands/dawn_rail` | 0.3 x 3 x 1.2 | two posts with a sun on each and a bronze rope, along z, joins end to end |
| `ruins/goldsands/dawn_lamp` | 0.7 x 0.7 x 1.9 | a bowl on a pillar, a splinter of light in it |
| `ruins/goldsands/dawn_shrine` | 4.4 x 1.7 x 3.5 | a niche with a small sun over a bowl of water, a seat at each side; its back to the rock |
| `ruins/goldsands/dawn_gate` | 7.7 x 1.5 x 8.6 | two slender stones, the rising sun between them; way through 4.8 wide, 5.4 high |
| `ruins/goldsands/dawn_needle` | 1.9 x 1.9 x 12 | two of them where one comes up to the top: slender, a gold point that shines by night; what one sees from the road |
| `ruins/goldsands/dawn_floor` | 21 across, flat | rings of pale stone and lapis, a sun whose rays go to where the crystals stand |
