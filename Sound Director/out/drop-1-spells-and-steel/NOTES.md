# Drop 1: spells and steel

By Melvin, SD, 2026-12-30. **Nobody has heard any of this yet.** It is measured and compared with sounds Robin liked in the older games; the choices are mine.

**Hear it:** `magic.mp3` (67 s, in the order he learns them) and `steel.mp3` (53 s) in this folder; the `.txt` beside each says what comes when.
**The game's files:** all in `out/game/sounds/` with the whole `index.json` and `CREDITS.md`; `sh tools/take.sh` in the Game Developer folder takes them.

**Why it sounds so.** Fire breathes and cracks, frost rings like glass, thunder snaps and hums; steel is real recordings with the slap first and loudest. All tones lie in one family, D with the Zite's call D A E F#, so that spells on top of each other and on top of the music stay sweet.

**How the game uses it.** Names are the effects' ids. `_cast` gathers and holds (2 s or a little more; cut it when the cast is done or broken: `Snd.cut`). `_go` is the moment it leaves the hand, `_fly` loops with the bolt, `_hit` lands. `_loop` goes on while the thing stands.
`strike_flesh, _wood, _stone, _armour, _slime, _bone, _ghost` go by what the blade meets; `crit` goes on top of any of them. `swing_light`, `swing_heavy` go by the weapon.
Also: `frozen, shatter, static_charge, static_full, ward_hit, ward_break, cast_break, cast_fail, silenced, dazed, slowed, burn_tick, poison_tick, bleed_tick, heal, mana, proc_flaming, proc_frozen, proc_thundering`.

**Measured.** 48 kHz, one channel, under 60 KB each; blows are at their loudest within 25 ms. Loudness is levelled against the starter's own sword (`hit`): a common spell's blow the same, a great one 4 to 8 dB over it, a cast 7 to 9 under it.

**Not tested:** in the game, with many at once. **Open:** Robin's ear.


