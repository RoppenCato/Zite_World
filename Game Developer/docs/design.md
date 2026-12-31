# Zite World: the design

The one list of names, ids, places and numbers. **Ids are a promise**: data, art, icons, effects and sounds all use them. Adding is free; renaming is asked of Roland, GD. Everything not in the brief is Roland, GD's choice ("mine, 2026-12-30").
No name, picture or sound of a real game.

## 1. The story in five lines

All magic in the world flows from **the Zite**, a living crystal as tall as a mountain that hangs over the city of **Aurenhal** and gives the land its colours. Long ago King **Zithrael** of the north broke off its heart to live for ever, and over his kingdom the sun
never rose again: **Evernight**. The broken light leaks out into the world: beasts grow strange, the dead do not lie still, stones wake. You wake in a small camp in the woods with a splinter of the Zite in your hand, and it glows when you win. Fell what the broken light has twisted, grow strong on it,
and carry the splinter north.

## 2. The world

One land, 3072 by 3072 m, x east from -1536 to 1536, z **south** from -1536 to 1536 (north is -z), y up. A sea round the north-east, east edge of the marshes and the south; mountains round the west and north. No loading, no walls: harder land is simply harder.
Run 5.4 m/s; mount +60 % from level 20, +100 % from 40, +150 % at 60. Waystones (one in each hub) carry him to any waystone he has touched. A **Homeward Charm** (10 min) takes him to the last inn he bound to.

**Landmarks seen from everywhere:** the Zite, a huge crystal spire hanging over Aurenhal, violet at the root and turquoise at the tip, with a slow ring of light; the Isles of Evernight, floating castles in the northern sky.

| Zone id | Name | Levels | Centre | About how wide | Light and colour |
| --- | --- | --- | --- | --- | --- |
| `sunblossom` | Sunblossom Valley | 1-7 | 0, 1080 | 900 x 750 | golden morning, fresh greens, flower meadows in pink, white and yellow, blue river, white windmills, standing stones |
| `moonwhisper` | Moonwhisper Woods | 8-15 | -1000, 970 | 950 x 900 | violet dusk under huge trees, teal and pink glowing plants, fireflies, light shafts, glowing pools |
| `dragonspine` | Dragonspine Mountains | 16-23 | -1050, 0 | 950 x 950 | clear high blue, sunlit snow on purple rock, pines, crystal veins in pink and blue, dwarf-built bridges |
| `crownlands` | The Crownlands (Aurenhal) | city | 0, 0 | radius 400 | warm eternal afternoon, blossom trees, a round lake, white walls and turquoise roofs |
| `goldsands` | Golden Sands | 24-31 | 1050, 0 | 950 x 950 | amber and coral dunes, deep turquoise sky and oasis, sandstone and lapis ruins |
| `mistveil` | Mistveil Marshes | 32-39 | 1000, 1000 | 950 x 900 | green-gold fog, black water, willow veils, will-o'-wisps in green and violet, crooked stilt houses |
| `frostfang` | Frostfang Peaks | 40-47 | -1000, -1000 | 950 x 950 | pink and cyan low sun on snow, deep blue ice, aurora by day as well, a frozen castle |
| `stormcoast` | Stormbreaker Coast | 48-54 | 1020, -1000 | 950 x 950 | slate and teal storm sky with bright breaks, lightning far out, green cliffs, white surf, lighthouse beam |
| `evernight` | Evernight Kingdom | 55-60 | 0, -1050 | 900 x 850 | night with a giant moon, galaxy and aurora, violet grass, glowing blue trees, floating ruins, gold light in dead windows |

### Hubs (safe: no mob comes in, music of their own, each has: innkeeper (bind, sells food and drink), vendor, class trainers, waystone, quest givers)

| Id | Name | At | What it is |
| --- | --- | --- | --- |
| `hearthglade` | Hearthglade Camp | -60, 1290 | **the start.** A woodland camp of foresters and herb women: tents, a great fire, tree houses, strings of lanterns, a small stream. Trainers here teach up to level 8 |
| `millbrook` | Millbrook | 80, 900 | a village of flower-roofed cottages and white windmills on the river |
| `lanternroot` | Lanternroot | -830, 900 | a village in and under giant trees, rope bridges, mushroom lamps |
| `anvilrest` | Anvilrest | -860, -10 | a stone hold in a mountain side, forge light, banners |
| `aurenhal` | Aurenhal, the Crown City | 0, 0 | **the city**, r 210: white walls, four gates and bridges over the lake, terraces up to the Zite Plaza under the crystal; market, smiths' street, mages' tower, warriors' hall, stables, inn, gardens. Everything is taught here |
| `saffra` | Saffra Oasis | 900, 20 | a tent and domed-house town round a turquoise pool with palms |
| `stiltmere` | Stiltmere | 880, 940 | crooked houses on poles over black water, green lanterns |
| `emberhall` | Emberhall | -840, -830 | a huge warm timber hall in the snow, braziers, furs |
| `gullsrest` | Gull's Rest | 860, -840 | a harbour with a tall lighthouse |
| `lastlight` | Last Light | 0, -640 | a camp of the last free northerners round a shard that still shines |

