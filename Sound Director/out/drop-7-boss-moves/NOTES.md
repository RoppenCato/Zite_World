# Drop 7: the bosses' own moves, the mounts, and what was still silent

By Melvin, SD, 2026-12-30. **Nobody has heard any of this yet.** It is measured; the choices are mine.

**Hear it:** `boss-moves.mp3` (111 s) and `mounts.mp3` in this folder; the `.txt` beside each says what comes when.
**The game's files:** all in `out/game/sounds/`; `sh tools/take.sh` takes them.

**The names** are those that Curt's `src/mobs/boss.gd` and `src/mobs/bosses/` ask: `<boss>_<move>_tell` before, `<boss>_<move>` when it happens, `_land` for what rains down. Every tell rises until the deed: with closed eyes one should hear that something comes, and from where. Also here: herbs picked, a quest's thing found and shining, the travel by waystone.

**The mounts** (their runs and calls are new since drop 16) have a step for each foot that comes down, a call, a small sound to themselves: `mount_moonstag_step`, `_call`, `_idle`, the same for `mount_emberlion` and `mount_starwyrm`, and `mount_starwyrm_wing`. The game does not ask for them yet: it plays the hero's step in grass.

**The rare mobs** (`rare_moonfang` and the others) and Murkroot's false images have their kin's voices: rows of their own on the same files, no weight.

**Origin and licence:** name by name in `out/game/sounds/CREDITS.md`; free recordings and our own model's.

**Not tested:** in a fight. A tell is as long as I judged; if a move's warning in the game is much shorter or longer, tell me the seconds.