| `spells.py` | Takes | Seconds | What it is |
| --- | --- | --- | --- |
| `bleed_tick` | 3 | 0.3 | Bleeding: a small wet drop |
| `burn_tick` | 4 | 0.4 | Burning: a lick of flame, for each second of harm |
| `cast_break` | 3 | 0.4 | A cast is broken: it cracks and drops |
| `cast_fail` | 1 | 0.3 | The cast does not come: a puff |
| `dazed` | 2 | 0.8 | Dazed: a dull knock, and stars |
| `frozen` | 3 | 0.7 | Someone is frozen fast: ice closes |
| `heal` | 3 | 2.6 | Healed: warm, rising; harp and soft glass |
| `holy_hit` | 3 | 0.9 | A blow of light |
| `m_ball_lightning` | 2 | 0.8 | Ball Lightning is let go: it swells up humming |
| `m_ball_lightning_hit` | 4 | 0.4 | The ball strikes one near by |
| `m_ball_lightning_loop` | 1 loop | 3.0 | The ball drifts: a hum that turns and spits (loops) |
| `m_blink` | 3 | 1.0 | Blink: air folds shut and opens somewhere else |
| `m_blizzard_hit` | 5 | 0.7 | One spear of ice of the Blizzard lands |
| `m_blizzard_loop` | 1 loop | 7.1 | Blizzard: wind that howls high, ice falling without end (loops, 7 s) |
| `m_cataclysm_cast` | 1 | 2.6 | Cataclysm: fire, frost and thunder gather at once; holds 2.2 s |
| `m_cataclysm_loop` | 1 loop | 8.1 | The sky comes down: storm, fire and ice together (loops; the blows are m_meteor_hit, m_blizzard_hit, m_stormcaller_hit) |
| `m_chain_lightning_cast` | 2 | 2.0 | Chain Lightning gathers: a hum in two strings that beat, sparks running; holds 1.8 s |
| `m_chain_lightning_hit` | 5 | 0.9 | Chain Lightning strikes each: a harder crack than the bolt, and thunder under it |
| `m_cinderbrand` | 3 | 0.7 | Cinderbrand: a hot iron set down; hiss, then embers |
| `m_combustion` | 2 | 1.1 | Combustion: a fire crit takes the air with it |
| `m_crystal_tomb` | 1 | 3.0 | Crystal Tomb: he is shut in crystal; a great bell of glass that hangs |
| `m_crystal_tomb_end` | 1 | 1.4 | The crystal bursts open |
| `m_crystal_tomb_loop` | 1 loop | 4.2 | Inside the crystal: a held ring (loops) |
| `m_discharge` | 3 | 0.8 | Discharge: all charges let go at once, round about |
| `m_fireball_cast` | 2 | 2.4 | Fireball gathers: fire is drawn into the hands, breathes faster and brighter; holds 2.2 s |
| `m_fireball_fly` | 2 loop | 1.5 | Fireball on its way: a rushing flame (loops) |
| `m_fireball_go` | 3 | 0.5 | Fireball leaves the hand: a whoof |
| `m_fireball_hit` | 5 | 0.8 | Fireball strikes: a thump of hot air, a slap, flames rolling away |
| `m_frost_ring` | 3 | 1.6 | Frost Ring: the ground freezes outwards; a deep crack, then ice running off |
| `m_frost_ward` | 2 | 1.6 | Frost Ward: a shield of ice closes round him, piece by piece |
| `m_frostbolt_cast` | 2 | 2.3 | Frostbolt gathers: frost creeps over glass, small bells close in; holds 2 s |
| `m_frostbolt_fly` | 2 loop | 1.2 | Frostbolt on its way: cold air and a thin ring (loops) |
| `m_frostbolt_go` | 3 | 0.4 | Frostbolt leaves the hand: a whip of cold air |
| `m_frostbolt_hit` | 5 | 0.8 | Frostbolt strikes: ice cracks, thick glass rings, splinters fall |
| `m_glacier_orb` | 2 | 1.2 | Glacier Orb is let go: a ball of ice grinds off |
| `m_glacier_orb_hit` | 2 | 1.7 | The orb bursts |
| `m_glacier_orb_loop` | 1 loop | 3.6 | The orb rolls: ice over stone, cold air, glass (loops) |
| `m_glacier_orb_shard` | 4 | 0.2 | The orb throws a shard: a thin whistle of ice |
| `m_hush` | 2 | 0.6 | Hush: a word is taken out of the air; everything is drawn in and shut |
| `m_ice_lance` | 3 | 0.8 | Ice Lance: one long splinter through and through |
| `m_kindled_mind` | 1 | 2.6 | Kindled Mind: a warm light opens behind the brow; harp and a breath of fire |
| `m_meteor_cast` | 1 | 1.8 | Meteor is called: the sky answers from far off; holds 1.7 s |
| `m_meteor_fall` | 1 | 1.1 | The rock comes down, 1 s: a roar that falls towards you |
| `m_meteor_hit` | 3 | 2.3 | Meteor lands: the greatest blow of fire; ground, stone and flame |
| `m_meteor_loop` | 1 loop | 6.0 | The burning crater (loops) |
| `m_overload` | 2 | 0.9 | Overload: the charges run through him; a double stroke |
| `m_phoenix` | 1 | 2.7 | Phoenix: a bird of fire opens its wings; its cry is the call, on horns of glass |
| `m_phoenix_attack` | 3 | 0.6 | The phoenix strikes: a wing of flame |
| `m_phoenix_cast` | 1 | 2.1 | Phoenix is called: wings of flame beat faster; holds 1.7 s |
| `m_phoenix_end` | 1 | 2.6 | The bird goes out, or gives its life for his: embers rise, and the call |
| `m_stormcaller` | 1 | 3.2 | Stormcaller: he calls the storm down; a great stroke, thunder rolls off |
| `m_stormcaller_hit` | 4 | 0.8 | The storm strikes one |
| `m_stormcaller_loop` | 1 loop | 7.1 | The storm over him: wind, hum, far thunder (loops) |
| `m_thunderbolt_cast` | 2 | 2.2 | Thunderbolt gathers: a hum that climbs, sparks that gather; holds 2 s |
| `m_thunderbolt_go` | 3 | 0.4 | Thunderbolt leaves the hand: a snap and a rip through the air |
| `m_thunderbolt_hit` | 5 | 0.6 | Thunderbolt strikes: the crack, the torn tone that falls, a hum left in the air |
| `m_thunderbolt_jump` | 3 | 0.4 | A crit leaps on to the next one: a short bright arc |
| `m_time_warp` | 1 | 2.1 | Time Warp: a clock runs fast, the air bends upward, then all is quicker |
| `m_wand` | 4 | 0.3 | Spark: the small bolt that goes by itself; a flick and two small glasses |
| `m_wand_hit` | 4 | 0.3 | Spark strikes: a small bright tick with a soft body |
| `m_wellspring_end` | 1 | 2.5 | The well is full: the call, rising |
| `m_wellspring_loop` | 1 loop | 6.0 | Wellspring: water of light rises; bowls, harp far off, a brook (loops) |
| `m_wildfire` | 3 | 1.2 | Wildfire: a burst, and the flames run off to all sides |
| `mana` | 2 | 1.3 | Mana comes back: a drop and its rings |
| `nature_cast` | 2 | 2.1 | A spell of leaf and root gathers; holds 2 s |
| `nature_hit` | 4 | 0.6 | A blow of leaf and pollen |
| `poison_tick` | 3 | 0.4 | Poison: a small seethe |
| `proc_flaming` | 3 | 0.5 | Flaming, on the weapon: a gust of fire with the blow |
| `proc_frozen` | 3 | 0.6 | Frozen, on the weapon |
| `proc_thundering` | 3 | 0.4 | Thundering, on the weapon |
| `shadow_cast` | 2 | 2.1 | Shadow gathers: whispers drawn inwards; holds 2 s |
| `shadow_go` | 2 | 0.4 | A bolt of shadow leaves |
| `shadow_hit` | 4 | 0.6 | A blow of shadow: the light goes out of the air |
| `shatter` | 4 | 1.2 | The ice round someone breaks |
| `silenced` | 1 | 0.5 | Silenced: the voice shuts |
| `slowed` | 2 | 0.6 | Slowed: steps that sink |
| `static_charge` | 3 | 0.4 | A Static Charge comes: a small tick of power that stays |
| `static_full` | 1 | 1.1 | Five Static Charges: the hum is full, let them go |
| `ward_break` | 2 | 1.4 | The ward is broken through |
| `ward_hit` | 3 | 0.4 | The ward takes a blow: thick ice, unbroken |
| `water_hit` | 4 | 0.9 | A blow of water |