Roads join: hearthglade - millbrook - aurenhal (south gate); millbrook - lanternroot - anvilrest - aurenhal (west gate); aurenhal (east gate) - saffra - stiltmere - millbrook; anvilrest - emberhall; aurenhal (north gate) - lastlight; saffra - gullsrest; emberhall - lastlight - gullsrest.

### Areas (where the mobs live) and lairs

`id | name | x, z | radius | mobs and levels`. Lairs are marked **L**: harder to reach (behind the area, up a path, over a bridge, behind water), one boss each, an arena of level ground r 22 to 30.

**sunblossom** (rivers from the north-west to the south-east; woods in the south round the camp)
- `dewdrop_glade` Dewdrop Glade | -190, 1270 | 85 | green_slime 1-2
- `bramble_run` Bramble Run | 110, 1280 | 95 | wild_boar 2-3
- `humming_meadow` Humming Meadow | 250, 1110 | 110 | giant_bee 3-4
- `windmill_fields` Windmill Fields | 50, 1040 | 110 | meadow_wolf 3-5
- `goblin_tors` Goblin Tors | -240, 1030 | 120 | goblin_scavenger, goblin_slinger 4-6 (ancient standing stones)
- `bristle_hollow` Bristle Hollow | 330, 930 | 90 | wild_boar 5-6, meadow_wolf 6
- **L** `gloop_grotto` Gloop Grotto | -390, 1190 | 35 | boss `king_gloop` 6
- **L** `bristle_den` Bristleback's Den | 440, 850 | 35 | boss `old_bristleback` 7
- **L** `honeycomb_cliffs` Honeycomb Cliffs | 420, 1220 | 35 | boss `queen_honeymaw` 7

**moonwhisper**
- `gleamcap_path` Gleamcap Path | -620, 1010 | 120 | forest_sprite 8-9
- `hunters_rise` Hunter's Rise | -760, 1190 | 115 | goblin_hunter 9-11
- `silkwood` Silkwood | -1050, 1200 | 140 | giant_spider 10-12
- `moonpool` The Moonpool | -1010, 940 | 115 | enchanted_wolf 11-13
- `elder_grove` Elder Grove | -1250, 930 | 140 | treant 13-15
- `fairy_ruins` Fairy Ring Ruins | -1080, 710 | 110 | forest_sprite 13-14, enchanted_wolf 14
- **L** `silk_cathedral` Silk Cathedral | -1250, 1340 | 40 | boss `vexweave` 13
- **L** `hollow_heart` Hollow Heart | -1410, 780 | 40 | boss `elderbark` 15

**dragonspine**
- `copperdig` Copperdig Mines | -770, 170 | 115 | kobold_digger, kobold_candler 16-18
- `feather_crags` Feather Crags | -1100, 250 | 125 | harpy 17-19
- `trollbridge` Trollbridge Pass | -1190, 60 | 130 | mountain_troll 18-21
- `crystal_hollow` Crystal Hollow | -1000, -190 | 125 | stone_golem 20-22 (an open crystal cavern: a gorge full of giant crystals)
- `wyvern_roost` Wyvern Roost | -1300, -160 | 130 | young_wyvern 21-23
- **L** `gorroks_throne` Gorrok's Throne | -1400, 140 | 40 | boss `gorrok` 20
- **L** `colossus_vault` Colossus Vault | -1120, -330 | 40 | boss `skarn` 22
- **L** `stormnest` The Stormnest | -1440, -270 | 40 | boss `vyrathax` 23

**goldsands**
- `scarab_dunes` Scarab Dunes | 690, 130 | 130 | scarab 24-25
- `caravan_wreck` Caravan Wreck | 850, -190 | 120 | desert_bandit, bandit_archer 25-27
- `whispering_waste` Whispering Waste | 1100, 190 | 140 | sand_spirit 26-28
- `stinger_canyon` Stinger Canyon | 1310, 60 | 125 | giant_scorpion 27-29
- `necropolis` The Necropolis | 1180, -210 | 140 | mummy, mummy_priest 28-31
- **L** `deathstalker_pit` Deathstalker Pit | 1440, 190 | 40 | boss `sekhar` 28
- **L** `buried_palace` The Buried Palace | 1370, -290 | 45 | boss `ankhamet` 31

**mistveil**
- `leech_shallows` Leech Shallows | 650, 870 | 120 | giant_leech 32-33
- `scaleback_huts` Scaleback Huts | 820, 1140 | 120 | lizardman_warrior, lizardman_shaman 33-35
- `sunken_graves` Sunken Graves | 1110, 890 | 130 | drowned_dead, bone_archer 34-36
- `bogtroll_mounds` Bogtroll Mounds | 1080, 1210 | 130 | bog_troll 36-38
- `witchlight_fen` Witchlight Fen | 1310, 1020 | 125 | swamp_witch 36-38
- **L** `murkroots_hut` Murkroot's Hut | 1430, 880 | 40 | boss `mother_murkroot` 37
- **L** `drowned_shrine` The Drowned Shrine | 1330, 1340 | 45 | boss `mawgrim` 39

**frostfang**
- `howling_firs` Howling Firs | -640, -870 | 125 | ice_wolf 40-42
- `yeti_terraces` Yeti Terraces | -860, -1090 | 125 | yeti 41-43
- `mirror_lake` Mirror Lake | -1090, -870 | 130 | ice_elemental 42-44
- `giants_steading` Giants' Steading | -1270, -790 | 130 | frost_giant 43-46
- `castle_rime` Castle Rime | -1170, -1190 | 140 | frost_wraith 44-47
- **L** `hrimgars_hall` Hrimgar's Hall | -1430, -880 | 45 | boss `hrimgar` 45
- **L** `rime_throne` The Rime Throne | -1370, -1370 | 45 | boss `isolde` 47