| `lairs.py` | Takes | Seconds | What it is |
| --- | --- | --- | --- |
| `ankhamet_raise_guards` | 3 | 1.4 | Stone lids slide |
| `ankhamet_raise_guards_tell` | 2 | 2.9 | Rise, he says, in a tongue nobody has |
| `ankhamet_royal_curse` | 3 | 0.7 | The curse of the King |
| `ankhamet_royal_curse_tell` | 2 | 1.3 | The King raises a hand |
| `ankhamet_sun_beams` | 3 | 2.6 | Beams of the sun, and they turn |
| `ankhamet_sun_beams_tell` | 2 | 1.8 | The sun wakes in the walls |
| `dreadmoor_cannon_rows` | 3 | 1.4 | A row of cannon |
| `dreadmoor_cannon_rows_tell` | 2 | 1.3 | Run them out! |
| `dreadmoor_ghost_crew` | 3 | 2.4 | The drowned crew stands up |
| `dreadmoor_ghost_crew_tell` | 2 | 2.7 | All hands, he calls, and hands come |
| `dreadmoor_pistol` | 4 | 0.9 | Bang |
| `dreadmoor_pistol_hook` | 2 | 0.6 | The hook on its chain |
| `dreadmoor_pistol_tell` | 2 | 0.5 | The cock clicks back |
| `elderbark_blue_fire` | 3 | 2.0 | Blue fire |
| `elderbark_blue_fire_tell` | 2 | 1.5 | Blue light wakes in the hollow of him |
| `elderbark_root_rings` | 3 | 3.5 | A ring of roots bursts up |
| `elderbark_root_rings_tell` | 2 | 2.8 | Roots move under the floor |
| `elderbark_saplings` | 3 | 2.1 | Saplings spring up |
| `elderbark_saplings_tell` | 2 | 2.4 | The old wood calls the young |
| `gorrok_king_slam` | 3 | 1.3 | King slam |
| `gorrok_king_slam_tell` | 2 | 2.7 | Both fists go up |
| `gorrok_throw_rock` | 3 | 0.8 | and throws |
| `gorrok_throw_rock_land` | 3 | 1.3 | The rock comes down |
| `gorrok_throw_rock_tell` | 2 | 2.6 | Gorrok tears a rock loose |
| `herb_pick` | 4 | 1.1 | A herb is picked: a stalk snaps, leaves |
| `hrimgar_avalanche` | 3 | 2.6 | and the mountain answers |
| `hrimgar_avalanche_tell` | 2 | 2.7 | He roars at the mountain |
| `hrimgar_axe_throw` | 3 | 1.0 | The axe goes through the hall |
| `hrimgar_axe_throw_back` | 2 | 1.0 | and comes back to his hand |
| `hrimgar_axe_throw_tell` | 2 | 2.3 | He swings it round once |
| `hrimgar_ring_slam` | 3 | 1.3 | The floor of the hall breaks in rings |
| `hrimgar_ring_slam_tell` | 2 | 2.5 | The Jarl's axe goes up |
| `isolde_frost_lances` | 3 | 1.0 | and fly |
| `isolde_frost_lances_tell` | 2 | 1.3 | Lances of ice stand in the air |
| `isolde_ice_floor` | 3 | 1.2 | Ice runs over the floor |
| `isolde_ice_floor_tell` | 2 | 1.4 | The Queen lowers a hand |
| `isolde_ice_tomb` | 3 | 1.6 | and the ice shuts |
| `isolde_ice_tomb_tell` | 2 | 1.8 | Stay, she says |
| `king_gloop_join` | 1 | 2.9 | and flows together again |
| `king_gloop_jump` | 3 | 0.8 | Up he goes |
| `king_gloop_jump_land` | 3 | 3.0 | King Gloop lands |
| `king_gloop_jump_tell` | 2 | 1.7 | King Gloop gathers himself, wide and flat |
| `king_gloop_spit` | 3 | 0.5 | He spits |
| `king_gloop_spit_land` | 3 | 2.1 | and it lies there |
| `king_gloop_spit_tell` | 2 | 0.9 | His belly turns |
| `king_gloop_split` | 1 | 2.6 | He falls apart into three |
| `mawgrim_all_heads` | 3 | 1.8 | and all at once |
| `mawgrim_all_heads_tell` | 2 | 3.0 | All three |
| `mawgrim_fire_breath` | 3 | 1.8 | Breath of fire |
| `mawgrim_fire_breath_tell` | 2 | 2.6 | The head of fire draws breath |
| `mawgrim_frost_breath` | 3 | 1.8 | Breath of frost |
| `mawgrim_frost_breath_tell` | 2 | 2.6 | The head of frost draws breath |
| `mawgrim_head_slam` | 3 | 1.6 | A head comes down in the water |
| `mawgrim_head_slam_tell` | 2 | 2.3 | A neck goes back |
| `mawgrim_venom_breath` | 3 | 1.8 | Breath of venom |
| `mawgrim_venom_breath_land` | 3 | 1.3 | Venom that lies |
| `mawgrim_venom_breath_tell` | 2 | 2.4 | The head of venom draws breath |
| `morvane_fire_turn` | 3 | 1.6 | Fire |
| `morvane_fire_turn_land` | 3 | 1.1 | Fire falls |
| `morvane_fire_turn_tell` | 2 | 1.6 | His hands burn red |
| `morvane_frost_turn` | 3 | 1.6 | Frost |
| `morvane_frost_turn_land` | 3 | 1.1 | Frost falls |
| `morvane_frost_turn_tell` | 2 | 1.6 | His hands burn blue |
| `morvane_six_hands` | 3 | 2.4 | Six beams, and they turn |
| `morvane_six_hands_tell` | 2 | 1.9 | Six hands open |
| `morvane_thunder_turn` | 3 | 1.5 | Thunder |
| `morvane_thunder_turn_land` | 3 | 0.7 | Thunder falls |
| `morvane_thunder_turn_tell` | 2 | 1.6 | His hands burn gold |
| `mother_murkroot_bog_pools` | 3 | 1.3 | She flings the bog |
| `mother_murkroot_bog_pools_land` | 3 | 2.4 | A pool that bubbles |
| `mother_murkroot_bog_pools_tell` | 2 | 1.0 | The bog listens to her |
| `mother_murkroot_cauldron_splash` | 3 | 2.6 | Broth, boiling |
| `mother_murkroot_cauldron_splash_tell` | 2 | 1.3 | The cauldron tips |
| `mother_murkroot_false_images` | 3 | 2.5 | Four of her |
| `mother_murkroot_false_images_tell` | 2 | 3.0 | She laughs, and the laugh goes round the room |
| `mother_murkroot_great_hex` | 3 | 1.0 | You hop |
| `mother_murkroot_great_hex_cast` | 2 | 2.4 | She stirs and mutters: break it |
| `mother_murkroot_great_hex_tell` | 2 | 2.4 | Hex, hex, hex |
| `mother_murkroot_image_death` | 2 | 0.6 | A false one goes up in fog |
| `nyxaroth_breath_lanes` | 3 | 2.7 | Breath, in lanes, from the sky |
| `nyxaroth_breath_lanes_tell` | 2 | 2.8 | The great wings lift her over the peak |
| `nyxaroth_darkness` | 3 | 3.2 | Night falls on whoever stands outside the lights |
| `nyxaroth_darkness_tell` | 2 | 3.6 | The light goes out |
| `nyxaroth_tail_sweep` | 3 | 1.6 | The tail |
| `nyxaroth_tail_sweep_tell` | 2 | 1.3 | Scales over stone |
| `nyxaroth_wing_gust` | 3 | 2.2 | and the peak is swept clean |
| `nyxaroth_wing_gust_tell` | 2 | 1.8 | The wings open |
| `old_bristleback_long_rush` | 3 | 1.4 | and the ground shakes |
| `old_bristleback_long_rush_tell` | 2 | 2.4 | The old boar lowers his head and paws |
| `old_bristleback_root_up` | 3 | 2.9 | Earth and roots fly up |
| `old_bristleback_root_up_tell` | 2 | 1.0 | He digs his tusks in |
| `old_bristleback_stone` | 2 | 1.6 | He runs his head into a standing stone: it breaks, and he reels |
| `queen_honeymaw_drones` | 3 | 1.4 | Drones come out |
| `queen_honeymaw_drones_tell` | 2 | 1.3 | She hums, and the hive answers |
| `queen_honeymaw_great_sting` | 3 | 0.6 | and comes, sting first |
| `queen_honeymaw_great_sting_tell` | 2 | 1.2 | She draws back, and the hum climbs |
| `queen_honeymaw_honey_pool` | 3 | 0.5 | She throws it |
| `queen_honeymaw_honey_pool_land` | 3 | 2.6 | Honey on the ground |
| `queen_honeymaw_honey_pool_tell` | 2 | 1.0 | Honey wells up |
| `quest_find` | 3 | 1.5 | One of the things he looks for: a small bright yes |
| `quest_shine` | 2 | 2.0 | Something shines: here it is |
| `sekhar_burrow` | 3 | 1.3 | and bursts up under you |
| `sekhar_burrow_tell` | 2 | 1.4 | Sekhar goes under |
| `sekhar_poison_pool` | 3 | 0.4 | Poison is flung |
| `sekhar_poison_pool_land` | 3 | 2.0 | It eats into the sand |
| `sekhar_poison_pool_tell` | 2 | 0.9 | The sting drips |
| `sekhar_tail_line` | 3 | 1.3 | and falls the length of the pit |
| `sekhar_tail_line_tell` | 2 | 1.3 | The great tail comes up |
| `skarn_beams` | 3 | 1.8 | Beams of light |
| `skarn_beams_tell` | 2 | 1.6 | Light gathers in his crystals |
| `skarn_colossal_stomp` | 3 | 1.3 | and set down |
| `skarn_colossal_stomp_tell` | 2 | 3.0 | A foot like a tower is lifted |
| `skarn_shield_crystals` | 3 | 2.4 | Crystals grow and shut round him |
| `skarn_shield_crystals_tell` | 2 | 1.4 | The floor splits |
| `thalassor_sea_breath` | 3 | 2.4 | and leaves it |
| `thalassor_sea_breath_tell` | 2 | 2.7 | His throat fills with the sea |
| `thalassor_tidal_wave` | 3 | 2.8 | and comes |
| `thalassor_tidal_wave_tell` | 2 | 2.8 | The sea draws back |
| `thalassor_whirlpool` | 3 | 3.4 | The whirlpool pulls |
| `thalassor_whirlpool_tell` | 2 | 2.4 | The water begins to turn |
| `vexweave_drop_land` | 2 | 1.3 | She drops from the roof |
| `vexweave_eggs` | 3 | 0.7 | Eggs are laid |
| `vexweave_eggs_hatch` | 3 | 1.0 | An egg hatches |
| `vexweave_eggs_tell` | 2 | 1.3 | Vexweave calls her children |
| `vexweave_venom` | 3 | 0.4 | She spits |
| `vexweave_venom_land` | 3 | 1.1 | It hisses on the floor |
| `vexweave_venom_tell` | 2 | 0.9 | Venom rises |
| `vexweave_web_lines` | 3 | 0.8 | Web, from wall to wall |
| `vexweave_web_lines_tell` | 2 | 1.5 | Threads are drawn tight |
| `vyrathax_dive` | 3 | 1.6 | and comes down through the nest |
| `vyrathax_dive_tell` | 2 | 2.6 | Vyrathax goes up |
| `vyrathax_lightning_rings` | 3 | 0.9 | Lightning |
| `vyrathax_lightning_rings_land` | 4 | 1.1 | Lightning strikes a ring |
| `vyrathax_lightning_rings_tell` | 2 | 1.3 | The air stands on end |
| `vyrathax_storm` | 3 | 2.0 | The storm itself strikes |
| `vyrathax_storm_breath` | 3 | 1.8 | Breath of storm |
| `vyrathax_storm_breath_tell` | 2 | 2.5 | He draws the storm in |
| `waystone_travel` | 1 | 4.3 | Through the waystone: the stone hums, he is drawn up into light and set down |
| `zithrael_falling_sky` | 3 | 1.6 | One falls |
| `zithrael_falling_sky_land` | 4 | 1.3 | A piece of the sky strikes |
| `zithrael_falling_sky_tell` | 2 | 2.0 | The stars come loose |
| `zithrael_great_cleave` | 3 | 1.5 | The great cleave |
| `zithrael_great_cleave_tell` | 2 | 2.7 | A sword taller than he goes back |
| `zithrael_heartbeat` | 3 | 3.7 | and the hall beats with it |
| `zithrael_heartbeat_tell` | 2 | 1.7 | The stolen heart beats: lub, dub |
| `zithrael_night_lances` | 3 | 1.0 | and fly |
| `zithrael_night_lances_tell` | 2 | 1.4 | Lances of night stand round him |
| `zithrael_sword_wave` | 3 | 1.4 | and lets it go across the hall |
| `zithrael_sword_wave_tell` | 2 | 1.3 | The blade fills with night |

| `mounts.py` | Takes | Seconds | What it is |
| --- | --- | --- | --- |
| `mount_emberlion_call` | 3 | 2.6 | The emberlion greets him: a roar not in anger, embers |
| `mount_emberlion_idle` | 2 | 1.4 | The emberlion hums low in its chest |
| `mount_emberlion_step` | 6 | 0.5 | The emberlion's paw: soft and heavy, a spark or two |
| `mount_moonstag_call` | 3 | 2.8 | The moonstag calls as he gets on |
| `mount_moonstag_idle` | 2 | 0.9 | The moonstag breathes out |
| `mount_moonstag_step` | 6 | 0.9 | The moonstag's hoof comes down: a real hoof, and a little light in it |
| `mount_starwyrm_call` | 3 | 4.1 | The starwyrm's voice: high for a dragon, and stars fall from it |
| `mount_starwyrm_idle` | 2 | 2.3 | The starwyrm mutters |
| `mount_starwyrm_step` | 6 | 0.8 | The starwyrm's claw: weight, and nails over the ground |
| `mount_starwyrm_wing` | 4 | 1.0 | One beat of the starwyrm's wings |
