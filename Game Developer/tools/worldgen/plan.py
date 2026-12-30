"""The land as it was thought out: where things lie and how high. x east, z south, metres; sea level 0. Owner: Ross.
The places themselves (hubs, areas, lairs, which hubs a road joins) come from game/data/zones.json. Here is what the land makes of them. Change a number, run bake.py, look at out/."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", "..", "game"))
LAND = os.path.join(GAME, "world", "land")
DATA = json.load(open(os.path.join(GAME, "data", "zones.json"), encoding="utf-8"))
ZONES = [z["id"] for z in DATA["zones"]]
ZI = {z: i for i, z in enumerate(ZONES)}
HUBS = {h["id"]: h for h in DATA["hubs"]}
AREAS = {a["id"]: a for a in DATA["areas"] if a.get("mobs") or "boss" in a}      # a place to look at and nothing more (the Dawn Stair) makes its own ground: stair.py
LAIRS = [a["id"] for a in DATA["areas"] if "boss" in a]
FIELDS = [a["id"] for a in DATA["areas"] if "boss" not in a]
PLACE = {**HUBS, **AREAS}

LAKE = 40.0             # the round lake's face

# how high each place lies
HIGH = {
    "hearthglade": 17, "millbrook": 26, "lanternroot": 38, "anvilrest": 96, "aurenhal": 44, "saffra": 30, "stiltmere": 1.6, "emberhall": 122, "gullsrest": 3.6, "lastlight": 62,
    "dewdrop_glade": 20, "bramble_run": 19, "humming_meadow": 23, "windmill_fields": 27, "goblin_tors": 34, "bristle_hollow": 26, "gloop_grotto": 27, "bristle_den": 31, "honeycomb_cliffs": 41,
    "gleamcap_path": 34, "hunters_rise": 50, "silkwood": 40, "moonpool": 33, "elder_grove": 50, "fairy_ruins": 56, "silk_cathedral": 36, "hollow_heart": 66,
    "copperdig": 82, "feather_crags": 128, "trollbridge": 138, "crystal_hollow": 104, "wyvern_roost": 172, "gorroks_throne": 178, "colossus_vault": 122, "stormnest": 214,
    "scarab_dunes": 36, "caravan_wreck": 40, "whispering_waste": 30, "stinger_canyon": 26, "necropolis": 47, "deathstalker_pit": 13, "buried_palace": 38,
    "leech_shallows": 1.0, "scaleback_huts": 1.4, "sunken_graves": 1.6, "bogtroll_mounds": 2.4, "witchlight_fen": 1.6, "murkroots_hut": 2.0, "drowned_shrine": 1.6,
    "howling_firs": 104, "yeti_terraces": 148, "mirror_lake": 126, "giants_steading": 150, "castle_rime": 170, "hrimgars_hall": 180, "rime_throne": 218,
    "wreckers_beach": 6, "screaming_cliffs": 44, "tidepools": 1.8, "siren_skerries": 1.8, "blackwake_cove": 3.0, "serpent_sound": 1.8, "the_black_wake": 2.0, "leviathans_maw": 4.0,
    "ashen_march": 66, "fallen_abbey": 62, "knights_field": 76, "shattered_gardens": 70, "dragon_graves": 92, "evernight_castle": 112, "hollow_observatory": 92, "nyx_eyrie": 140, "throne_of_night": 134,
}

# Roads between hubs: the points between their ends. `b`: a bridge begins and ends about here (metres along are found from the water)
ROADS = {
    ("hearthglade", "millbrook"): [(-48, 1228), (-78, 1150), (-98, 1070), (-88, 990), (-28, 930), (36, 908)],
    ("millbrook", "aurenhal"): [(62, 850), (56, 800), (74, 735), (40, 645), (-22, 560), (-16, 470), (12, 400), (0, 335), (0, 262), (0, 205)],
    ("millbrook", "lanternroot"): [(10, 884), (-65, 862), (-155, 852), (-260, 842), (-360, 852), (-460, 880), (-560, 872), (-680, 888), (-765, 908)],
    ("lanternroot", "anvilrest"): [(-846, 830), (-884, 750), (-862, 660), (-818, 580), (-850, 485), (-928, 410), (-918, 325), (-938, 230), (-922, 130), (-898, 55)],
    ("anvilrest", "aurenhal"): [(-785, -18), (-705, 18), (-625, 2), (-545, -40), (-470, -18), (-400, 14), (-335, 0), (-262, 0), (-205, 0)],
    ("aurenhal", "saffra"): [(205, 0), (262, 0), (335, 0), (410, -20), (490, 14), (565, -10), (645, -32), (740, -26), (830, 0)],
    ("saffra", "stiltmere"): [(914, 110), (904, 220), (880, 330), (918, 430), (900, 540), (862, 640), (898, 740), (888, 845)],
    ("stiltmere", "millbrook"): [(792, 990), (695, 1008), (600, 1002), (505, 1002), (420, 1004), (330, 988), (255, 958), (206, 918), (165, 906), (125, 900)],
    ("anvilrest", "emberhall"): [(-846, -90), (-828, -170), (-798, -260), (-828, -350), (-800, -450), (-760, -540), (-798, -630), (-832, -725)],
    ("aurenhal", "lastlight"): [(0, -205), (0, -262), (0, -335), (-22, -410), (28, -485), (20, -560)],
    ("saffra", "gullsrest"): [(945, -30), (992, -80), (1008, -160), (1000, -260), (958, -360), (902, -450), (918, -550), (882, -650), (846, -750)],
    ("emberhall", "lastlight"): [(-792, -770), (-735, -722), (-640, -706), (-540, -690), (-440, -662), (-330, -640), (-190, -642), (-92, -656)],
    ("lastlight", "gullsrest"): [(92, -664), (190, -672), (300, -682), (420, -712), (520, -722), (620, -722), (720, -730), (800, -772)],
}

# Trails: from a road or a place into each area and up to each lair. A name stands for that place's middle. (id, half width, points); a third number is a height that is wished for
TRAILS = [
    ("dewdrop", 3.0, ["hearthglade", (-120, 1284), "dewdrop_glade"]),
    ("bramble", 3.0, ["hearthglade", (20, 1294), "bramble_run"]),
    ("windmill", 3.0, [(-94, 1062), (-20, 1050), "windmill_fields", (150, 1072), "humming_meadow"]),
    ("bramble_up", 2.5, ["bramble_run", (165, 1200), "humming_meadow"]),
    ("tors", 3.0, [(-92, 1010), (-160, 1015), "goblin_tors"]),
    ("tors_dew", 2.5, ["goblin_tors", (-255, 1140), (-239, 1190), (-213, 1205), (-200, 1226), (-197, 1247), "dewdrop_glade"]),
    ("gloop", 3.5, ["dewdrop_glade", (-262, 1262), (-318, 1246), (-352, 1212), "gloop_grotto"]),
    ("bristle", 3.0, [(330, 988), "bristle_hollow", (388, 902), (418, 884), "bristle_den"]),
    ("honey", 3.0, ["humming_meadow", (318, 1150), (336, 1196), (318, 1238), (352, 1262), (392, 1246), "honeycomb_cliffs"]),

    ("gleam", 3.0, [(-600, 876), (-606, 940), "gleamcap_path", (-660, 1090), (-715, 1140), "hunters_rise"]),
    ("hunter_lantern", 3.0, ["hunters_rise", (-800, 1090), (-836, 1000), "lanternroot"]),
    ("silk", 3.0, ["hunters_rise", (-860, 1215), (-950, 1190), "silkwood"]),
    ("moonpool", 3.0, ["lanternroot", (-900, 925), (-950, 960), (-985, 1005), (-1050, 1000), (-1085, 950), (-1130, 940), (-1190, 950), "elder_grove"]),
    ("pool_silk", 2.5, [(-1015, 1008), (-1040, 1080), "silkwood"]),
    ("fairy", 3.0, [(-882, 750), (-950, 738), (-1010, 716), "fairy_ruins", (-1140, 790), (-1180, 860), "elder_grove"]),
    ("cathedral", 3.5, ["silkwood", (-1120, 1262), (-1178, 1262), (-1205, 1310), "silk_cathedral"]),
    ("heart", 3.5, ["elder_grove", (-1318, 905), (-1330, 845), (-1378, 832), "hollow_heart"]),

    ("copper", 3.5, [(-925, 150), (-850, 176), "copperdig", (-730, 96), (-700, 22)]),
    ("feather", 3.5, [(-920, 322), (-985, 304), (-1040, 272), "feather_crags"]),
    ("troll", 4.0, [(-900, 62), (-965, 82), (-1040, 48), (-1110, 70), "trollbridge"]),
    ("feather_troll", 3.0, ["feather_crags", (-1172, 205), (-1204, 152), (-1194, 113), (-1166, 63)]),
    ("crystal", 4.0, [(-832, -160), (-900, -150), "crystal_hollow"]),
    ("roost", 4.0, ["trollbridge", (-1228, 0), (-1210, -60), (-1250, -100), "wyvern_roost"]),
    ("crystal_roost", 3.0, ["crystal_hollow", (-1080, -160), (-1118, -118), (-1168, -96), (-1212, -130), "wyvern_roost"]),
    ("gorrok", 4.0, ["trollbridge", (-1262, 100), (-1318, 96), (-1350, 140), "gorroks_throne"]),
    ("troll_south", 3.0, [(-1164, 140), (-1215, 122), (-1262, 100)]),
    ("vault", 4.0, ["crystal_hollow", (-1010, -262), (-1050, -300), "colossus_vault"]),
    ("stormnest", 3.5, ["wyvern_roost", (-1352, -118), (-1412, -128), (-1420, -180), (-1390, -222), "stormnest"]),

    ("scarab", 3.5, [(690, -30), (704, 40), "scarab_dunes"]),
    ("caravan", 3.5, [(830, 0), (838, -80), "caravan_wreck"]),
    ("whisper", 3.5, [(912, 118), (990, 170), "whispering_waste", (1190, 150), (1235, 95), "stinger_canyon"]),
    ("tombs", 4.0, [(1006, -150), (1080, -190), "necropolis"]),
    ("canyon_tombs", 3.5, ["stinger_canyon", (1300, -20), (1262, -80), "necropolis"]),
    ("canyon_a", 4.0, ["stinger_canyon", (1262, 34), (1226, -14), (1262, -80)]),
    ("canyon_b", 4.0, [(1366, 82), (1398, 26), (1366, -30), (1300, -20)]),
    ("pit", 4.0, ["stinger_canyon", (1366, 82), (1398, 118), (1390, 160), "deathstalker_pit"]),
    ("palace", 4.0, ["necropolis", (1258, -262), (1310, -250), "buried_palace"]),

    ("leech", 3.0, [(700, 1008), (668, 950), "leech_shallows"]),
    ("scale", 3.0, [(800, 986), (836, 1060), "scaleback_huts", (900, 1190), (985, 1186), "bogtroll_mounds"]),
    ("graves", 3.0, ["stiltmere", (950, 918), (1020, 926), "sunken_graves", (1200, 940), (1246, 1000), "witchlight_fen"]),
    ("bog_witch", 3.0, ["bogtroll_mounds", (1150, 1140), (1240, 1110), "witchlight_fen"]),
    ("murk", 3.0, ["witchlight_fen", (1372, 1000), (1376, 940), "murkroots_hut"]),
    ("shrine", 3.5, ["bogtroll_mounds", (1130, 1290), (1196, 1330), (1262, 1312), "drowned_shrine"]),

    ("howl", 3.5, [(-760, -745), (-712, -800), "howling_firs"]),
    ("yeti", 3.5, ["emberhall", (-852, -920), (-818, -985), (-880, -1030), "yeti_terraces"]),
    ("mirror", 3.5, ["emberhall", (-930, -856), (-985, -905, 126.6), (-1060, -966, 126.6), (-1130, -958, 126.6), (-1196, -900, 128), "giants_steading"]),
    ("rime", 4.0, [(-1100, -964), (-1098, -1030), (-1150, -1080), "castle_rime"]),
    ("yeti_rime", 3.5, ["yeti_terraces", (-935, -1140), (-1000, -1120), (-1070, -1170), "castle_rime"]),
    ("hrim", 4.0, ["giants_steading", (-1340, -770), (-1384, -806), (-1376, -856), "hrimgars_hall"]),
    ("throne_ice", 4.0, ["castle_rime", (-1230, -1262), (-1290, -1262), (-1300, -1320), "rime_throne"]),

    ("wreck", 3.5, [(640, -722), (628, -790), "wreckers_beach"]),
    ("scream", 3.5, ["gullsrest", (808, -905), (770, -960), (800, -1020), "screaming_cliffs"]),
    ("tide", 3.5, ["gullsrest", (874, -770), (912, -742), (968, -734), (1034, -768), "tidepools", (1180, -810), (1240, -790), "serpent_sound"]),
    ("skerry", 5.0, ["tidepools", (1150, -950), (1196, -1020), "siren_skerries"]),
    ("cove", 4.5, ["screaming_cliffs", (802, -1146, 39), (846, -1190, 30), (902, -1188, 19), (944, -1158, 8.5), (984, -1172, 1.8), "blackwake_cove"]),
    ("skerry_cove", 4.5, ["siren_skerries", (1210, -1120), (1160, -1140), "blackwake_cove"]),
    ("black_wake", 4.5, ["blackwake_cove", (1140, -1262), (1150, -1320), "the_black_wake"]),
    ("maw", 4.5, ["serpent_sound", (1408, -860), (1410, -915), "leviathans_maw"]),

    ("ashen", 3.5, [(-190, -642), (-198, -710), "ashen_march", (-150, -880), (-172, -950), "knights_field"]),
    ("abbey", 3.5, [(196, -672), (180, -740), "fallen_abbey", (232, -910), (196, -990), "shattered_gardens"]),
    ("graves_night", 3.5, ["knights_field", (-222, -1080), (-262, -1150), "dragon_graves"]),
    ("castle_w", 4.0, ["knights_field", (-84, -1090), (-46, -1140), (0, -1168), "evernight_castle"]),
    ("castle_e", 4.0, ["shattered_gardens", (120, -1122), (56, -1140), (0, -1168)]),
    ("observatory", 3.5, ["shattered_gardens", (270, -1140), (318, -1170), (328, -1222), "hollow_observatory"]),
    ("eyrie", 3.5, ["dragon_graves", (-392, -1258), (-452, -1262), (-496, -1304), (-490, -1362), "nyx_eyrie"]),
    ("throne", 4.0, ["evernight_castle", (62, -1318), (84, -1366), (50, -1408), "throne_of_night"]),
]

# Rivers: (x, z, half width) and the water's height at the points that carry a fourth number; between them it falls evenly. Never uphill.
RIVERS = [
    ("sun_river", 1.6, [(-520, 560, 3, 62), (-470, 640, 3.5), (-420, 700, 4.5, 41), (-310, 768, 6), (-190, 792, 7, 29.5), (-80, 782, 7.5), (20, 806, 8), (100, 822, 8, 24.6), (158, 866, 8), (182, 930, 8.5), (212, 990, 8.5, 21.5), (296, 1034, 9), (392, 1052, 9.5, 17), (480, 1112, 10), (532, 1210, 11, 9), (516, 1310, 12), (548, 1400, 15, 1.4), (560, 1480, 22, 0.0), (565, 1530, 30, 0.0)]),
    ("lake_brook", 0.8, [(96, 300, 5, 40), (128, 372, 4.5, 39.6), (150, 440, 4, 38), (118, 520, 4, 36), (152, 610, 4.5, 33), (134, 700, 5, 29), (112, 765, 5.5, 26.2), (104, 818, 6, 24.7)]),
    ("camp_brook", 0.55, [(-222, 1236, 2.0, 20.4), (-168, 1318, 2.0, 17.6), (-118, 1338, 2.2, 15.6), (-84, 1386, 2.4, 11), (-66, 1440, 3, 4), (-62, 1486, 5, 0.0), (-60, 1520, 8, 0.0)]),
    ("troll_water", 1.0, [(-1352, 6, 2.0, 137), (-1294, 18, 2.6, 130), (-1245, 52, 3, 121), (-1180, 88, 4, 112), (-1112, 124, 4.5, 104), (-1048, 118, 4.5, 98), (-985, 160, 4.5, 90), (-900, 270, 5, 84), (-862, 362, 5, 76), (-792, 442, 5, 68), (-706, 520, 4, 64), (-610, 548, 3.5, 63), (-520, 560, 3, 62)]),
    ("moon_brook", 0.7, [(-1300, 1010, 2.0, 47), (-1230, 1040, 2.4, 43), (-1160, 1046, 2.6, 38), (-1100, 1022, 2.8), (-1062, 976, 3, 31.6), (-1020, 944, 4, 31.2)]),
    ("moon_out", 0.8, [(-1010, 940, 4, 31.2), (-960, 1040, 3.2, 30.8), (-900, 1110, 3, 30), (-890, 1240, 3, 26), (-930, 1340, 3.4, 18), (-905, 1430, 4.5, 5), (-900, 1500, 9, 0.0)]),
    ("night_water", 1.0, [(-250, -860, 2.5, 60), (-292, -760, 3, 57), (-262, -700, 3.4, 55), (-272, -600, 3.6, 50), (-236, -480, 4, 46), (-190, -390, 4.5, 42), (-150, -300, 5, 40)]),
]

# Still water: x, z, r, face, how deep, how ragged
LAKES = [
    ("oasis", 936, 62, 34, 28.2, 2.6, 0.22), ("oasis_b", 882, 98, 15, 28.2, 1.6, 0.25),
    ("moonpool", -1010, 935, 36, 31.2, 3.0, 0.2), ("pool_a", -700, 1050, 13, 32.6, 1.4, 0.3), ("pool_b", -1120, 1130, 15, 38.2, 1.6, 0.3), ("pool_c", -1200, 1000, 12, 46.5, 1.4, 0.3), ("pool_d", -1030, 665, 12, 54.0, 1.4, 0.3), ("pool_e", -960, 830, 12, 36.5, 1.3, 0.3),
    ("pool_f", -560, 960, 10, 32.2, 1.2, 0.3), ("pool_g", -1330, 1010, 13, 51.5, 1.4, 0.3), ("pool_h", -720, 760, 14, 42.0, 1.6, 0.3), ("pool_i", -1010, 1290, 12, 37.6, 1.3, 0.3),
    ("dew", -222, 1228, 14, 20.4, 1.3, 0.25), ("gloop", -425, 1174, 9, 26.4, 0.9, 0.3), ("mill", 250, 890, 13, 25.0, 1.4, 0.3), ("tarn_a", -700, -330, 26, 118, 3, 0.25), ("tarn_b", -930, -560, 24, 134, 3, 0.25), ("tarn_night", 92, -930, 22, 60.0, 2.2, 0.3), ("garden_pool", 236, -1106, 14, 69.0, 1.2, 0.2),
]

# The land against the sea, from the north coast round the east to the south-west. Mountains everywhere else.
COAST = [(-1800, -1800), (452, -1800), (456, -1500), (474, -1400), (452, -1310), (456, -1220), (492, -1130), (512, -1040), (556, -975), (610, -950), (672, -950), (728, -972), (742, -1040), (724, -1110), (738, -1186), (792, -1226), (862, -1222), (932, -1186), (956, -1110),
         (940, -1030), (914, -962), (890, -912), (886, -870), (888, -822), (904, -784), (944, -768), (990, -786), (1008, -840), (998, -902), (1008, -962), (1030, -1004), (1094, -1012), (1176, -984), (1214, -916), (1262, -902), (1330, -932), (1416, -916), (1474, -850), (1478, -760), (1444, -690), (1396, -610), (1424, -530), (1474, -440), (1492, -340),
         (1506, -200), (1494, -60), (1502, 60), (1514, 190), (1496, 300), (1446, 420), (1424, 520), (1456, 620), (1490, 720), (1500, 850), (1506, 960), (1492, 1080), (1452, 1180), (1440, 1290), (1418, 1400), (1330, 1452), (1200, 1440), (1080, 1424), (950, 1402), (820, 1392), (700, 1366),
         (622, 1400), (570, 1452), (520, 1450), (440, 1434), (300, 1420), (150, 1444), (0, 1470), (-60, 1458), (-150, 1468), (-300, 1444), (-420, 1456), (-560, 1472), (-700, 1452), (-850, 1468), (-900, 1450), (-1000, 1482), (-1150, 1484), (-1300, 1494), (-1420, 1502), (-1800, 1500)]
ISLES = [(1270, -1060, 62, 0.3), (1204, -1036, 30, 0.3), (1336, -1018, 34, 0.3), (1318, -1122, 36, 0.3), (1226, -1130, 28, 0.35), (1360, -1080, 22, 0.4), (1080, -1196, 108, 0.16), (1206, -1376, 62, 0.22), (1452, -962, 66, 0.2), (1120, -1420, 22, 0.4), (1010, -1330, 26, 0.4), (1400, -1240, 30, 0.35), (1440, -1130, 18, 0.4),
         (600, -1120, 26, 0.35), (625, -1330, 34, 0.35), (1000, -1080, 16, 0.4)]
SOUNDS = [(1356, -806, 46, 0.3), (1086, -1232, 50, 0.25)]     # sea water let into the land: Serpent Sound's lagoon, the cove

# Hill and mountain masses: x, z, rx, rz, turn (degrees), how much they add at the most. What stands between the zones, and the great peaks.
MASSIF = [
    # round the Crownlands, with gaps where the roads come in
    (-300, 500, 170, 95, -20, 62), (270, 520, 190, 100, 18, 58), (-470, 250, 95, 170, 25, 70), (470, 250, 90, 160, -25, 52), (-460, -260, 110, 170, -28, 95), (450, -260, 110, 170, 25, 66), (-260, -500, 170, 90, 18, 90), (270, -500, 180, 95, -18, 78),
    # the corners between the zones
    (-600, 420, 170, 130, 30, 85), (610, 500, 170, 150, -20, 60), (-600, -480, 190, 160, 30, 150), (620, -480, 210, 170, -20, 92), (1180, -520, 190, 110, 10, 70), (1220, 480, 170, 110, 0, 62), (-1180, 500, 260, 110, 5, 120),
    # Dragonspine's own
    (-1000, 60, 100, 60, 0, 0), (-1020, 380, 190, 60, 8, 90), (-1300, 330, 150, 110, 30, 170), (-1090, -60, 120, 60, 0, 120), (-940, -330, 80, 70, 0, 130), (-1220, -400, 160, 100, 0, 190), (-1360, 10, 60, 60, 0, 120), (-958, -14, 58, 66, 0, 150),
    # Frostfang's
    (-1000, -640, 200, 90, 0, 170), (-1360, -620, 150, 110, 0, 190), (-1290, -1010, 90, 70, 0, 150), (-1010, -1010, 70, 60, 0, 90), (-700, -1080, 80, 130, 0, 110), (-960, -1340, 220, 120, 0, 200), (-560, -1180, 70, 190, 5, 150), (-600, -1420, 200, 100, 0, 190),
    # Evernight's
    (-300, -960, 60, 70, 0, 60), (30, -900, 60, 110, 0, 34), (-200, -1320, 110, 90, 0, 120), (220, -1330, 120, 90, 0, 95), (380, -960, 70, 110, 0, 52), (0, -1520, 420, 40, 0, 150),
    # the south
    (-470, 1090, 60, 150, 0, 26), (-480, 1370, 150, 90, 0, 44), (-740, 1370, 160, 80, 0, 56), (-1100, 1420, 200, 60, 0, 60), (-1440, 1200, 80, 200, 0, 110), (-1440, 980, 60, 90, 0, 90), (430, 1330, 70, 70, 0, 26), (250, 1330, 80, 70, 0, 16), (-20, 1180, 60, 60, 0, 8), (460, 760, 90, 60, 0, 34), (-290, 940, 60, 40, 0, 12),
    # the sands' mesas
    (1430, -120, 70, 110, 0, 60), (1240, 330, 160, 60, 0, 46), (1060, -390, 170, 80, 0, 56), (1010, 40, 60, 60, 0, 10),
]
# The rim: metres inside the map's edge where the mountains begin, and how much higher they grow
RIM_WEST = [(-1536, 1), (-600, 1), (400, 1), (900, .72), (1200, .55), (1460, .3), (1536, .1)]      # z, how strong
RIM_NORTH = [(-1536, 1), (-420, 1), (100, .9), (330, .6), (445, .35), (475, 0), (1536, 0)]                     # x, how strong

# The chasms of Evernight: they glow at their edges. (points), half width, how deep
CHASMS = [
    ([(-60, -800), (-20, -850), (-46, -910), (-10, -970), (-30, -1020)], 7, 26), ([(70, -1000), (98, -1040), (74, -1088)], 6, 20), ([(-250, -1010), (-272, -1060), (-330, -1090), (-392, -1080)], 8, 30),
    ([(300, -900), (330, -960), (300, -1010), (330, -1060)], 7, 24), ([(-110, -1200), (-142, -1250), (-120, -1300)], 9, 32), ([(120, -1190), (150, -1240), (134, -1300)], 8, 30), ([(-90, -730), (-60, -760)], 5, 14), ([(330, -780), (380, -820), (372, -870)], 6, 20),
]
# The gorge under the Trollbridge: that river, as far as this x (from the west), half width, how deep below the land about it
GORGES = [("troll_water", -985, 10.5, 26)]

# Bridges that stand over something: for Chuck. Found by the bake: where a road crosses a river. These besides: (id, x, z, yaw in degrees, length, deck)
CITY_BRIDGES = [("aurenhal_n", 0, -244, 0), ("aurenhal_s", 0, 244, 0), ("aurenhal_w", -244, 0, 90), ("aurenhal_e", 244, 0, 90)]


def spot(id_):
    p = PLACE[id_]
    return float(p["x"]), float(p["z"])


def points(l):
    """Names and pairs as rows x, z, wished height (nan: none)."""
    out = []
    for q in l:
        if isinstance(q, str): out.append((*spot(q), float(HIGH[q])))
        else: out.append((float(q[0]), float(q[1]), float(q[2]) if len(q) > 2 else np.nan))
    return np.array(out)

# Hills of their own in an area: how many, radius from and to, height from and to, 1 a crag with steep sides, 0 a soft mound
KNOLLS = {"goblin_tors": (9, 7, 13, 4, 8.5, 1), "feather_crags": (9, 8, 15, 7, 16, 1), "hunters_rise": (5, 14, 24, 3, 6, 0), "bogtroll_mounds": (9, 8, 14, 1.8, 3.4, 0), "dragon_graves": (6, 12, 20, 3, 5.5, 0), "knights_field": (6, 10, 17, 2, 3.6, 0), "yeti_terraces": (4, 9, 15, 5, 9, 1),
          "giants_steading": (4, 9, 14, 5, 9, 1), "ashen_march": (5, 9, 16, 4, 8, 1), "screaming_cliffs": (4, 8, 13, 4, 8, 1), "trollbridge": (4, 9, 14, 6, 11, 1), "wyvern_roost": (6, 9, 15, 7, 15, 1), "honeycomb_cliffs": (0, 0, 0, 0, 0, 1), "caravan_wreck": (3, 8, 13, 4, 7, 1)}
# How much of an area is kept free of mountains, when it is not all of it (a gorge, a canyon): metres from its middle
NARROW = {"stinger_canyon": 40, "crystal_hollow": 92, "feather_crags": 108, "yeti_terraces": 108, "screaming_cliffs": 100}

# The borders: how far they wander, metres (waves of 430, 165, 52 and 19 m)
BORDER = (330, 130, 34, 9)
# Rivers that are a border: which, from this x to that one, who lies on its left hand as it flows, who on its right
TONGUES = [("stormcoast", 650, -1230, 130, 420), ("goldsands", 1000, -640, 130, 150), ("stormcoast", 760, -440, 140, 170), ("evernight", 170, -440, 115, 160), ("crownlands", -120, -590, 85, 130), ("stormcoast", 445, -790, 100, 130), ("crownlands", 590, -290, 110, 160), ("goldsands", 425, 130, 95, 140), ("sunblossom", 640, 560, 120, 60), ("frostfang", -400, -560, 90, 90)]      # who, where, how wide, how far he pushes there
BORDER_RIVERS = [("troll_water", -800, -520, ["dragonspine", "crownlands"], ["moonwhisper"]), ("sun_river", -519, -400, ["crownlands", "sunblossom"], ["moonwhisper"]), ("sun_river", 440, 570, ["mistveil"], ["sunblossom"])]

# The rise about a lair's floor: how high, and whether it is rock (1), bank (0) or something between
RIMS = dict(sunblossom=(4.2, .5), moonwhisper=(4.6, .25), dragonspine=(7.5, 1), goldsands=(5.5, .9), mistveil=(2.4, .2), frostfang=(7.0, .9), stormcoast=(4.6, .9), evernight=(6.5, .9))
FLOOR = 29.0            # so far from its middle a lair is level and clear (a fight reaches 26); behind the throne a little further
# More crags, for the coast (number, radius from, to, height from, to, hard), as KNOLLS; apart, so that what was there before stays
CRAGS = {"wreckers_beach": (4, 5, 9, 3, 6, 1), "tidepools": (5, 4, 7, 1.6, 3.4, 1), "siren_skerries": (5, 6, 10, 4, 9, 1), "serpent_sound": (4, 5, 9, 3, 7, 1), "blackwake_cove": (4, 5, 9, 3, 6, 1), "screaming_cliffs": (3, 6, 9, 4, 7, 1)}
import json as _j, os as _o
KEPT = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "kept.json")))      # where camps, herbs, chests, views and waystones stand: they stay there as long as the ground is good (delete a line to have it sought anew)

# Sixteen chests on the bottom of lakes and sea (Robin's additions, 5): x, z, how deep it is there. Five lie within a breath (to 6 m). Each water has a low shore one comes to on foot: the two tarns of the Dragonspine have none, and Frostfang's lake is ice
SUNKEN = {
    "sunblossom": [(82, 1476, 4.6), (224, 1486, 10.4)], "moonwhisper": [(-1008, 932, 3.0), (-898, 1482, 8.9)], "crownlands": [(238, 190, 5.8), (26, -304, 7.5)], "goldsands": [(1486, 514, 13.6), (1488, -484, 9.4)],
    "mistveil": [(1488, 672, 4.2), (724, 1486, 11.0), (1460, 1486, 9.1)], "stormcoast": [(994, -1028, 4.8), (1376, -1322, 12.7), (904, -1288, 17.3), (766, -1412, 25.8)], "evernight": [(524, -1172, 9.1)],
}