**stormcoast** (sea in the north and east, islands joined by bridges and sandbars)
- `wreckers_beach` Wreckers' Beach | 660, -870 | 120 | pirate_cutthroat 48-50
- `screaming_cliffs` Screaming Cliffs | 840, -1090 | 115 | storm_harpy 48-50
- `tidepools` The Tidepools | 1090, -880 | 120 | water_elemental 49-52
- `siren_skerries` Siren Skerries | 1270, -1060 | 120 | siren 50-53
- `blackwake_cove` Blackwake Cove | 1080, -1190 | 120 | pirate_cutthroat, pirate_gunner 50-52
- `serpent_sound` Serpent Sound | 1350, -820 | 115 | sea_serpent 52-54
- **L** `the_black_wake` The Black Wake | 1200, -1370 | 40 | boss `dreadmoor` 52 (the deck of a wrecked galleon)
- **L** `leviathans_maw` Leviathan's Maw | 1450, -960 | 45 | boss `thalassor` 54

**evernight**
- `ashen_march` Ashen March | -180, -790 | 120 | shadow_beast 55-56
- `fallen_abbey` Fallen Abbey | 200, -820 | 120 | corrupted_mage 55-57
- `knights_field` Field of Knights | -140, -1030 | 130 | dark_knight 56-58
- `shattered_gardens` Shattered Gardens | 200, -1080 | 125 | fallen_guardian 57-59
- `dragon_graves` Dragons' Graves | -350, -1190 | 125 | ancient_dragon 58-59 (elite, alone)
- `evernight_castle` Evernight Castle | 0, -1270 | 110 | dark_knight, corrupted_mage 59-60
- **L** `hollow_observatory` The Hollow Observatory | 390, -1240 | 40 | boss `morvane` 57
- **L** `nyx_eyrie` Nyx' Eyrie | -420, -1400 | 45 | boss `nyxaroth` 59
- **L** `throne_of_night` The Throne of Night | 0, -1420 | 45 | boss `zithrael` 60

**crownlands**: no fighting; practice dummies in the warriors' yard; deer, birds, butterflies.

## 3. Mobs

