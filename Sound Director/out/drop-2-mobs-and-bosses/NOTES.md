# Drop 2: mobs and bosses

By Melvin, SD, 2026-12-30. **Nobody has heard any of this yet.** It is measured and compared with sounds Robin liked in the older games; the choices are mine.

**Hear it:** `first-zones.mp3` (82 s: call, attack, hurt, death of the first three zones' mobs) and `bosses.mp3` (3 min: how each boss comes and falls) in this folder; the `.txt` says what comes when.
**The game's files:** all in `out/game/sounds/` with the whole `index.json` and `CREDITS.md`; `sh tools/take.sh` in the Game Developer folder takes them.

**All 47 mobs and 19 bosses**: `_call`, `_attack`, `_hurt`, `_death`, `_idle`, and the bosses' `_rage` at half their health. **The specials by the names in Curt's `minds.json`**: `_tell` rises until it happens, then the deed; `_cast`, `_land`, `_out`, `_in` as his code asks. Also `slime_hop`, `bee_loop`, `mob_shot`, `mob_arrow`, `wing_flap`, `egg_*`, `crystal_*`, `ice_tomb_*`, `sapling_death`.

**Where the throats come from.** Our own model on this computer (soundbox), no recording of anybody. The best takes were chosen by measure: clean, one sound, little noise. A machine's throat can always be odd: if one sounds wrong, say its name and I make it again.

**Not tested:** in the game. **Open:** the bosses' own moves, when Curt has named them.

| `mobs.py` | Takes | Seconds | What it is |
| --- | --- | --- | --- |
| `ancient_dragon_attack` | 3 | 1.0 | Ancient Dragon: it strikes |
| `ancient_dragon_call` | 3 | 3.5 | Ancient Dragon: it has seen you |
| `ancient_dragon_death` | 2 | 4.8 | Ancient Dragon: it falls |
| `ancient_dragon_hurt` | 3 | 1.2 | Ancient Dragon: hurt |
| `ancient_dragon_idle` | 2 | 2.5 | Ancient Dragon: to itself |
| `ankhamet_attack` | 3 | 2.8 | Ankhamet, the Buried King: it strikes |
| `ankhamet_call` | 2 | 5.4 | Ankhamet, the Buried King: it has seen you |
| `ankhamet_death` | 1 | 5.1 | Ankhamet, the Buried King: it falls |
| `ankhamet_hurt` | 2 | 2.5 | Ankhamet, the Buried King: hurt |
| `ankhamet_idle` | 2 | 5.4 | Ankhamet, the Buried King: to itself |
| `ankhamet_rage` | 1 | 8.5 | Ankhamet, the Buried King: at half his health he changes |
| `bandit_archer_attack` | 3 | 0.5 | Bandit Archer: it strikes |
| `bandit_archer_call` | 3 | 1.2 | Bandit Archer: it has seen you |
| `bandit_archer_death` | 2 | 1.6 | Bandit Archer: it falls |
| `bandit_archer_hurt` | 3 | 0.3 | Bandit Archer: hurt |
| `bandit_archer_idle` | 2 | 1.2 | Bandit Archer: to itself |
| `bee_loop` | 1 loop | 3.0 | A bee hangs in the air (loops) |
| `bog_troll_attack` | 3 | 1.4 | Bog Troll: it strikes |
| `bog_troll_call` | 3 | 1.8 | Bog Troll: it has seen you |
| `bog_troll_death` | 2 | 2.9 | Bog Troll: it falls |
| `bog_troll_hurt` | 3 | 0.6 | Bog Troll: hurt |
| `bog_troll_idle` | 2 | 1.8 | Bog Troll: to itself |
| `bone_archer_attack` | 3 | 0.5 | Bone Archer: it strikes |
| `bone_archer_call` | 3 | 1.0 | Bone Archer: it has seen you |
| `bone_archer_death` | 2 | 1.2 | Bone Archer: it falls |
| `bone_archer_hurt` | 3 | 0.4 | Bone Archer: hurt |
| `bone_archer_idle` | 2 | 0.7 | Bone Archer: to itself |
| `corrupted_mage_attack` | 3 | 0.6 | Corrupted Mage: it strikes |
| `corrupted_mage_call` | 3 | 1.6 | Corrupted Mage: it has seen you |
| `corrupted_mage_death` | 2 | 1.9 | Corrupted Mage: it falls |
| `corrupted_mage_hurt` | 3 | 0.3 | Corrupted Mage: hurt |
| `corrupted_mage_idle` | 2 | 1.6 | Corrupted Mage: to itself |
| `dark_knight_attack` | 3 | 1.0 | Dark Knight: it strikes |
| `dark_knight_call` | 3 | 1.8 | Dark Knight: it has seen you |
| `dark_knight_death` | 2 | 2.0 | Dark Knight: it falls |
| `dark_knight_hurt` | 3 | 0.6 | Dark Knight: hurt |
| `dark_knight_idle` | 2 | 1.8 | Dark Knight: to itself |
| `desert_bandit_attack` | 3 | 0.5 | Desert Bandit: it strikes |
| `desert_bandit_call` | 3 | 1.2 | Desert Bandit: it has seen you |
| `desert_bandit_death` | 2 | 1.6 | Desert Bandit: it falls |
| `desert_bandit_hurt` | 3 | 0.3 | Desert Bandit: hurt |
| `desert_bandit_idle` | 2 | 1.2 | Desert Bandit: to itself |
| `dreadmoor_attack` | 3 | 2.2 | Captain Dreadmoor: it strikes |
| `dreadmoor_call` | 2 | 4.8 | Captain Dreadmoor: it has seen you |
| `dreadmoor_death` | 1 | 4.8 | Captain Dreadmoor: it falls |
| `dreadmoor_hurt` | 2 | 1.5 | Captain Dreadmoor: hurt |
| `dreadmoor_idle` | 2 | 4.9 | Captain Dreadmoor: to itself |
| `dreadmoor_rage` | 1 | 8.0 | Captain Dreadmoor: at half his health he changes |
| `drowned_dead_attack` | 3 | 0.8 | Drowned Dead: it strikes |
| `drowned_dead_call` | 3 | 1.8 | Drowned Dead: it has seen you |
| `drowned_dead_death` | 2 | 1.7 | Drowned Dead: it falls |
| `drowned_dead_hurt` | 3 | 0.5 | Drowned Dead: hurt |
| `drowned_dead_idle` | 2 | 1.8 | Drowned Dead: to itself |
| `elderbark_attack` | 3 | 1.2 | Elderbark the Hollow: it strikes |
| `elderbark_call` | 2 | 3.6 | Elderbark the Hollow: it has seen you |
| `elderbark_death` | 1 | 5.9 | Elderbark the Hollow: it falls |
| `elderbark_hurt` | 2 | 1.9 | Elderbark the Hollow: hurt |
| `elderbark_idle` | 2 | 4.2 | Elderbark the Hollow: to itself |
| `elderbark_rage` | 1 | 6.2 | Elderbark the Hollow: at half his health he changes |
| `enchanted_wolf_attack` | 3 | 1.8 | Enchanted Wolf: it strikes |
| `enchanted_wolf_call` | 3 | 1.8 | Enchanted Wolf: it has seen you |
| `enchanted_wolf_death` | 2 | 1.6 | Enchanted Wolf: it falls |
| `enchanted_wolf_hurt` | 3 | 1.7 | Enchanted Wolf: hurt |
| `enchanted_wolf_idle` | 2 | 1.8 | Enchanted Wolf: to itself |
| `fallen_guardian_attack` | 3 | 0.5 | Fallen Guardian: it strikes |
| `fallen_guardian_call` | 3 | 2.0 | Fallen Guardian: it has seen you |
| `fallen_guardian_death` | 2 | 3.8 | Fallen Guardian: it falls |
| `fallen_guardian_hurt` | 3 | 0.7 | Fallen Guardian: hurt |
| `fallen_guardian_idle` | 2 | 2.0 | Fallen Guardian: to itself |
| `forest_sprite_attack` | 3 | 0.8 | Forest Sprite: it strikes |
| `forest_sprite_call` | 3 | 1.4 | Forest Sprite: it has seen you |
| `forest_sprite_death` | 2 | 1.9 | Forest Sprite: it falls |
| `forest_sprite_hurt` | 3 | 0.4 | Forest Sprite: hurt |
| `forest_sprite_idle` | 2 | 1.4 | Forest Sprite: to itself |
| `frost_giant_attack` | 3 | 1.5 | Frost Giant: it strikes |
| `frost_giant_call` | 3 | 1.8 | Frost Giant: it has seen you |
| `frost_giant_death` | 2 | 3.2 | Frost Giant: it falls |
| `frost_giant_hurt` | 3 | 0.5 | Frost Giant: hurt |
| `frost_giant_idle` | 2 | 1.8 | Frost Giant: to itself |
| `frost_wraith_attack` | 3 | 2.1 | Frost Wraith: it strikes |
| `frost_wraith_call` | 3 | 3.0 | Frost Wraith: it has seen you |
| `frost_wraith_death` | 2 | 2.9 | Frost Wraith: it falls |
| `frost_wraith_hurt` | 3 | 1.7 | Frost Wraith: hurt |
| `frost_wraith_idle` | 2 | 2.9 | Frost Wraith: to itself |
| `giant_bee_attack` | 3 | 0.5 | Giant Bee: it strikes |
| `giant_bee_call` | 3 | 0.9 | Giant Bee: it has seen you |
| `giant_bee_death` | 2 | 1.5 | Giant Bee: it falls |
| `giant_bee_hurt` | 3 | 0.3 | Giant Bee: hurt |
| `giant_bee_idle` | 2 | 1.2 | Giant Bee: to itself |
| `giant_leech_attack` | 3 | 0.6 | Giant Leech: it strikes |
| `giant_leech_call` | 3 | 1.3 | Giant Leech: it has seen you |
| `giant_leech_death` | 2 | 2.3 | Giant Leech: it falls |
| `giant_leech_hurt` | 3 | 0.3 | Giant Leech: hurt |
| `giant_leech_idle` | 2 | 1.3 | Giant Leech: to itself |
| `giant_scorpion_attack` | 3 | 0.7 | Giant Scorpion: it strikes |
| `giant_scorpion_call` | 3 | 1.6 | Giant Scorpion: it has seen you |
| `giant_scorpion_death` | 2 | 2.0 | Giant Scorpion: it falls |
| `giant_scorpion_hurt` | 3 | 0.5 | Giant Scorpion: hurt |
| `giant_scorpion_idle` | 2 | 1.6 | Giant Scorpion: to itself |
| `giant_spider_attack` | 3 | 0.5 | Giant Spider: it strikes |
| `giant_spider_call` | 3 | 1.4 | Giant Spider: it has seen you |
| `giant_spider_death` | 2 | 1.6 | Giant Spider: it falls |
| `giant_spider_hurt` | 3 | 0.5 | Giant Spider: hurt |
| `giant_spider_idle` | 2 | 0.8 | Giant Spider: to itself |
| `goblin_hunter_attack` | 3 | 0.8 | Goblin Hunter: it strikes |
| `goblin_hunter_call` | 3 | 1.8 | Goblin Hunter: it has seen you |
| `goblin_hunter_death` | 2 | 1.7 | Goblin Hunter: it falls |
| `goblin_hunter_hurt` | 3 | 0.5 | Goblin Hunter: hurt |
| `goblin_hunter_idle` | 2 | 1.8 | Goblin Hunter: to itself |
| `goblin_scavenger_attack` | 3 | 0.8 | Goblin Scavenger: it strikes |
| `goblin_scavenger_call` | 3 | 1.8 | Goblin Scavenger: it has seen you |
| `goblin_scavenger_death` | 2 | 1.7 | Goblin Scavenger: it falls |
| `goblin_scavenger_hurt` | 3 | 0.5 | Goblin Scavenger: hurt |
| `goblin_scavenger_idle` | 2 | 1.8 | Goblin Scavenger: to itself |
| `goblin_slinger_attack` | 3 | 0.8 | Goblin Slinger: it strikes |
| `goblin_slinger_call` | 3 | 1.8 | Goblin Slinger: it has seen you |
| `goblin_slinger_death` | 2 | 1.7 | Goblin Slinger: it falls |
| `goblin_slinger_hurt` | 3 | 0.5 | Goblin Slinger: hurt |
| `goblin_slinger_idle` | 2 | 1.8 | Goblin Slinger: to itself |
| `gorrok_attack` | 3 | 1.1 | Gorrok Stonefist: it strikes |
| `gorrok_call` | 2 | 4.4 | Gorrok Stonefist: it has seen you |
| `gorrok_death` | 1 | 5.0 | Gorrok Stonefist: it falls |
| `gorrok_hurt` | 2 | 0.7 | Gorrok Stonefist: hurt |
| `gorrok_idle` | 2 | 4.6 | Gorrok Stonefist: to itself |
| `gorrok_rage` | 1 | 6.5 | Gorrok Stonefist: at half his health he changes |
| `green_slime_attack` | 3 | 0.4 | Green Slime: it strikes |
| `green_slime_call` | 3 | 0.6 | Green Slime: it has seen you |
| `green_slime_death` | 2 | 1.0 | Green Slime: it falls |
| `green_slime_hurt` | 3 | 0.3 | Green Slime: hurt |
| `green_slime_idle` | 2 | 0.7 | Green Slime: to itself |
| `harpy_attack` | 3 | 0.8 | Harpy: it strikes |
| `harpy_call` | 3 | 1.8 | Harpy: it has seen you |
| `harpy_death` | 2 | 1.7 | Harpy: it falls |
| `harpy_hurt` | 3 | 0.5 | Harpy: hurt |
| `harpy_idle` | 2 | 1.8 | Harpy: to itself |
| `hrimgar_attack` | 3 | 1.1 | Hrimgar, Jarl of the Frost Giants: it strikes |
| `hrimgar_call` | 2 | 4.2 | Hrimgar, Jarl of the Frost Giants: it has seen you |
| `hrimgar_death` | 1 | 5.3 | Hrimgar, Jarl of the Frost Giants: it falls |
| `hrimgar_hurt` | 2 | 0.6 | Hrimgar, Jarl of the Frost Giants: hurt |
| `hrimgar_idle` | 2 | 4.2 | Hrimgar, Jarl of the Frost Giants: to itself |
| `hrimgar_rage` | 1 | 3.9 | Hrimgar, Jarl of the Frost Giants: at half his health he changes |
| `ice_elemental_attack` | 3 | 0.9 | Ice Elemental: it strikes |
| `ice_elemental_call` | 3 | 2.0 | Ice Elemental: it has seen you |
| `ice_elemental_death` | 2 | 1.8 | Ice Elemental: it falls |
| `ice_elemental_hurt` | 3 | 0.6 | Ice Elemental: hurt |
| `ice_elemental_idle` | 2 | 2.0 | Ice Elemental: to itself |
| `ice_wolf_attack` | 3 | 0.8 | Ice Wolf: it strikes |
| `ice_wolf_call` | 3 | 1.2 | Ice Wolf: it has seen you |
| `ice_wolf_death` | 2 | 1.4 | Ice Wolf: it falls |
| `ice_wolf_hurt` | 3 | 0.7 | Ice Wolf: hurt |
| `ice_wolf_idle` | 2 | 1.2 | Ice Wolf: to itself |
| `isolde_attack` | 3 | 1.6 | Isolde, the Rime Queen: it strikes |
| `isolde_call` | 2 | 3.7 | Isolde, the Rime Queen: it has seen you |
| `isolde_death` | 1 | 4.8 | Isolde, the Rime Queen: it falls |
| `isolde_hurt` | 2 | 1.3 | Isolde, the Rime Queen: hurt |
| `isolde_idle` | 2 | 3.5 | Isolde, the Rime Queen: to itself |
| `isolde_rage` | 1 | 6.2 | Isolde, the Rime Queen: at half his health he changes |
| `king_gloop_attack` | 3 | 0.8 | King Gloop: it strikes |
| `king_gloop_call` | 2 | 2.5 | King Gloop: it has seen you |
| `king_gloop_death` | 1 | 3.7 | King Gloop: it falls |
| `king_gloop_hurt` | 2 | 0.6 | King Gloop: hurt |
| `king_gloop_idle` | 2 | 2.5 | King Gloop: to itself |
| `king_gloop_rage` | 1 | 4.3 | King Gloop: at half his health he changes |
| `kobold_candler_attack` | 3 | 0.8 | Kobold Candler: it strikes |
| `kobold_candler_call` | 3 | 1.8 | Kobold Candler: it has seen you |
| `kobold_candler_death` | 2 | 1.7 | Kobold Candler: it falls |
| `kobold_candler_hurt` | 3 | 0.5 | Kobold Candler: hurt |
| `kobold_candler_idle` | 2 | 1.8 | Kobold Candler: to itself |
| `kobold_digger_attack` | 3 | 0.8 | Kobold Digger: it strikes |
| `kobold_digger_call` | 3 | 1.8 | Kobold Digger: it has seen you |
| `kobold_digger_death` | 2 | 1.7 | Kobold Digger: it falls |
| `kobold_digger_hurt` | 3 | 0.5 | Kobold Digger: hurt |
| `kobold_digger_idle` | 2 | 1.8 | Kobold Digger: to itself |
| `lizardman_shaman_attack` | 3 | 0.8 | Scaleback Shaman: it strikes |
| `lizardman_shaman_call` | 3 | 1.8 | Scaleback Shaman: it has seen you |
| `lizardman_shaman_death` | 2 | 1.7 | Scaleback Shaman: it falls |
| `lizardman_shaman_hurt` | 3 | 0.7 | Scaleback Shaman: hurt |
| `lizardman_shaman_idle` | 2 | 1.8 | Scaleback Shaman: to itself |
| `lizardman_warrior_attack` | 3 | 0.8 | Scaleback Warrior: it strikes |
| `lizardman_warrior_call` | 3 | 1.8 | Scaleback Warrior: it has seen you |
| `lizardman_warrior_death` | 2 | 1.7 | Scaleback Warrior: it falls |
| `lizardman_warrior_hurt` | 3 | 0.5 | Scaleback Warrior: hurt |
| `lizardman_warrior_idle` | 2 | 1.8 | Scaleback Warrior: to itself |
| `mawgrim_attack` | 3 | 1.4 | Mawgrim the Drowned Maw: it strikes |
| `mawgrim_call` | 2 | 4.7 | Mawgrim the Drowned Maw: it has seen you |
| `mawgrim_death` | 1 | 5.3 | Mawgrim the Drowned Maw: it falls |
| `mawgrim_hurt` | 2 | 0.8 | Mawgrim the Drowned Maw: hurt |
| `mawgrim_idle` | 2 | 4.7 | Mawgrim the Drowned Maw: to itself |
| `mawgrim_rage` | 1 | 6.4 | Mawgrim the Drowned Maw: at half his health he changes |
| `meadow_wolf_attack` | 3 | 0.5 | Meadow Wolf: it strikes |
| `meadow_wolf_call` | 3 | 1.2 | Meadow Wolf: it has seen you |
| `meadow_wolf_death` | 2 | 1.4 | Meadow Wolf: it falls |
| `meadow_wolf_hurt` | 3 | 0.4 | Meadow Wolf: hurt |
| `meadow_wolf_idle` | 2 | 1.2 | Meadow Wolf: to itself |
| `morvane_attack` | 3 | 1.9 | Morvane the Hollow Archmage: it strikes |
| `morvane_call` | 2 | 3.6 | Morvane the Hollow Archmage: it has seen you |
| `morvane_death` | 1 | 4.6 | Morvane the Hollow Archmage: it falls |
| `morvane_hurt` | 2 | 1.6 | Morvane the Hollow Archmage: hurt |
| `morvane_idle` | 2 | 3.7 | Morvane the Hollow Archmage: to itself |
| `morvane_rage` | 1 | 6.5 | Morvane the Hollow Archmage: at half his health he changes |
| `mother_murkroot_attack` | 3 | 1.1 | Mother Murkroot: it strikes |
| `mother_murkroot_call` | 2 | 3.9 | Mother Murkroot: it has seen you |
| `mother_murkroot_death` | 1 | 5.4 | Mother Murkroot: it falls |
| `mother_murkroot_hurt` | 2 | 0.8 | Mother Murkroot: hurt |
| `mother_murkroot_idle` | 2 | 3.9 | Mother Murkroot: to itself |
| `mother_murkroot_rage` | 1 | 5.6 | Mother Murkroot: at half his health he changes |
| `mountain_troll_attack` | 3 | 1.4 | Mountain Troll: it strikes |
| `mountain_troll_call` | 3 | 1.8 | Mountain Troll: it has seen you |
| `mountain_troll_death` | 2 | 2.9 | Mountain Troll: it falls |
| `mountain_troll_hurt` | 3 | 0.6 | Mountain Troll: hurt |
| `mountain_troll_idle` | 2 | 1.8 | Mountain Troll: to itself |
| `mummy_attack` | 3 | 1.3 | Mummy: it strikes |
| `mummy_call` | 3 | 2.4 | Mummy: it has seen you |
| `mummy_death` | 2 | 1.9 | Mummy: it falls |
| `mummy_hurt` | 3 | 1.1 | Mummy: hurt |
| `mummy_idle` | 2 | 2.4 | Mummy: to itself |
| `mummy_priest_attack` | 3 | 1.6 | Tomb Priest: it strikes |
| `mummy_priest_call` | 3 | 2.7 | Tomb Priest: it has seen you |
| `mummy_priest_death` | 2 | 2.1 | Tomb Priest: it falls |
| `mummy_priest_hurt` | 3 | 1.4 | Tomb Priest: hurt |
| `mummy_priest_idle` | 2 | 2.7 | Tomb Priest: to itself |
| `nyxaroth_attack` | 3 | 2.4 | Nyxaroth, the Evernight Dragon: it strikes |
| `nyxaroth_call` | 2 | 4.8 | Nyxaroth, the Evernight Dragon: it has seen you |
| `nyxaroth_death` | 1 | 5.8 | Nyxaroth, the Evernight Dragon: it falls |
| `nyxaroth_hurt` | 2 | 2.2 | Nyxaroth, the Evernight Dragon: hurt |
| `nyxaroth_idle` | 2 | 5.0 | Nyxaroth, the Evernight Dragon: to itself |
| `nyxaroth_rage` | 1 | 8.3 | Nyxaroth, the Evernight Dragon: at half his health he changes |
| `old_bristleback_attack` | 3 | 0.8 | Old Bristleback: it strikes |
| `old_bristleback_call` | 2 | 3.9 | Old Bristleback: it has seen you |
| `old_bristleback_death` | 1 | 3.6 | Old Bristleback: it falls |
| `old_bristleback_hurt` | 2 | 0.8 | Old Bristleback: hurt |
| `old_bristleback_idle` | 2 | 3.9 | Old Bristleback: to itself |
| `old_bristleback_rage` | 1 | 6.0 | Old Bristleback: at half his health he changes |
| `pirate_cutthroat_attack` | 3 | 0.8 | Blackwake Cutthroat: it strikes |
| `pirate_cutthroat_call` | 3 | 1.8 | Blackwake Cutthroat: it has seen you |
| `pirate_cutthroat_death` | 2 | 1.7 | Blackwake Cutthroat: it falls |
| `pirate_cutthroat_hurt` | 3 | 0.5 | Blackwake Cutthroat: hurt |
| `pirate_cutthroat_idle` | 2 | 1.8 | Blackwake Cutthroat: to itself |
| `pirate_gunner_attack` | 3 | 0.8 | Blackwake Gunner: it strikes |
| `pirate_gunner_call` | 3 | 1.8 | Blackwake Gunner: it has seen you |
| `pirate_gunner_death` | 2 | 1.7 | Blackwake Gunner: it falls |
| `pirate_gunner_hurt` | 3 | 0.5 | Blackwake Gunner: hurt |
| `pirate_gunner_idle` | 2 | 1.8 | Blackwake Gunner: to itself |
| `queen_honeymaw_attack` | 3 | 0.7 | Queen Honeymaw: it strikes |
| `queen_honeymaw_call` | 2 | 2.3 | Queen Honeymaw: it has seen you |
| `queen_honeymaw_death` | 1 | 3.7 | Queen Honeymaw: it falls |
| `queen_honeymaw_hurt` | 2 | 0.6 | Queen Honeymaw: hurt |
| `queen_honeymaw_idle` | 2 | 2.3 | Queen Honeymaw: to itself |
| `queen_honeymaw_rage` | 1 | 4.1 | Queen Honeymaw: at half his health he changes |
| `sand_spirit_attack` | 3 | 0.5 | Sand Spirit: it strikes |
| `sand_spirit_call` | 3 | 2.5 | Sand Spirit: it has seen you |
| `sand_spirit_death` | 2 | 2.5 | Sand Spirit: it falls |
| `sand_spirit_hurt` | 3 | 0.3 | Sand Spirit: hurt |
| `sand_spirit_idle` | 2 | 2.5 | Sand Spirit: to itself |
| `scarab_attack` | 3 | 0.4 | Dune Scarab: it strikes |
| `scarab_call` | 3 | 0.9 | Dune Scarab: it has seen you |
| `scarab_death` | 2 | 1.0 | Dune Scarab: it falls |
| `scarab_hurt` | 3 | 0.3 | Dune Scarab: hurt |
| `scarab_idle` | 2 | 0.9 | Dune Scarab: to itself |
| `sea_serpent_attack` | 3 | 1.3 | Sea Serpent: it strikes |
| `sea_serpent_call` | 3 | 1.8 | Sea Serpent: it has seen you |
| `sea_serpent_death` | 2 | 2.9 | Sea Serpent: it falls |
| `sea_serpent_hurt` | 3 | 1.3 | Sea Serpent: hurt |
| `sea_serpent_idle` | 2 | 1.8 | Sea Serpent: to itself |
| `sekhar_attack` | 3 | 0.9 | Sekhar the Deathstalker: it strikes |
| `sekhar_call` | 2 | 3.5 | Sekhar the Deathstalker: it has seen you |
| `sekhar_death` | 1 | 4.2 | Sekhar the Deathstalker: it falls |
| `sekhar_hurt` | 2 | 0.8 | Sekhar the Deathstalker: hurt |
| `sekhar_idle` | 2 | 3.5 | Sekhar the Deathstalker: to itself |
| `sekhar_rage` | 1 | 5.7 | Sekhar the Deathstalker: at half his health he changes |
| `shadow_beast_attack` | 3 | 1.5 | Shadow Beast: it strikes |
| `shadow_beast_call` | 3 | 2.2 | Shadow Beast: it has seen you |
| `shadow_beast_death` | 2 | 2.4 | Shadow Beast: it falls |
| `shadow_beast_hurt` | 3 | 1.3 | Shadow Beast: hurt |
| `shadow_beast_idle` | 2 | 2.1 | Shadow Beast: to itself |
| `siren_attack` | 3 | 1.8 | Siren: it strikes |
| `siren_call` | 3 | 2.9 | Siren: it has seen you |
| `siren_death` | 2 | 2.6 | Siren: it falls |
| `siren_hurt` | 3 | 1.5 | Siren: hurt |
| `siren_idle` | 2 | 2.9 | Siren: to itself |
| `skarn_attack` | 3 | 1.2 | Skarn, the Crystal Colossus: it strikes |
| `skarn_call` | 2 | 4.0 | Skarn, the Crystal Colossus: it has seen you |
| `skarn_death` | 1 | 4.3 | Skarn, the Crystal Colossus: it falls |
| `skarn_hurt` | 2 | 0.9 | Skarn, the Crystal Colossus: hurt |
| `skarn_idle` | 2 | 4.1 | Skarn, the Crystal Colossus: to itself |
| `skarn_rage` | 1 | 6.2 | Skarn, the Crystal Colossus: at half his health he changes |
| `slime_hop` | 4 | 0.3 | A slime hops: off the ground, and a wet landing |
| `stone_golem_attack` | 3 | 0.6 | Stone Golem: it strikes |
| `stone_golem_call` | 3 | 1.4 | Stone Golem: it has seen you |
| `stone_golem_death` | 2 | 2.5 | Stone Golem: it falls |
| `stone_golem_hurt` | 3 | 0.5 | Stone Golem: hurt |
| `stone_golem_idle` | 2 | 0.4 | Stone Golem: to itself |
| `storm_harpy_attack` | 3 | 0.8 | Storm Harpy: it strikes |
| `storm_harpy_call` | 3 | 1.8 | Storm Harpy: it has seen you |
| `storm_harpy_death` | 2 | 1.7 | Storm Harpy: it falls |
| `storm_harpy_hurt` | 3 | 0.6 | Storm Harpy: hurt |
| `storm_harpy_idle` | 2 | 1.8 | Storm Harpy: to itself |
| `swamp_witch_attack` | 3 | 0.8 | Swamp Witch: it strikes |
| `swamp_witch_call` | 3 | 1.8 | Swamp Witch: it has seen you |
| `swamp_witch_death` | 2 | 1.7 | Swamp Witch: it falls |
| `swamp_witch_hurt` | 3 | 0.5 | Swamp Witch: hurt |
| `swamp_witch_idle` | 2 | 1.8 | Swamp Witch: to itself |
| `thalassor_attack` | 3 | 1.9 | Thalassor, the Leviathan: it strikes |
| `thalassor_call` | 2 | 5.3 | Thalassor, the Leviathan: it has seen you |
| `thalassor_death` | 1 | 7.5 | Thalassor, the Leviathan: it falls |
| `thalassor_hurt` | 2 | 1.2 | Thalassor, the Leviathan: hurt |
| `thalassor_idle` | 2 | 5.3 | Thalassor, the Leviathan: to itself |
| `thalassor_rage` | 1 | 7.0 | Thalassor, the Leviathan: at half his health he changes |
| `treant_attack` | 3 | 1.0 | Treant: it strikes |
| `treant_call` | 3 | 2.0 | Treant: it has seen you |
| `treant_death` | 2 | 2.8 | Treant: it falls |
| `treant_hurt` | 3 | 1.4 | Treant: hurt |
| `treant_idle` | 2 | 2.0 | Treant: to itself |
| `vexweave_attack` | 3 | 0.8 | Vexweave the Silkmother: it strikes |
| `vexweave_call` | 2 | 3.0 | Vexweave the Silkmother: it has seen you |
| `vexweave_death` | 1 | 3.9 | Vexweave the Silkmother: it falls |
| `vexweave_hurt` | 2 | 0.8 | Vexweave the Silkmother: hurt |
| `vexweave_idle` | 2 | 2.9 | Vexweave the Silkmother: to itself |
| `vexweave_rage` | 1 | 3.9 | Vexweave the Silkmother: at half his health he changes |
| `vyrathax_attack` | 3 | 1.1 | Vyrathax the Stormwing: it strikes |
| `vyrathax_call` | 2 | 4.3 | Vyrathax the Stormwing: it has seen you |
| `vyrathax_death` | 1 | 5.5 | Vyrathax the Stormwing: it falls |
| `vyrathax_hurt` | 2 | 0.9 | Vyrathax the Stormwing: hurt |
| `vyrathax_idle` | 2 | 4.4 | Vyrathax the Stormwing: to itself |
| `vyrathax_rage` | 1 | 6.5 | Vyrathax the Stormwing: at half his health he changes |
| `water_elemental_attack` | 3 | 1.0 | Tide Elemental: it strikes |
| `water_elemental_call` | 3 | 1.4 | Tide Elemental: it has seen you |
| `water_elemental_death` | 2 | 1.9 | Tide Elemental: it falls |
| `water_elemental_hurt` | 3 | 0.7 | Tide Elemental: hurt |
| `water_elemental_idle` | 2 | 1.4 | Tide Elemental: to itself |
| `wild_boar_attack` | 3 | 0.6 | Wild Boar: it strikes |
| `wild_boar_call` | 3 | 1.3 | Wild Boar: it has seen you |
| `wild_boar_death` | 2 | 1.5 | Wild Boar: it falls |
| `wild_boar_hurt` | 3 | 0.5 | Wild Boar: hurt |
| `wild_boar_idle` | 2 | 1.3 | Wild Boar: to itself |
| `yeti_attack` | 3 | 1.3 | Yeti: it strikes |
| `yeti_call` | 3 | 1.8 | Yeti: it has seen you |
| `yeti_death` | 2 | 2.7 | Yeti: it falls |
| `yeti_hurt` | 3 | 0.8 | Yeti: hurt |
| `yeti_idle` | 2 | 1.8 | Yeti: to itself |
| `young_wyvern_attack` | 3 | 1.1 | Young Wyvern: it strikes |
| `young_wyvern_call` | 3 | 1.8 | Young Wyvern: it has seen you |
| `young_wyvern_death` | 2 | 2.4 | Young Wyvern: it falls |
| `young_wyvern_hurt` | 3 | 0.7 | Young Wyvern: hurt |
| `young_wyvern_idle` | 2 | 1.8 | Young Wyvern: to itself |
| `zithrael_attack` | 3 | 1.9 | King Zithrael, the Evernight King: it strikes |
| `zithrael_call` | 2 | 4.7 | King Zithrael, the Evernight King: it has seen you |
| `zithrael_death` | 1 | 7.1 | King Zithrael, the Evernight King: it falls |
| `zithrael_hurt` | 2 | 1.8 | King Zithrael, the Evernight King: hurt |
| `zithrael_idle` | 2 | 5.2 | King Zithrael, the Evernight King: to itself |
| `zithrael_rage` | 1 | 4.0 | King Zithrael, the Evernight King: at half his health he changes |

| `specials.py` | Takes | Seconds | What it is |
| --- | --- | --- | --- |
| `ancient_dragon_dragon_breath` | 3 | 1.5 | Dragon breath |
| `ancient_dragon_dragon_breath_tell` | 2 | 1.2 | Dragon breath: it draws breath |
| `ancient_dragon_tail_sweep` | 3 | 1.0 | and sweeps |
| `ancient_dragon_tail_sweep_tell` | 2 | 1.0 | The tail coils |
| `ancient_dragon_wing_gust` | 3 | 1.8 | One great beat of the wings |
| `ancient_dragon_wing_gust_tell` | 2 | 1.9 | The wings open |
| `bandit_archer_arrow_rain` | 3 | 1.0 | Arrows come down |
| `bandit_archer_arrow_rain_tell` | 2 | 1.6 | Arrows go up |
| `bog_troll_sweep` | 3 | 1.2 | Sweep |
| `bog_troll_sweep_tell` | 2 | 1.3 | A long arm goes back |
| `bone_archer_volley` | 3 | 0.4 | Volley |
| `bone_archer_volley_tell` | 2 | 1.2 | Three arrows on the string |
| `corrupted_mage_away` | 2 | 0.7 | He is away |
| `corrupted_mage_away_in` | 2 | 0.6 | and there |
| `corrupted_mage_away_out` | 2 | 0.7 | He is away |
| `corrupted_mage_void_orbs` | 2 | 1.2 | Orbs of nothing drift off |
| `corrupted_mage_void_orbs_cast` | 2 | 1.8 | Books turn their leaves, orbs come |
| `crystal_death` | 2 | 1.7 | A great crystal breaks |
| `crystal_hurt` | 3 | 0.8 | A great crystal is struck |
| `dark_knight_three_swings` | 3 | 0.7 | One of three swings |
| `desert_bandit_sand` | 3 | 0.5 | Sand in the eyes |
| `desert_bandit_sand_tell` | 2 | 0.9 | He bends down |
| `drowned_dead_heave` | 3 | 0.9 | Heave |
| `egg_death` | 3 | 0.9 | An egg bursts |
| `egg_hurt` | 2 | 0.2 | An egg is struck |
| `enchanted_wolf_blink_behind_in` | 2 | 0.9 | behind you |
| `enchanted_wolf_blink_behind_out` | 2 | 0.9 | and it is gone |
| `enchanted_wolf_blink_behind_tell` | 2 | 1.3 | The runes in its fur light up |
| `fallen_guardian_sweeping_beam` | 2 | 2.3 | The beam sweeps, 2.2 s |
| `fallen_guardian_sweeping_beam_tell` | 2 | 1.3 | Its wings fill with light |
| `forest_sprite_pollen_burst` | 3 | 1.2 | Pollen Burst |
| `forest_sprite_pollen_burst_cast` | 2 | 2.0 | Pollen gathers |
| `frost_giant_cleave` | 3 | 1.1 | Cleave, and ice flies |
| `frost_giant_cleave_tell` | 2 | 1.5 | The great axe goes back |
| `frost_wraith_wail` | 3 | 2.5 | The wail |
| `frost_wraith_wail_cast` | 2 | 2.0 | She draws in the cold |
| `giant_bee_sting` | 3 | 0.4 | and darts |
| `giant_bee_sting_tell` | 2 | 1.0 | The bee draws back |
| `giant_leech_latch` | 3 | 1.0 | It sits fast and sucks |
| `giant_leech_latch_tell` | 2 | 0.9 | It rears up |
| `giant_scorpion_tail_strike` | 3 | 0.5 | and strikes |
| `giant_scorpion_tail_strike_tell` | 2 | 1.1 | The tail comes up |
| `giant_spider_web` | 3 | 0.7 | Web |
| `giant_spider_web_tell` | 2 | 1.0 | It lifts its belly |
| `goblin_hunter_aimed_shot` | 3 | 0.4 | The aimed shot |
| `goblin_hunter_aimed_shot_tell` | 2 | 1.6 | The bow creaks |
| `goblin_scavenger_stab` | 3 | 0.3 | Stab, stab |
| `goblin_slinger_bomb` | 3 | 0.8 | The bomb goes off |
| `goblin_slinger_bomb_tell` | 2 | 1.4 | The sling turns, a fuse burns |
| `harpy_swoop` | 3 | 0.7 | and stoops |
| `harpy_swoop_tell` | 2 | 1.1 | She climbs |
| `ice_elemental_ice_ring` | 3 | 1.2 | A ring of ice |
| `ice_elemental_ice_ring_tell` | 2 | 1.6 | Cold draws together |
| `ice_tomb_death` | 1 | 1.4 | The tomb breaks |
| `ice_tomb_hurt` | 3 | 0.7 | The tomb of ice is struck |
| `ice_wolf_frost_bite` | 3 | 0.8 | Frost bite |
| `ice_wolf_frost_bite_tell` | 2 | 1.1 | Its breath freezes |
| `kobold_candler_wax_fire` | 3 | 1.3 | Wax Fire |
| `kobold_candler_wax_fire_cast` | 2 | 2.0 | All candles flare |
| `kobold_digger_rubble` | 3 | 0.7 | Rubble |
| `kobold_digger_rubble_tell` | 2 | 1.0 | It digs in |
| `lizardman_shaman_healing_rain` | 2 | 2.2 | Healing rain |
| `lizardman_shaman_healing_rain_cast` | 2 | 2.2 | He calls the rain |
| `lizardman_warrior_spear_dash` | 3 | 0.5 | and runs |
| `lizardman_warrior_spear_dash_tell` | 2 | 0.9 | He sets the spear |
| `meadow_wolf_leap` | 3 | 0.4 | and leaps |
| `meadow_wolf_leap_land` | 2 | 0.3 | lands |
| `meadow_wolf_leap_tell` | 2 | 1.0 | The wolf crouches |
| `mob_arrow` | 4 | 0.1 | A bow is let go |
| `mob_shot` | 4 | 0.9 | A gun goes off |
| `mountain_troll_slam` | 3 | 1.0 | Slam |
| `mountain_troll_slam_tell` | 2 | 1.4 | Slam: up it goes |
| `mummy_drain` | 2 | 2.0 | Life is drawn off, 2 s |
| `mummy_drain_tell` | 2 | 1.9 | It reaches out |
| `mummy_priest_curse` | 3 | 0.7 | The curse sits |
| `mummy_priest_curse_cast` | 2 | 2.0 | He curses |
| `mummy_priest_mend` | 2 | 1.7 | Mended |
| `mummy_priest_mend_cast` | 2 | 2.0 | He mends another |
| `pirate_cutthroat_flurry` | 3 | 0.5 | Cut and cut again |
| `pirate_gunner_powder_keg` | 3 | 1.2 | The keg goes up |
| `pirate_gunner_powder_keg_tell` | 2 | 1.9 | A keg, a fuse |
| `rare_auntie_stew` | 3 | 2.4 | Stew |
| `rare_auntie_stew_tell` | 2 | 1.5 | Something is in the pot |
| `rare_auntie_sweep` | 3 | 1.2 | Sweep |
| `rare_auntie_sweep_tell` | 2 | 1.3 | A long arm goes back |
| `rare_dewdrop_hop` | 3 | 0.4 | and lands |
| `rare_dewdrop_hop_land` | 2 | 0.5 | and lands |
| `rare_dewdrop_hop_tell` | 2 | 0.8 | Dewdrop crouches to hop |
| `rare_khepri_roll` | 3 | 0.9 | and rolls |
| `rare_khepri_roll_tell` | 2 | 0.8 | It curls up |
| `rare_lodestone_lode` | 3 | 1.2 | The pull |
| `rare_lodestone_lode_tell` | 2 | 1.2 | It pulls at everything of iron |
| `rare_lodestone_stomp` | 3 | 1.0 | Stomp |
| `rare_lodestone_stomp_tell` | 2 | 1.4 | Lodestone lifts a foot |
| `rare_moonfang_blink_behind_in` | 2 | 0.8 | behind you |
| `rare_moonfang_blink_behind_out` | 2 | 0.9 | and it is gone |
| `rare_moonfang_blink_behind_tell` | 2 | 1.3 | The runes in its fur light up |
| `rare_moonfang_moonring` | 3 | 1.4 | A ring of moonlight |
| `rare_moonfang_moonring_tell` | 2 | 1.5 | It howls at the moon |
| `rare_nell_broadside` | 3 | 1.0 | Broadside |
| `rare_nell_broadside_tell` | 2 | 1.1 | Nell loads all of them |
| `rare_nell_powder_keg` | 3 | 1.2 | The keg goes up |
| `rare_nell_powder_keg_tell` | 2 | 1.9 | A keg, a fuse |
| `rare_palehound_fade` | 2 | 0.8 | and strikes from behind |
| `rare_palehound_fade_in` | 2 | 0.7 | behind you |
| `rare_palehound_fade_out` | 2 | 1.4 | and is gone |
| `rare_palehound_fade_tell` | 2 | 1.0 | It thins |
| `rare_palehound_howl` | 3 | 3.1 | The howl |
| `rare_palehound_howl_cast` | 2 | 2.0 | The hound lifts its head |
| `rare_snowmane_frost_bite` | 3 | 0.8 | Frost bite |
| `rare_snowmane_frost_bite_tell` | 2 | 1.2 | Its breath freezes |
| `rare_snowmane_leap` | 3 | 0.4 | and leaps |
| `rare_snowmane_leap_land` | 2 | 0.8 | lands in ice |
| `rare_snowmane_leap_tell` | 2 | 1.0 | Snowmane crouches |
| `sand_spirit_whirl` | 2 | 2.0 | A whirl walks off |
| `sand_spirit_whirl_cast` | 2 | 1.8 | The sand begins to turn |
| `sapling_death` | 2 | 1.4 | A sapling is felled |
| `scarab_roll` | 3 | 0.9 | and rolls |
| `scarab_roll_tell` | 2 | 0.8 | It curls up |
| `sea_serpent_water_jet` | 2 | 2.0 | A jet of water, 2 s |
| `sea_serpent_water_jet_tell` | 2 | 1.1 | Its throat swells |
| `shadow_beast_fade` | 2 | 0.8 | and strikes from behind |
| `shadow_beast_fade_in` | 2 | 0.7 | behind you |
| `shadow_beast_fade_out` | 2 | 1.4 | and is gone |
| `shadow_beast_fade_tell` | 2 | 1.0 | It thins |
| `siren_song` | 2 | 4.8 | The song that draws you, 3 s |
| `siren_song_tell` | 2 | 2.3 | She lifts her voice |
| `stone_golem_stomp` | 3 | 1.0 | Stomp |
| `stone_golem_stomp_tell` | 2 | 2.2 | Stone on stone, a foot is lifted |
| `storm_harpy_storm_mark` | 3 | 0.7 | and lightning strikes it |
| `storm_harpy_storm_mark_tell` | 2 | 0.8 | A mark hums at your feet |
| `swamp_witch_hex` | 3 | 0.8 | A frog |
| `swamp_witch_hex_cast` | 2 | 2.0 | Hex, hex |
| `swamp_witch_pool` | 3 | 2.0 | A pool of poison |
| `swamp_witch_pool_tell` | 2 | 1.4 | The ground bubbles |
| `treant_roots` | 3 | 2.5 | Roots burst up |
| `treant_roots_tell` | 2 | 1.4 | The ground stirs |
| `water_elemental_wave` | 3 | 1.3 | and rolls over you |
| `water_elemental_wave_tell` | 2 | 1.3 | It heaves itself up |
| `wild_boar_rush` | 3 | 0.7 | and comes |
| `wild_boar_rush_tell` | 2 | 1.0 | The boar paws the ground |
| `wing_flap` | 4 | 1.1 | One beat of great wings |
| `wing_flap_small` | 4 | 0.3 | One beat of a harpy's wings |
| `yeti_snowball` | 3 | 0.7 | and throws |
| `yeti_snowball_land` | 2 | 1.3 | It lands |
| `yeti_snowball_tell` | 2 | 1.5 | He rolls a great ball |
| `young_wyvern_breath` | 3 | 1.5 | Breath of fire |
| `young_wyvern_breath_tell` | 2 | 1.2 | Breath of fire: it draws breath |