| `steel.py` | Takes | Seconds | What it is |
| --- | --- | --- | --- |
| `arrow_hit` | 4 | 0.3 | An arrow sits |
| `arrow_shot` | 3 | 0.3 | A bow is let go |
| `crit` | 4 | 0.4 | A great blow: goes on top of the strike; a deep punch, a bright edge |
| `dodge` | 3 | 0.4 | Out of the way: cloth and a foot |
| `hero_f_attack` | 5 | 0.4 | The hero puts her back into it, a woman |
| `hero_f_cry` | 2 | 1.8 | A battle cry, a woman (for War Cry: lay it on w_war_cry) |
| `hero_f_death` | 2 | 1.5 | The hero falls, a woman |
| `hero_f_hurt` | 4 | 0.4 | The hero is hurt, a woman: short, no words |
| `hero_f_jump` | 3 | 0.3 | Up she goes, a woman |
| `hero_m_attack` | 5 | 0.5 | The hero puts his back into it, a man |
| `hero_m_cry` | 2 | 1.6 | A battle cry, a man |
| `hero_m_death` | 2 | 1.5 | The hero falls, a man |
| `hero_m_hurt` | 4 | 0.3 | The hero is hurt, a man: short, no words |
| `hero_m_jump` | 3 | 0.3 | Up he goes, a man |
| `miss` | 3 | 0.3 | It goes past |
| `parry_ring` | 3 | 0.7 | Turned aside: blade on blade, a ring |
| `rage_full` | 1 | 1.2 | Rage is full |
| `shield_block` | 4 | 0.3 | The shield takes it: wood, iron rim, weight in the arm |
| `strike_armour` | 5 | 0.3 | Steel meets plate: a hard clank with weight behind |
| `strike_bone` | 4 | 0.4 | Steel meets bone: dry, cracking |
| `strike_flesh` | 6 | 0.2 | Steel meets hide or skin: slap, weight, a little wet |
| `strike_flesh_heavy` | 4 | 0.3 | The same, from two hands |
| `strike_ghost` | 4 | 0.6 | Steel meets what is hardly there: a breath, a glass, cold |
| `strike_slime` | 5 | 0.3 | Steel meets slime: a slap on jelly, and it wobbles |
| `strike_stone` | 4 | 0.3 | Steel meets stone: golems, crystal; a hard tick, grit and a ring |
| `strike_wood` | 4 | 0.2 | Steel meets wood: treants, shields of bark, chests |
| `swing_heavy` | 5 | 0.6 | Two hands: a slower, lower swing that rises to the blow |
| `swing_light` | 5 | 0.3 | A light blade through the air (dagger, wand, sword in one hand) |
| `w_aegis` | 1 | 2.8 | Aegis: a shield of old light stands before him |
| `w_ancestors` | 1 | 4.1 | Call of Ancestors: a horn from the other side; three answer |
| `w_ancestors_hit` | 3 | 0.9 | A ghost warrior's blow |
| `w_armorbreaker` | 3 | 0.5 | Armorbreaker: plates give way |
| `w_attack` | 5 | 0.5 | Attack: his ordinary swing (swing_light and swing_heavy go by the weapon) |
| `w_attack_hit` | 5 | 0.3 | and it lands (strike_* go by what it meets) |
| `w_blood_frenzy` | 2 | 0.8 | Blood Frenzy: his blood is up; two quick heartbeats, a breath |
| `w_charge` | 2 | 0.8 | Charge: he starts like a bull; feet, iron, wind |
| `w_charge_hit` | 3 | 0.4 | He comes in with the shoulder: dazed |
| `w_crushing_blow` | 3 | 0.4 | Crushing Blow: more weight than a swing, iron in it |
| `w_cyclone` | 3 | 0.7 | Cyclone Slash: once round, a great ring of steel |
| `w_cyclone_hit` | 4 | 0.3 | The ring meets them |
| `w_earthshaker` | 3 | 1.5 | Earthshaker: he stamps and the ground answers |
| `w_faultline` | 2 | 2.1 | Faultline: the ground tears open ahead, 18 m, block by block |
| `w_hamstring` | 3 | 0.4 | Hamstring: a low quick cut, a string that goes |
| `w_headsman` | 2 | 1.2 | Headsman's Due: the end; a heavy cut and a low bell |
| `w_iron_skin` | 1 | 1.8 | Iron Skin: plates of iron shut round him |
| `w_mortal_wound` | 2 | 0.8 | Mortal Wound: deep; nothing heals it for a while |
| `w_open_wounds` | 3 | 0.5 | Open Wounds: a long cut, wet |
| `w_pommel` | 3 | 0.2 | Pommel Strike: iron knob on a head, short |
| `w_second_wind` | 1 | 2.7 | Second Wind: a deep breath, a slow drum, warmth |
| `w_shield_slam` | 3 | 0.3 | Shield Slam: the whole board in his face |
| `w_skyfall` | 1 | 0.8 | Skyfall Leap: off the ground, wind in the cloak |
| `w_skyfall_hit` | 2 | 1.8 | He comes down on all of them |
| `w_steelstorm` | 1 | 1.9 | The storm begins: horn, first great swing |
| `w_steelstorm_loop` | 1 loop | 3.6 | Storm of Steel: he whirls, 5 s; four blades a turn (loops, one turn is 0.45 s) |
| `w_titan` | 1 | 3.7 | Titan's Wrath: he grows huge; drums, horns, a roar |
| `w_titan_end` | 1 | 1.1 | He is himself again |
| `w_titan_wave` | 3 | 0.6 | Each of the giant's swings sends out a wave |
| `w_unbroken` | 1 | 3.3 | Unbroken: the blow that should have killed; one heartbeat, then the horn |
| `w_war_cry` | 2 | 2.4 | War Cry: horn and drum, and his voice in it |
| `w_worldbreaker_cast` | 1 | 2.2 | Worldbreaker is called: light gathers above, choir of horns, 1.3 s |
| `w_worldbreaker_hit` | 1 | 4.2 | A blade of light as large as a tower comes down: the greatest blow in the game |