`way`: melee, ranged (throws or shoots), caster (cast bar, can be interrupted), charger, ambusher. Every mob from level 4 on has one **special** that is told beforehand (a red shape on the ground that fills, or a cast bar) and can be walked out of or interrupted.
`rig` tells the Art Director what may share bones and movements: `man` (the hero's skeleton and his movements), `four` (the wolf's and boar's), `own`.

| Id | Name | Race | Rig | How it looks | Way | Special |
| --- | --- | --- | --- | --- | --- | --- |
| `green_slime` | Green Slime | slime | own | a glossy see-through drop with a leaf on top, bubbles and a core that glows | melee, hops | splits a little drop when it falls (looks only) |
| `wild_boar` | Wild Boar | beast | four | stout, moss and flowers on the back, big tusks | charger | rushes in a line |
| `giant_bee` | Giant Bee | insect | own | round, furry, big wings, pollen trail | melee, flies | sting: poison 6 s |
| `meadow_wolf` | Meadow Wolf | beast | four | russet and cream, big ruff | melee, pairs | leaps at you |
| `goblin_scavenger` | Goblin Scavenger | goblin | man, short | big ears, patched hood, sack, rusty blade | melee | flees at 20 % and calls friends |
| `goblin_slinger` | Goblin Slinger | goblin | man, short | the same people, a sling and goggles | ranged | bomb: a circle on the ground |
| `forest_sprite` | Forest Sprite | fae | own | a small glowing body of petals with leaf wings | caster | Pollen Burst (cast) |
| `giant_spider` | Giant Spider | spider | own | jewel-blue shell, glowing marks | ambusher | web: roots 3 s |
| `treant` | Treant | plant | own or man, tall | a walking old tree, mossy, lights in the eyes | melee, slow | roots burst from the ground in a circle |
| `goblin_hunter` | Goblin Hunter | goblin | man, short | leaf cloak, bow | ranged | aimed shot along a line |
| `enchanted_wolf` | Enchanted Wolf | beast | four | midnight blue with stars and glowing runes in the fur | melee | blinks behind you |
| `kobold_digger` | Kobold Digger | kobold | man, short | dog-faced, candle on the hat, pick | melee | digs up: throws rubble in a cone |
| `kobold_candler` | Kobold Candler | kobold | man, short | robes, a staff of candles | caster | Wax Fire (cast) |
| `harpy` | Harpy | harpy | own | woman and bird, violet feathers | melee, flies | swoops along a line |
| `mountain_troll` | Mountain Troll | troll | man, huge | blue-grey, stone growing on the shoulders, a tree for a club | melee, heavy | slam: a circle before him |
| `stone_golem` | Stone Golem | elemental | man, huge | hewn blocks held by pink crystal light | melee, heavy | stone skin, then a stomp |
| `young_wyvern` | Young Wyvern | dragon | own | two legs, wings, teal and copper | melee and breath | breath in a cone |
| `scarab` | Dune Scarab | insect | own | lapis and gold shell | melee, packs of three | curls up and rolls |
| `desert_bandit` | Desert Bandit | human | man | veils, sabre | melee | throws sand: dazes |
| `bandit_archer` | Bandit Archer | human | man | veils, bow | ranged | rain of arrows: a circle |
| `sand_spirit` | Sand Spirit | elemental | own | a whirl of sand with a golden mask | caster | whirl that wanders |
| `giant_scorpion` | Giant Scorpion | insect | own | black-red glass shell, glowing sting | melee | tail strike: a line; poison |
| `mummy` | Mummy | undead | man | loose wraps, turquoise light within | melee, slow | grips and drains (cast) |
| `mummy_priest` | Tomb Priest | undead | man | gold mask, crook | caster | heals others (cast), curse |
| `giant_leech` | Giant Leech | beast | own | wet, dark violet, round mouth of teeth | melee | latches on: drains |
| `lizardman_warrior` | Scaleback Warrior | lizardman | man, tail | green-gold scales, spear, shell shield | melee | spear dash |
| `lizardman_shaman` | Scaleback Shaman | lizardman | man, tail | feathers, a totem staff | caster | healing rain on his own |
| `drowned_dead` | Drowned Dead | undead | man | bones, weeds, green light in the ribs | melee | rises once more |
| `bone_archer` | Bone Archer | undead | man | bones, bow | ranged | volley |
| `bog_troll` | Bog Troll | troll | man, huge | moss and mushrooms, long arms | melee, heavy | heals fast until burnt or hit hard |
| `swamp_witch` | Swamp Witch | human | man | crooked hat, lantern, many rags | caster | Hex (cast): a frog for 2 s; bubbling pool |
| `ice_wolf` | Ice Wolf | beast | four | white, ice spikes along the back | melee, pairs | frost bite: slows |
| `yeti` | Yeti | giantkin | man, huge | long white fur, blue face, horns | melee, heavy | throws a great snowball |
| `ice_elemental` | Ice Elemental | elemental | own | floating shards round a bright heart | caster | ring of ice |
| `frost_giant` | Frost Giant | giant | man, giant | beard of ice, fur and iron, great axe | melee, heavy | cleave cone, then shards |
| `frost_wraith` | Frost Wraith | undead | own | torn veils of frost, a crown | caster | wail: fear 2 s (cast) |
| `pirate_cutthroat` | Blackwake Cutthroat | human | man | striped shirt, scarf, cutlass | melee | flurry |
| `pirate_gunner` | Blackwake Gunner | human | man | big hat, blunderbuss | ranged | powder keg: a circle |
| `siren` | Siren | sea folk | own or man | coral crown, long tail fins, floats on water | caster | song: pulls you to her (cast) |
| `water_elemental` | Tide Elemental | elemental | own | a wave that stands, shells within | melee | wave along a line |
| `storm_harpy` | Storm Harpy | harpy | own | the harpy in slate and white, sparks | melee, flies | lightning mark that follows, then strikes |
| `sea_serpent` | Sea Serpent | dragon | own | a long finned coil rising from the shallows | melee and breath | water jet that sweeps |
| `shadow_beast` | Shadow Beast | shadow | four | black smoke, violet eyes, spikes | melee | fades and strikes from behind |
| `corrupted_mage` | Corrupted Mage | human | man | torn star robe, floating books | caster | void orbs; blink |
| `dark_knight` | Dark Knight | undead | man | black plate, violet fire in the helm, great sword | melee, heavy | three swings in a row, the last is wide |
| `fallen_guardian` | Fallen Guardian | construct | man, huge | cracked marble and gold with wings of light | melee, heavy | beam that sweeps |
| `ancient_dragon` | Ancient Dragon | dragon | own | a great four-legged dragon, dusk violet | elite | breath cone, tail, wing gust |

**Rare ones** (`rare`): one for each zone, a mob in another colour with a name and four times the health, seen now and then in one of the areas, sure to give a rare piece: Dewdrop the Pink (`rare_dewdrop`, slime), Moonfang (`rare_moonfang`, enchanted_wolf), Old Lodestone (`rare_lodestone`, stone_golem),
Khepri-Gold (`rare_khepri`, scarab), Auntie Bog (`rare_auntie`, bog_troll), Snowmane (`rare_snowmane`, ice_wolf), One-Eyed Nell (`rare_nell`, pirate_gunner), The Pale Rider's Hound (`rare_palehound`, shadow_beast).

### Bosses (each has an entrance line, 2 to 4 told mechanics, a change at half health, its own trinket; back after 10 minutes; all can be done alone)

| Id | Name | Looks | What one must learn |
| --- | --- | --- | --- |
| `king_gloop` | King Gloop | a slime as large as a house with a gold crown, coins and bones inside | jumps to a marked circle; at half he splits into three that join again unless killed |
| `old_bristleback` | Old Bristleback | a boar as high as a cottage, a tree growing on its back | runs in long lines; lure it into the stones and it is stunned |
| `queen_honeymaw` | Queen Honeymaw | a great bee with a crown of comb | calls drones; honey pools slow you |
| `vexweave` | Vexweave the Silkmother | a huge blue spider, eggs shine through her | eggs hatch unless burst; web lines on the ground |
| `elderbark` | Elderbark the Hollow | a giant treant with a fire of blue light inside | roots in rings, safe between them; heals from saplings |
| `gorrok` | Gorrok Stonefist | a troll king on a throne of skulls and stone | throws rocks, then grows angry at half: faster slams |
| `skarn` | Skarn, the Crystal Colossus | a golem all of pink and blue crystal | beams between crystals; break the crystals that shield it |
| `vyrathax` | Vyrathax the Stormwing | a great wyvern, copper and storm blue | flies up and dives along lines; lightning circles |
| `sekhar` | Sekhar the Deathstalker | a scorpion as large as a wagon train | burrows and comes up beneath you; poison pools |
| `ankhamet` | Ankhamet, the Buried King | a giant mummy king in black and gold, floating | sun beams turn round the hall; raises guards |
| `mother_murkroot` | Mother Murkroot | an old witch on a walking cauldron | hexes (interrupt), pools, false images |
| `mawgrim` | Mawgrim the Drowned Maw | a hydra with three heads | each head another breath; at half a fourth grows |
| `hrimgar` | Hrimgar, Jarl of the Frost Giants | a giant with an axe of ice and a crown of horns | ring slams outward: stand near, then far; avalanche |
| `isolde` | Isolde, the Rime Queen | a ghost queen in a gown of ice | ice floor spreads; frost lances; tomb you must break |
| `dreadmoor` | Captain Dreadmoor | a ghost captain, half barnacle, hook and pistol | cannon fire in rows on the deck; ghost crew |
| `thalassor` | Thalassor, the Leviathan | a sea dragon that rises round the rock | tidal waves with one gap; whirlpool pulls |
| `morvane` | Morvane the Hollow Archmage | robes with a galaxy within, six floating hands | fire, frost and thunder in turn, each with its answer |
| `nyxaroth` | Nyxaroth, the Evernight Dragon | the largest dragon, starry wings | breath from the air in lanes; darkness with safe lights |
| `zithrael` | King Zithrael, the Evernight King | a crowned king in black and starlight, the stolen heart of the Zite in his breast, a sword taller than he | three acts: the sword, the night (the sky falls), the heart (all his moves together). About four minutes |

## 4. The two classes

A hero has: health; rage (warrior, 0 to 100, builds on hits given and taken, ebbs away out of battle) or mana. Stats: **Strength** (warrior's damage), **Intellect** (magician's damage and mana), **Stamina** (health), **Critical**, **Haste** (swing, cast, cooldown between skills), **Armour**.
Shared wait between skills 1.3 s (haste shortens it, never under 0.9). Rank n of a skill is learnt at the n-th level in the list. ★ = the great ones at even tens.

### Warrior (`warrior`): sword, axe, mace; one hand and shield, or two hands

| Id | Name | Learnt at (ranks) | Cost | Wait | What it does |
| --- | --- | --- | --- | --- | --- |
| `w_attack` | Attack | 1 | | swing | by itself, once begun with a right click, by the weapon's speed |
| `w_crushing_blow` | Crushing Blow | 1 8 16 24 32 40 48 56 | 15 | | instant: weapon and more |
| `w_war_cry` | War Cry | 2 12 22 32 42 52 | 10 | | more strength, 5 min |
| `w_charge` | Charge | 4 26 46 | gives 15 | 10 | 6 to 25 m: rushes in, dazes 1.2 s |
| `w_open_wounds` | Open Wounds | 6 14 22 30 38 46 54 | 10 | | bleeds 15 s |
| `w_hamstring` | Hamstring | 9 | 8 | | slows by half, 8 s |
| `w_cyclone` ★ | Cyclone Slash | 10 20 30 40 50 60 | 25 | 6 | spins: all within 5.5 m |
| `w_pommel` | Pommel Strike | 13 | 5 | 12 | breaks a cast, silences 4 s |
| `w_earthshaker` | Earthshaker | 16 28 40 52 | 20 | 10 | stamps: all within 7 m, slows |
| `w_headsman` | Headsman's Due | 18 27 36 45 54 | 15+ | | only under 25 % health: enormous, uses all rage |
| `w_skyfall` ★ | Skyfall Leap | 20 35 50 | | 22 | leaps up to 25 m to a place, comes down on all within 6 m |
| `w_second_wind` | Second Wind | 23 38 53 | | 60 | heals 30 % over 6 s |
| `w_armorbreaker` | Armorbreaker | 25 37 49 | 10 | | armour down, stacks to 5 |
| `w_steelstorm` ★ | Storm of Steel | 30 45 60 | 30 | 45 | 5 s of whirling, moves freely, cannot be stopped |
| `w_iron_skin` | Iron Skin | 33 | | 90 | half harm, 8 s |
| `w_titan` ★ | Titan's Wrath | 40 | | 120 | grows huge for 15 s: more harm, longer reach, each swing sends out a wave |
| `w_faultline` | Faultline | 43 55 | 25 | 14 | the ground tears open 18 m ahead, throws them up |
| `w_ancestors` ★ | Call of Ancestors | 50 | | 150 | three ghost warriors fight 15 s |
| `w_unbroken` | Unbroken | 57 | | passive | once in 3 min a killing blow leaves him at 20 % |
| `w_worldbreaker` ★ | Worldbreaker | 60 | 50 | 180 | a blade of light as large as a tower falls from the sky |

Talent-given: `w_mortal_wound` (Warlord), `w_blood_frenzy` (Berserker), `w_shield_slam` and `w_aegis` (Guardian).

### Magician (`magician`): staff in two hands, or wand and orb

| Id | Name | Learnt at (ranks) | Cast | Wait | What it does |
| --- | --- | --- | --- | --- | --- |
| `m_wand` | Spark | 1 | swing | | small bolts from her wand or staff, by themselves between her spells, once begun with a right click (costs nothing); the wand quick and weak, the staff slow and stronger (Robin, 2026-12-31) |
| `m_fireball` | Fireball | 1 7 13 19 25 31 37 43 49 55 | 2.0 | | strikes and burns 6 s |
| `m_frostbolt` | Frostbolt | 2 9 15 21 27 33 39 45 51 57 | 1.8 | | strikes and slows 40 % for 5 s |
| `m_thunderbolt` | Thunderbolt | 4 11 17 23 29 35 41 47 53 59 | 1.8 | | crits more; a crit jumps to two more; gives a Static Charge |
| `m_kindled_mind` | Kindled Mind | 5 20 35 50 | | | more intellect, 30 min |
| `m_frost_ring` | Frost Ring | 6 24 42 | | 20 | all within 8 m are frozen to the ground 5 s |
| `m_blink` | Blink | 8 | | 12 | 16 m the way he goes |
| `m_chain_lightning` ★ | Chain Lightning | 10 20 30 40 50 60 | 1.6 | 6 | jumps through five; a Static Charge for each |
| `m_cinderbrand` | Cinderbrand | 12 22 32 42 52 | | | burns 15 s |
| `m_discharge` | Discharge | 14 26 38 50 | | 1 | lets all Static Charges (up to 5) go: more for each, round about; five daze 1.5 s |
| `m_frost_ward` | Frost Ward | 16 28 40 52 | | 25 | a shield of ice that takes harm |
| `m_hush` | Hush | 18 | | 18 | breaks a cast, silences 4 s |
| `m_blizzard` ★ | Blizzard | 20 32 44 56 | channel 6 | | ice falls on a place of 8 m, slows |
| `m_wellspring` | Wellspring | 23 | channel 5 | 90 | 60 % mana back |
| `m_wildfire` | Wildfire | 25 37 49 | | 8 | bursts, and spreads his burns to all within 9 m |
| `m_meteor` ★ | Meteor | 30 45 60 | 1.5 | 30 | a burning rock from the sky on a place, leaves a burning crater |
| `m_crystal_tomb` | Crystal Tomb | 34 | | 150 | 5 s nothing can hurt him; heals 20 % |
| `m_ball_lightning` | Ball Lightning | 36 48 | | 18 | drifts ahead, strikes the three nearest again and again |
| `m_stormcaller` ★ | Stormcaller | 40 | | 120 | 15 s: a storm over him that strikes; Thunderbolt twice as fast |
| `m_glacier_orb` | Glacier Orb | 43 54 | | 20 | rolls ahead, throws shards, bursts |
| `m_phoenix` ★ | Phoenix | 50 | 1.5 | 150 | a bird of fire burns a path, then fights 15 s; should he fall meanwhile he rises again |
| `m_time_warp` | Time Warp | 56 | | 180 | 30 % haste, 15 s |
| `m_cataclysm` ★ | Cataclysm | 60 | 2 | 180 | 8 s of meteors, ice spears and lightning on 14 m |

Talent-given: `m_combustion` (Pyromancer), `m_ice_lance` (Cryomancer), `m_overload` (Stormweaver).

### Talents

One point each level from 2 (59 at 60). A row opens for every 5 points spent in its tree. Taken back freely at any time out of battle. Each tree: 7 rows, 14 to 15 talents, the last a skill or a change that makes the build. Numbers are first settings, in `data/talents.json`.

**Warrior: Warlord** (`warlord`: heavy two-handed blows, bleeding, the finish): Heavy Hand (5: two-handed harm), Deep Cuts (3: Open Wounds), Quick Study (2: Crushing Blow costs less) / Bloodscent (3: more harm to who bleeds), Long Stride (2: Charge wait), Tactician (3: rage from Charge) /
Rolling Blows (3: Cyclone more), Opened Guard (2: crit against dazed) / **Mortal Wound** (1, skill `w_mortal_wound`), Weapon Lore (5: sword crit, axe bleed, mace daze) / Ruin (3: crits harder), Merciless (2: Headsman under 35 %) / Gorestorm (2: Cyclone spreads Open Wounds), Executioner (3: a kill gives rage and refunds) /
**Red Harvest** (1: Headsman's Due that kills sets back Cyclone and Skyfall, and heals 10 %).
**Berserker** (`berserker`: speed, crits, never stops): Fury (5: crit), Quick Hands (3: swing speed), Thick Blood (2: rage ebbs slower) / Bloodthirst (3: crits heal), Battle Trance (3: a crit makes the next Crushing Blow free), Wild Swings (2: rage from swings) / Frenzy (5: after a crit faster swings), Whirl (2: Cyclone wait) /
**Blood Frenzy** (1, skill `w_blood_frenzy`), Pain is Fuel (3: harm by missing health) / Rampage (3: each blow in a row more), Unstoppable (2: free of slows after Charge) / Steel Tempest (3: Storm of Steel longer), Savage (2: crit harm) / **Endless Rage** (1: while Titan's Wrath or Storm of Steel lasts skills cost nothing).
**Guardian** (`guardian`: shield, wall, thorns): Toughness (5: armour), Shield Mastery (3: block), Taunting Blows (2: more rage when hit) / Thorns (3: throws harm back), Steady (3: less harm when many are near), Firm Grip (2: Pommel wait) / **Shield Slam** (1, skill `w_shield_slam`), Vitality (5: stamina) /
Reprisal (3: a block makes Shield Slam stronger), Living Wall (2: Iron Skin wait) / Aftershock (3: Earthshaker leaves broken ground), Second Skin (2: Second Wind stronger) / Bulwark (3: block heals), Colossus (2: Titan's Wrath gives armour) / **Aegis** (1, skill `w_aegis`: a dome that throws back all for 6 s).

**Magician: Pyromancer** (`pyromancer`: burns that grow and spread): Kindling (5: fire harm), Slow Burn (3: burns last longer), Quick Spark (2: Fireball faster) / Scorched Earth (3: Meteor and Wildfire), Ember Heart (3: burning foes give mana), Singe (2: crit against burning) / Cinderstorm (2: Cinderbrand strikes two more), Pyre (5: burns stack to 3) /
**Combustion** (1, skill `m_combustion`), Hot Streak (3: after two crits an instant Fireball) / Backdraft (3: Wildfire wait), Flameskin (2: attackers burn) / Conflagration (3: the dying burst if burning), Sunfire (2: more against bosses) / **Heart of the Phoenix** (1: every eighth Fireball is a small phoenix).
**Cryomancer** (`cryomancer`: many at once, slows, shatters): Deep Cold (5: frost harm), Bitter Wind (3: slows more), Thin Ice (2: Frost Ring wait) / Shatter (3: crit against frozen and slowed), Hoarfrost (3: Blizzard larger), Cold Blood (2: mana back) / Ice Barrier (3: Frost Ward stronger), Icicles (3: Frostbolt leaves icicles that fly with the next) /
**Ice Lance** (1, skill `m_ice_lance`), Permafrost (2: slowed foes do less harm) / Winter's Reach (2: range), Frozen Heart (3: health) / Avalanche (3: Blizzard may freeze), Orbiter (2: Glacier Orb wait) / **Absolute Zero** (1: Frost Ring and Blizzard's end freeze all for 3 s and burst for a part of the harm).
**Stormweaver** (`stormweaver`: build up, let go): Charged Air (5: thunder harm), Static Field (3: chance of a second charge), Quicksilver (2: faster steps after Blink) / Arc (3: jumps further and to more), Conductor (3: Discharge wider), Grounded (2: less harm from spells) / Surge (5: haste for each charge), Flashover (2: Blink strikes where he leaves) /
**Overload** (1, skill `m_overload`), High Voltage (3: crit harm) / Storm Cell (3: charges hold up to 8), Live Wire (2: Ball Lightning longer) / Thunderhead (3: Discharge at full charges calls a bolt from the sky), Superconductor (2: slowed foes take more thunder) / **Eye of the Storm** (1: Discharge at full gives back half its charges).

## 5. Things

**Slots:** head, shoulders, chest, hands, legs, feet, weapon, offhand, trinket 1, trinket 2. **Tiers** at level 1, 5, 10, 15 ... 60.
**Kinds:** warrior `sword axe mace` (one hand, speed 2.6, 2.4, 2.8), `greatsword greataxe greatmace` (two hands, 3.4, 3.3, 3.7), `shield`; magician `staff` (two hands), `wand`, `orb` (offhand). Armour: warrior plate, magician cloth.

| Tier | Level | Look of all its things | Warrior's armour "... of the" | Magician's armour "... of the" |
| --- | --- | --- | --- | --- |
| 0 | 1 | rough wood and iron, linen, leather | Wayfarer | Novice |
| 1 | 5 | bronze and green leather, sunflowers and leaves | Meadowguard | Sunpetal |
| 2 | 10 | silvered steel, violet petals, crescent moons | Moonwarden | Moonpetal |
| 3 | 15 | living wood and bark plates, teal glowing sap | Elderbark | Fae Circle |
| 4 | 20 | dwarf steel, square and heavy, blue runes | Dragonspine | Runed Peak |
| 5 | 25 | white and gold, sun discs, lapis | Sunlion | Mirage |
| 6 | 30 | black and gold, scarabs, turquoise | Buried King | Golden Oracle |
| 7 | 35 | green bronze, bone and shell, green wisp light | Drowned Oath | Mistweaver |
| 8 | 40 | pale steel and white fur, fangs of ice | Frostfang | White Winter |
| 9 | 45 | clear blue ice and silver filigree | Rimelord | Rime Queen |
| 10 | 50 | navy and brass, coral, small lightning | Stormbreaker | Tempest |
| 11 | 55 | obsidian with violet light, spikes | Nightbound | Astral Choir |
| 12 | 60 | starlight: white gold and deep violet, floating shards | Evernight King | Fallen Star |

Each weapon kind has one set name a tier (`data/items.json`: Norm writes them, e.g. tier 4 sword "Runesplitter"). Full name: `[Flaming |Frozen |Thundering ]<name>`; armour `<piece> of the <joint name>`.
**Rarity:** common white `#e8e6df`, uncommon green `#5fd35f`, rare blue `#4aa3ff`, epic violet `#b45cff`, legendary orange `#ff9a2e`. Weapons, epic 40 % and legendary 80 %, carry an **element**: Flaming (blows burn), Frozen (blows slow, now and then freeze), Thundering (blows jump to another). It is seen on the blade or staff.
**Where from:** any mob about 1 piece in 7 kills with a promise after 14 without; always for his class (Robin, 2026-12-30); bosses 2 to 3 pieces, never common; rare ones a sure rare. Coins, junk to sell (by race), quest things.

**Trinkets** (each boss has one, the rest from quests, rare ones and chance): `trk_gloop_crown` (king_gloop), `trk_bristle_tusk`, `trk_honey_jar`, `trk_silk_spindle`, `trk_hollow_acorn`, `trk_stonefist_knuckle`, `trk_prism_core`, `trk_stormfeather`, `trk_stinger_vial`, `trk_hourglass`, `trk_murk_lantern`, `trk_hydra_tooth`,
`trk_jarls_horn`, `trk_rime_mirror`, `trk_dread_compass`, `trk_leviathan_pearl`, `trk_hollow_star`, `trk_night_scale`, `trk_zite_heart`; others: `trk_lucky_clover`, `trk_ember_bottle`, `trk_horseshoe`, `trk_thunder_drum`, `trk_frozen_tear`, `trk_giants_belt_buckle`, `trk_sprite_dust`, `trk_old_medal`, `trk_scarab_brooch`.
At least half of them change how one plays (Charge twice; Fireball leaves burning ground; Thunderbolt jumps once more; Discharge heals; Cyclone draws them in; at 30 % health a slime takes the blows ...); the rest are stats and "use" ones.

**Potions and food:** healing and mana potions (one shared wait of 60 s), food and drink out of battle.

**Mounts** (Robin: "at 20, 40 and 60"): `mount_moonstag` (+60 %), `mount_emberlion` (+100 %), `mount_starwyrm` (+150 %). None is bought: at each of these levels a letter comes, and the animal waits where it leads (`docs/state/folk.md`, `waits.gd`).

## 6. Quests

Simple: fell so many, gather so many (dropped), reach a place, fell a boss, listen, look, bring word or a thing to somebody. 152 of them, fifteen to twenty a zone, all in the first three hubs' style: two or three lines of words, a clear task with a count at the side and marks on the map ("!" there is one, "?" it is done). Each gives xp, coins and often a piece to choose from two.
**The book is never empty** (Roland, GD, 2026-12-30): at every level from 1 to 60 at least two quests stand open that are no boss's.
**No way onward hangs on a boss.** Word to the next land comes after plain errands: `sb_dusk` at level 6 after the stones, then `mw_up`, `ds_crown`, `cr_sand`, `gs_marsh`, `cr_north`, `ff_coast`, `sc_night`. A boss is a thing beside the road: his quest opens at his own level (King Gloop 6, the Queen and Old Bristleback 7), pays more than any other near it, and its page says "A hard one. Come back stronger, or with potions."
Every zone ends with its lair bosses. The thread: the splinter glows; each zone's great one held a fragment; in the end all of them open the Throne of Night. Aurenhal has endless daily bounties from level 20.

## 7. Falling, time, pace

- Falling: he rises at the nearest hub's waystone after a moment, whole, nothing lost (mine). At a boss's lair he rises just outside it, or in the town if he chooses (mine, 2026-12-30: Ross walked back for up to three minutes each time). Out of battle health comes back quickly, food quicker.
- A day of 40 minutes, two thirds of it light; Evernight is always night, Moonwhisper always dusk under the trees.
- About 15 hours to 60 for somebody who quests and grinds; a fight with a mob of his level 9 to 13 s for a quarter to two fifths of his health, a boss 2 to 4 minutes, Zithrael five (Robin, 2026-12-30: "way too easy"; his harm is half, `his_harm` in `curves.json`; the numbers mine). Two at once are dangerous, three a mistake. A rare one is not to be tanked (Robin): who only stands and strikes loses.
- Something new every ten minutes: a level, a skill, a piece, a talent, a new place.

## 8. Keys

WASD move (A and D sidestep), mouse: a free cursor; a right click on an enemy begins the auto-attack, in reach at once, else as soon as he is there (Robin, 2026-12-31), a left click only chooses; on people and things both talk and take. The right one held turns him and the eye, the left one the eye alone, both together he runs; the wheel zooms, held and drawn it turns the eye alone. **Tab** next enemy, **1-9, 0, -, =** first bar, **Shift + the same** second bar, **Space** jump, **Q** dodge (3 s wait: Robin, 2026-12-30), **E** use or talk, **F** the attack on and off, at the nearest if nobody is chosen, **R** or mouse4 run by itself, **Z** mount, **X** sit,
**B** the bag, **Shift + B** all bags, **Shift** over a thing: what he wears beside it, **C** character, **P** spellbook, **N** talents, **L** quests, **M** map, **V** name plates, **H** Homeward Charm, **Esc** lets go of the target, then the menu, **F8** a report by voice, **F11** full screen.
