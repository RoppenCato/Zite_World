class_name StandIns
extends RefCounted
## What a mob looks like until Percy, AD has delivered its model: the starter's beasts and people dyed, and plain shapes put together, in the right size and colour. Owner: Curt. Goes away with the last model.
## A row: {"fig": "wolf", "size": 1.0, "dye": "..."} | {"man": {"wear", "arms", "tint", "tall"}} | {"parts": [[shape, [x, y, z], [w, h, d], colour, role, shines]]}
## Roles: body head arm_l arm_r wing_l wing_r leg_0.. tail spin (turns round), each moved by _pose.

const SKIN := {"goblin": "7fa04a", "kobold": "b07a4a", "undead": "d8d2b8", "mummy": "d9c79a", "lizard": "5f9a6a", "troll": "7d92a8", "yeti": "eef4fa", "giant": "9db8cc", "shadow": "2a2036"}

const ROWS := {
	"wild_boar": {"fig": "boar"}, "meadow_wolf": {"fig": "wolf", "dye": "c98a5a"}, "enchanted_wolf": {"fig": "wolf", "dye": "5a5fd0", "size": 1.12}, "ice_wolf": {"fig": "wolf", "dye": "e6f4ff", "size": 1.15}, "shadow_beast": {"fig": "wolf", "dye": "4a2f70", "size": 1.35},
	"old_bristleback": {"fig": "boar", "size": 3.0},
	"goblin_scavenger": {"man": {"tall": 0.72, "arms": {"R": "axe"}, "coat": "6b5a34", "skin": "goblin", "over": ["hoodm"]}}, "goblin_slinger": {"man": {"tall": 0.7, "arms": {}, "coat": "7a4a2c", "skin": "goblin"}},
	"goblin_hunter": {"man": {"tall": 0.74, "arms": {"L": "bow"}, "coat": "3f6b34", "skin": "goblin", "over": ["hoodm"]}},
	"kobold_digger": {"man": {"tall": 0.75, "arms": {"R": "axe"}, "coat": "8a6a3c", "skin": "kobold"}}, "kobold_candler": {"man": {"tall": 0.75, "arms": {"R": "staff"}, "coat": "b0442c", "skin": "kobold", "wear": "dress"}},
	"mountain_troll": {"man": {"tall": 1.75, "arms": {"R": "club"}, "coat": "5c6a78", "skin": "troll"}}, "bog_troll": {"man": {"tall": 1.65, "arms": {"R": "club"}, "coat": "4c6a34", "skin": "goblin"}}, "gorrok": {"man": {"tall": 2.5, "arms": {"R": "club"}, "coat": "7a4030", "skin": "troll"}},
	"desert_bandit": {"man": {"tall": 1.0, "arms": {"R": "sword"}, "coat": "b0643a", "over": ["hoodm"]}}, "bandit_archer": {"man": {"tall": 0.98, "arms": {"L": "bow"}, "coat": "c79a4a", "over": ["hoodm"]}},
	"mummy": {"man": {"tall": 1.03, "arms": {}, "coat": "d9c79a", "skin": "mummy"}}, "mummy_priest": {"man": {"tall": 1.05, "arms": {"R": "staff"}, "coat": "e0b040", "skin": "mummy", "wear": "dress"}}, "ankhamet": {"man": {"tall": 2.2, "arms": {"R": "staff"}, "coat": "2c2c34", "skin": "mummy", "wear": "dress"}},
	"lizardman_warrior": {"man": {"tall": 1.05, "arms": {"R": "spear", "arm": "shield"}, "coat": "6f8a3a", "skin": "lizard"}}, "lizardman_shaman": {"man": {"tall": 1.02, "arms": {"R": "staff"}, "coat": "3a8a7a", "skin": "lizard", "wear": "dress"}},
	"drowned_dead": {"man": {"tall": 1.0, "arms": {"R": "axe"}, "coat": "3c5a50", "skin": "undead"}}, "bone_archer": {"man": {"tall": 1.0, "arms": {"L": "bow"}, "coat": "54504a", "skin": "undead"}},
	"swamp_witch": {"man": {"tall": 0.98, "arms": {"R": "staff"}, "coat": "5a4a70", "over": ["hoodm"], "wear": "dress"}}, "mother_murkroot": {"man": {"tall": 1.9, "arms": {"R": "staff"}, "coat": "3f5a3a", "over": ["hoodm"], "wear": "dress"}},
	"yeti": {"man": {"tall": 1.6, "arms": {}, "coat": "eef4fa", "skin": "yeti"}}, "frost_giant": {"man": {"tall": 2.1, "arms": {"R": "axe"}, "coat": "6a86a0", "skin": "giant"}}, "hrimgar": {"man": {"tall": 3.0, "arms": {"R": "axe"}, "coat": "44607c", "skin": "giant"}},
	"pirate_cutthroat": {"man": {"tall": 1.0, "arms": {"R": "sword"}, "coat": "a03434"}}, "pirate_gunner": {"man": {"tall": 1.05, "arms": {"R": "club"}, "coat": "2f3f6a"}}, "dreadmoor": {"man": {"tall": 1.7, "arms": {"R": "sword"}, "coat": "2a4a54", "skin": "lizard"}},
	"corrupted_mage": {"man": {"tall": 1.02, "arms": {"R": "staff"}, "coat": "4a2f7a", "over": ["hoodm"], "wear": "dress"}}, "morvane": {"man": {"tall": 1.8, "arms": {"R": "staff"}, "coat": "2f2466", "over": ["hoodm"], "wear": "dress"}},
	"dark_knight": {"man": {"tall": 1.18, "arms": {"R": "sword"}, "coat": "26222e", "skin": "shadow", "over": ["mail", "helm"]}}, "zithrael": {"man": {"tall": 2.3, "arms": {"R": "sword"}, "coat": "1c1730", "skin": "shadow", "over": ["mail", "helm", "cloak"]}},
	"isolde": {"man": {"tall": 1.9, "arms": {}, "coat": "bfe6ff", "skin": "yeti", "wear": "dress"}},
	"green_slime": {"soft": true, "parts": [["ball", [0, 0.42, 0], [1.05, 0.86, 1.05], "63c94e", "body"], ["ball", [0, 0.40, 0], [0.42, 0.42, 0.42], "d8ffb0", "body", 1], ["ball", [0.2, 0.55, 0.42], [0.15, 0.2, 0.1], "173018", "body"], ["ball", [-0.2, 0.55, 0.42], [0.15, 0.2, 0.1], "173018", "body"], ["ball", [0.12, 0.92, 0], [0.34, 0.05, 0.18], "3d8f36", "body"]]},
	"king_gloop": {"soft": true, "parts": [["ball", [0, 1.7, 0], [4.4, 3.5, 4.4], "4fbf62", "body"], ["ball", [0, 1.5, 0], [1.5, 1.5, 1.5], "d8ffb0", "body", 1], ["ball", [0.8, 2.3, 1.72], [0.5, 0.7, 0.3], "12301a", "body"], ["ball", [-0.8, 2.3, 1.72], [0.5, 0.7, 0.3], "12301a", "body"], ["tube", [0, 3.55, 0], [1.7, 0.6, 1.7], "ffc83c", "body", 0.4], ["cone", [0.7, 4.05, 0], [0.4, 0.6, 0.4], "ffd860", "body", 0.4], ["cone", [-0.7, 4.05, 0], [0.4, 0.6, 0.4], "ffd860", "body", 0.4], ["cone", [0, 4.05, 0.7], [0.4, 0.6, 0.4], "ffd860", "body", 0.4], ["cone", [0, 4.05, -0.7], [0.4, 0.6, 0.4], "ffd860", "body", 0.4]]},
	"giant_bee": {"parts": [["ball", [0, 0.5, -0.1], [0.7, 0.62, 0.95], "f3b22c", "body"], ["ball", [0, 0.5, -0.22], [0.73, 0.65, 0.2], "4a2c1a", "body"], ["ball", [0, 0.48, -0.5], [0.55, 0.5, 0.2], "4a2c1a", "body"], ["cone", [0, 0.4, -0.75], [0.12, 0.35, 0.12], "2a1a14", "tail"], ["ball", [0, 0.58, 0.45], [0.46, 0.44, 0.42], "5a3820", "head"], ["ball", [0.16, 0.62, 0.6], [0.18, 0.24, 0.14], "1a1416", "head"], ["ball", [-0.16, 0.62, 0.6], [0.18, 0.24, 0.14], "1a1416", "head"], ["ball", [0.5, 0.95, 0], [0.9, 0.04, 0.42], "eaf6ff", "wing_r", 0.4], ["ball", [-0.5, 0.95, 0], [0.9, 0.04, 0.42], "eaf6ff", "wing_l", 0.4]]},
	"queen_honeymaw": {"like": "giant_bee", "size": 4.2, "more": [["tube", [0, 0.88, 0.45], [0.34, 0.14, 0.34], "ffc83c", "head", 0.5], ["cone", [0, 1.0, 0.45], [0.1, 0.2, 0.1], "ffd860", "head", 0.5]]},
	"forest_sprite": {"parts": [["ball", [0, 0.62, 0], [0.34, 0.5, 0.34], "ff9ad0", "body", 0.5], ["cone", [0, 0.4, 0], [0.6, 0.5, 0.6], "ff78b8", "body"], ["ball", [0, 1.0, 0.02], [0.36, 0.36, 0.36], "ffe6c8", "head", 0.3], ["cone", [0, 1.22, 0], [0.42, 0.34, 0.42], "7ad860", "head"], ["ball", [0.42, 0.85, -0.1], [0.7, 0.5, 0.05], "9af0b0", "wing_r", 0.5], ["ball", [-0.42, 0.85, -0.1], [0.7, 0.5, 0.05], "9af0b0", "wing_l", 0.5]]},
	"giant_spider": {"legs": [8, 1.0, 0.55, "26407c"], "parts": [["ball", [0, 0.7, -0.55], [1.0, 0.85, 1.15], "3560c8", "body"], ["ball", [0, 0.95, -0.62], [0.35, 0.35, 0.5], "8fe8ff", "body", 1], ["ball", [0, 0.6, 0.25], [0.65, 0.5, 0.65], "2c4aa0", "head"], ["ball", [0.12, 0.72, 0.54], [0.12, 0.12, 0.1], "ff5a8a", "head", 1], ["ball", [-0.12, 0.72, 0.54], [0.12, 0.12, 0.1], "ff5a8a", "head", 1]]},
	"vexweave": {"like": "giant_spider", "size": 3.2},
	"treant": {"parts": [["tube", [0, 1.4, 0], [0.8, 2.0, 0.8], "6d5138", "body"], ["ball", [0, 2.9, 0], [2.1, 1.3, 2.0], "4f8a48", "head"], ["ball", [0.6, 2.6, 0.5], [1.0, 0.8, 0.9], "6aa84e", "head"], ["ball", [0.17, 1.95, 0.38], [0.14, 0.2, 0.1], "9affd8", "body", 1], ["ball", [-0.17, 1.95, 0.38], [0.14, 0.2, 0.1], "9affd8", "body", 1], ["caps", [0.75, 1.5, 0.1], [0.3, 1.5, 0.3], "5f452e", "arm_r"], ["caps", [-0.75, 1.5, 0.1], [0.3, 1.5, 0.3], "5f452e", "arm_l"], ["caps", [0.26, 0.4, 0], [0.34, 0.85, 0.34], "5f452e", "leg_0"], ["caps", [-0.26, 0.4, 0], [0.34, 0.85, 0.34], "5f452e", "leg_1"]]},
	"elderbark": {"like": "treant", "size": 2.6, "more": [["ball", [0, 1.3, 0.3], [0.4, 0.6, 0.3], "6ad8ff", "body", 1]]},
	"stone_golem": {"parts": [["box", [0, 1.75, 0], [1.5, 1.2, 0.95], "8f93a4", "body"], ["ball", [0, 1.7, 0.42], [0.5, 0.5, 0.3], "ff8fe0", "body", 1], ["box", [0, 2.6, 0.1], [0.62, 0.55, 0.6], "a4a8b8", "head"], ["box", [0, 2.62, 0.4], [0.4, 0.1, 0.06], "ff8fe0", "head", 1], ["box", [1.1, 1.4, 0.1], [0.6, 1.6, 0.6], "7d8294", "arm_r"], ["box", [-1.1, 1.4, 0.1], [0.6, 1.6, 0.6], "7d8294", "arm_l"], ["box", [0.42, 0.55, 0], [0.55, 1.1, 0.6], "7d8294", "leg_0"], ["box", [-0.42, 0.55, 0], [0.55, 1.1, 0.6], "7d8294", "leg_1"]]},
	"skarn": {"like": "stone_golem", "size": 2.2, "dye": "ff9ae8"}, "fallen_guardian": {"like": "stone_golem", "size": 1.15, "dye": "fff0c8", "more": [["ball", [0.95, 2.6, -0.5], [1.6, 0.9, 0.08], "ffe89a", "wing_r", 1], ["ball", [-0.95, 2.6, -0.5], [1.6, 0.9, 0.08], "ffe89a", "wing_l", 1]]},
	"harpy": {"parts": [["ball", [0, 1.0, 0], [0.5, 0.75, 0.42], "8a5ac8", "body"], ["ball", [0, 1.55, 0.05], [0.34, 0.38, 0.34], "f0c8a8", "head"], ["ball", [0, 1.7, -0.06], [0.42, 0.34, 0.4], "6a3aa8", "head"], ["cone", [0, 1.53, 0.26], [0.08, 0.16, 0.08], "f0b040", "head"], ["ball", [0.8, 1.2, -0.1], [1.4, 0.08, 0.6], "a878e8", "wing_r"], ["ball", [-0.8, 1.2, -0.1], [1.4, 0.08, 0.6], "a878e8", "wing_l"], ["ball", [0, 0.75, -0.4], [0.35, 0.08, 0.7], "7a4ab8", "tail"], ["caps", [0.14, 0.45, 0.05], [0.1, 0.55, 0.1], "e0a040", "leg_0"], ["caps", [-0.14, 0.45, 0.05], [0.1, 0.55, 0.1], "e0a040", "leg_1"]]},
	"storm_harpy": {"like": "harpy", "dye": "9ab0c8", "size": 1.1},
	"young_wyvern": {"parts": [["ball", [0, 1.1, 0], [0.9, 0.85, 1.7], "2f9a94", "body"], ["ball", [0, 1.0, 0.15], [0.7, 0.6, 1.2], "d08a4a", "body"], ["caps", [0, 1.65, 0.95], [0.32, 1.0, 0.32], "2f9a94", "head"], ["ball", [0, 2.1, 1.25], [0.42, 0.38, 0.75], "38aaa2", "head"], ["ball", [0.14, 2.2, 1.35], [0.1, 0.1, 0.1], "ffd84a", "head", 1], ["ball", [-0.14, 2.2, 1.35], [0.1, 0.1, 0.1], "ffd84a", "head", 1], ["ball", [1.3, 1.6, -0.1], [2.2, 0.08, 1.1], "d08a4a", "wing_r"], ["ball", [-1.3, 1.6, -0.1], [2.2, 0.08, 1.1], "d08a4a", "wing_l"], ["cone", [0, 1.0, -1.5], [0.5, 1.8, 0.5], "2f9a94", "tail"], ["caps", [0.32, 0.45, -0.1], [0.28, 0.95, 0.28], "267e7a", "leg_0"], ["caps", [-0.32, 0.45, -0.1], [0.28, 0.95, 0.28], "267e7a", "leg_1"]]},
	"vyrathax": {"like": "young_wyvern", "size": 3.0, "dye": "8aa8ff"},
	"ancient_dragon": {"like": "young_wyvern", "size": 2.6, "dye": "b07ae8", "legs": [4, 0.8, 0.9, "4a2f70"]}, "nyxaroth": {"like": "young_wyvern", "size": 4.4, "dye": "5a4ab8", "legs": [4, 0.8, 0.9, "241a48"]},
	"scarab": {"legs": [6, 0.75, 0.3, "2a2440"], "parts": [["ball", [0, 0.45, -0.05], [0.95, 0.65, 1.15], "2a55b8", "body"], ["ball", [0, 0.62, -0.05], [0.1, 0.4, 1.0], "f0c040", "body", 0.3], ["ball", [0, 0.4, 0.62], [0.5, 0.36, 0.4], "f0c040", "head"], ["cone", [0, 0.6, 0.85], [0.12, 0.4, 0.12], "f0c040", "head"]]},
	"sand_spirit": {"parts": [["cone", [0, 0.8, 0], [1.3, 1.6, 1.3], "e0b468", "spin"], ["cone", [0, 1.5, 0], [0.9, 1.1, 0.9], "f0cc88", "spin"], ["ball", [0, 1.95, 0.22], [0.5, 0.62, 0.22], "ffcf40", "head", 0.5], ["ball", [0.1, 2.0, 0.34], [0.09, 0.05, 0.05], "40e0d8", "head", 1], ["ball", [-0.1, 2.0, 0.34], [0.09, 0.05, 0.05], "40e0d8", "head", 1]]},
	"giant_scorpion": {"legs": [8, 0.95, 0.4, "5a1620"], "parts": [["ball", [0, 0.55, 0], [0.95, 0.55, 1.5], "8a1f2c", "body"], ["ball", [0, 0.6, 0.75], [0.6, 0.4, 0.5], "a02a34", "head"], ["ball", [0.65, 0.5, 1.05], [0.42, 0.3, 0.7], "a02a34", "arm_r"], ["ball", [-0.65, 0.5, 1.05], [0.42, 0.3, 0.7], "a02a34", "arm_l"], ["caps", [0, 1.05, -0.95], [0.3, 1.0, 0.3], "8a1f2c", "tail"], ["caps", [0, 1.7, -0.75], [0.26, 0.8, 0.26], "8a1f2c", "tail"], ["cone", [0, 2.0, -0.3], [0.2, 0.5, 0.2], "ffd040", "tail", 1]]},
	"sekhar": {"like": "giant_scorpion", "size": 3.4},
	"giant_leech": {"soft": true, "parts": [["ball", [0, 0.36, -0.35], [0.72, 0.62, 1.4], "4a2458", "body"], ["ball", [0, 0.5, 0.5], [0.62, 0.62, 0.7], "5f2f70", "head"], ["ball", [0, 0.5, 0.82], [0.42, 0.42, 0.1], "e05a80", "head", 0.4], ["cone", [0, 0.3, -1.1], [0.4, 0.6, 0.4], "4a2458", "tail"]]},
	"ice_elemental": {"parts": [["ball", [0, 1.3, 0], [0.5, 0.6, 0.5], "e8fbff", "body", 1], ["cone", [0, 2.15, 0], [0.5, 0.9, 0.5], "9ad8f8", "head", 0.4], ["cone", [0.7, 1.4, 0], [0.35, 1.1, 0.35], "7ac4f0", "spin", 0.3], ["cone", [-0.7, 1.3, 0], [0.35, 1.1, 0.35], "7ac4f0", "spin", 0.3], ["cone", [0, 1.2, 0.7], [0.35, 1.0, 0.35], "a8e0fa", "spin", 0.3], ["cone", [0, 1.3, -0.7], [0.35, 1.0, 0.35], "a8e0fa", "spin", 0.3], ["cone", [0, 0.5, 0], [0.6, 0.9, 0.6], "7ac4f0", "body", 0.3]]},
	"frost_wraith": {"parts": [["cone", [0, 1.0, 0], [1.1, 1.9, 0.9], "bcdcf4", "body", 0.25], ["ball", [0, 1.95, 0.05], [0.42, 0.46, 0.4], "5a7898", "head"], ["ball", [0.09, 1.98, 0.24], [0.08, 0.06, 0.06], "8ff4ff", "head", 1], ["ball", [-0.09, 1.98, 0.24], [0.08, 0.06, 0.06], "8ff4ff", "head", 1], ["cone", [0, 2.32, 0], [0.4, 0.35, 0.4], "e0f8ff", "head", 0.6], ["ball", [0.55, 1.35, 0.25], [0.18, 0.7, 0.18], "a8ccec", "arm_r", 0.2], ["ball", [-0.55, 1.35, 0.25], [0.18, 0.7, 0.18], "a8ccec", "arm_l", 0.2]]},
	"siren": {"parts": [["ball", [0, 1.15, 0], [0.46, 0.7, 0.36], "f0c8b0", "body"], ["ball", [0, 1.72, 0.02], [0.34, 0.38, 0.34], "f6d4bc", "head"], ["ball", [0, 1.75, -0.1], [0.46, 0.6, 0.34], "e0508a", "head"], ["cone", [0, 2.0, 0], [0.34, 0.24, 0.34], "ff9a6a", "head", 0.4], ["cone", [0, 0.55, -0.15], [0.55, 1.2, 0.5], "2fb0b8", "tail"], ["ball", [0, 0.15, -0.6], [0.9, 0.08, 0.5], "5ae0d8", "tail", 0.3], ["caps", [0.33, 1.2, 0.1], [0.12, 0.6, 0.12], "f0c8b0", "arm_r"], ["caps", [-0.33, 1.2, 0.1], [0.12, 0.6, 0.12], "f0c8b0", "arm_l"]]},
	"water_elemental": {"soft": true, "parts": [["cone", [0, 0.9, 0], [1.4, 1.8, 1.2], "2f9ac8", "body"], ["ball", [0, 1.85, 0.2], [0.85, 0.7, 0.8], "5ac8e8", "head", 0.3], ["ball", [0.15, 1.95, 0.55], [0.12, 0.14, 0.08], "f0ffff", "head", 1], ["ball", [-0.15, 1.95, 0.55], [0.12, 0.14, 0.08], "f0ffff", "head", 1], ["ball", [0.8, 1.3, 0.2], [0.35, 0.9, 0.35], "48b4dc", "arm_r"], ["ball", [-0.8, 1.3, 0.2], [0.35, 0.9, 0.35], "48b4dc", "arm_l"]]},
	"sea_serpent": {"parts": [["tube", [0, 0.9, -0.2], [0.75, 1.9, 0.75], "1f7a8a", "body"], ["ball", [0, 0.3, -1.1], [0.9, 0.9, 1.1], "1f7a8a", "tail"], ["caps", [0, 2.2, 0.1], [0.65, 1.4, 0.65], "26909a", "head"], ["ball", [0, 2.9, 0.5], [0.75, 0.62, 1.15], "2fa4aa", "head"], ["ball", [0.26, 3.05, 0.75], [0.13, 0.13, 0.13], "ffe060", "head", 1], ["ball", [-0.26, 3.05, 0.75], [0.13, 0.13, 0.13], "ffe060", "head", 1], ["ball", [0, 3.0, -0.1], [0.08, 1.1, 0.9], "f08a5a", "head"]]},
	"thalassor": {"like": "sea_serpent", "size": 3.0, "dye": "9ad0ff"},
	"mawgrim": {"parts": [["ball", [0, 1.4, -0.6], [3.4, 2.6, 4.0], "3c5a3a", "body"], ["caps", [0, 3.4, 1.0], [0.8, 3.0, 0.8], "4a7040", "head"], ["ball", [0, 4.9, 1.7], [1.1, 0.9, 1.8], "5a844a", "head"], ["caps", [1.5, 3.0, 0.9], [0.75, 2.7, 0.75], "4a6a7a", "arm_r"], ["ball", [1.7, 4.3, 1.6], [1.0, 0.85, 1.6], "5a7e94", "arm_r"], ["caps", [-1.5, 3.0, 0.9], [0.75, 2.7, 0.75], "7a4a3a", "arm_l"], ["ball", [-1.7, 4.3, 1.6], [1.0, 0.85, 1.6], "945a44", "arm_l"], ["cone", [0, 0.8, -3.2], [1.2, 2.6, 1.2], "3c5a3a", "tail"]]},
	"crystal": {"parts": [["cone", [0, 1.2, 0], [0.9, 2.4, 0.9], "ff8fe0", "body", 0.6], ["cone", [0.4, 0.7, 0.2], [0.5, 1.4, 0.5], "8fc8ff", "body", 0.6], ["cone", [-0.35, 0.6, -0.2], [0.45, 1.2, 0.45], "ffb0ee", "body", 0.6]]},
	"egg": {"soft": true, "parts": [["ball", [0, 0.55, 0], [0.85, 1.1, 0.85], "dfe8ff", "body", 0.3], ["ball", [0, 0.5, 0], [0.5, 0.6, 0.9], "7ab0ff", "body", 1]]},
	"sapling": {"like": "treant", "size": 0.4}, "ice_tomb": {"parts": [["cone", [0, 1.2, 0], [1.5, 2.6, 1.5], "bfeaff", "body", 0.4], ["cone", [0.6, 0.7, 0.3], [0.6, 1.4, 0.6], "9adcff", "body", 0.4]]},
}

static func row(id: String) -> Dictionary: return ROWS.get(id, {})

static func make(K: Dictionary) -> MobFig:
	var q := row(K.model)
	if q.is_empty(): q = row(str(K.get("stand", "green_slime")))
	if q.has("fig"):
		var f := Fig.beast(q.fig)
		if q.has("dye"): for n: String in f.parts: f.tint(n, Color(q.dye))
		var o := MobFig.Old.new(f)
		f.scale = Vector3.ONE * float(q.get("size", 1.0))
		K.paces = [0.9, 5.5] if q.fig == "wolf" else [0.8, 5.0]
		return o
	if q.has("man"): return _man(K, q.man)
	return Shapes.new(q)

static func _man(K: Dictionary, q: Dictionary) -> MobFig:
	var i := absi(hash(K.id))
	var head: String = ["head_m1", "head_m3", "head_m4"][i % 3]
	var coat: String = "dress" if q.get("wear") == "dress" else "tunicB"
	var wear: Array = [head, "arms", "boots", coat, coat + "_trim"] + q.get("over", [])
	if coat != "dress": wear.append("trousers")
	if not q.has("skin"): wear.append(head + "_hair")
	var tint := {coat: Color(q.coat), "trousers": Color("5c5040")}
	if q.has("skin"): for n: String in [head, "arms"]: tint[n] = Color(SKIN[q.skin])
	for n: String in q.get("over", []): tint[n] = Color(q.coat).lightened(0.12)
	var f := Fig.person({"wear": wear, "arms": q.get("arms", {}), "tall": q.tall, "tint": tint})
	K.paces = [1.4, 4.6]
	return MobFig.Old.new(f)

# ---------------------------------------------------------------- shapes

class Shapes extends MobFig:
	static var _made := {}
	var limbs := {}          ## role: Node3D
	var rest := {}
	var soft := false
	var clock := randf() * 9.0
	var _was := [-1.0, -1.0, Color.WHITE]
	var body := Node3D.new()
	func _init(q: Dictionary) -> void:
		add_child(body)
		var size := float(q.get("size", 1.0))
		var parts: Array = []
		var legs: Array = q.get("legs", [])
		var src := q
		while src.has("like"):
			parts += src.get("more", [])
			src = StandIns.ROWS[src.like]
			if legs.is_empty(): legs = src.get("legs", [])
		parts = src.parts + parts
		soft = src.get("soft", false)
		var dye := Color(q.get("dye", "ffffff"))
		body.scale = Vector3.ONE * size
		if not legs.is_empty(): parts = parts + _legs(legs)
		var by := {}
		for p: Array in parts: (by.get_or_add(p[4], []) as Array).append(p)
		for role: String in by:
			var n := MeshInstance3D.new()
			var at := _pivot(role, by[role])
			n.mesh = _mesh(by[role], at, dye)
			n.material_override = Look.mat("figure")
			n.position = at
			body.add_child(n)
			limbs[role] = n
			rest[role] = at
	static func _legs(l: Array) -> Array:
		var o := []
		for i in int(l[0]):
			var side := 1.0 if i % 2 == 0 else -1.0
			var z := lerpf(-0.45, 0.45, float(i / 2) / maxf(1.0, l[0] / 2 - 1)) * 1.6 * float(l[1])
			o.append(["caps", [side * 0.62 * l[1], float(l[2]) * 0.55, z], [0.12, float(l[2]) * 1.5, 0.12], l[3], "leg_%d" % i, 0, side * 0.7])
		return o
	static func _pivot(role: String, L: Array) -> Vector3:
		var p: Array = L[0]
		var c := Vector3(p[1][0], p[1][1], p[1][2])
		if role.begins_with("arm") or role.begins_with("leg"): return c + Vector3(-signf(c.x) * 0.1, p[2][1] * 0.42, 0)
		if role.begins_with("wing"): return Vector3(signf(c.x) * 0.12, c.y, c.z)
		if role == "tail": return c + Vector3(0, -p[2][1] * 0.3, 0.2)
		if role == "head": return c - Vector3(0, p[2][1] * 0.4, 0)
		return Vector3(0, 0, 0)
	static func _mesh(L: Array, at: Vector3, dye: Color) -> ArrayMesh:
		var key := str(L) + dye.to_html()
		if _made.has(key): return _made[key]
		var V := PackedVector3Array()
		var N := PackedVector3Array()
		var C := PackedColorArray()
		var I := PackedInt32Array()
		for p: Array in L:
			var m: PrimitiveMesh
			match p[0]:
				"box": m = BoxMesh.new()
				"cone":
					var c := CylinderMesh.new()
					c.top_radius = 0.02
					c.bottom_radius = 0.5
					c.height = 1.0
					c.radial_segments = 14
					m = c
				"tube":
					var c := CylinderMesh.new()
					c.top_radius = 0.42
					c.bottom_radius = 0.5
					c.height = 1.0
					c.radial_segments = 14
					m = c
				"caps":
					var c := CapsuleMesh.new()
					c.radius = 0.5
					c.height = 2.0
					c.radial_segments = 12
					m = c
				_:
					var s := SphereMesh.new()
					s.radial_segments = 20
					s.rings = 12
					m = s
			var A := m.get_mesh_arrays()
			var k := Vector3(p[2][0], p[2][1], p[2][2])
			if p[0] == "caps": k.y *= 0.5
			var b := Basis.from_scale(k)
			if p[0] == "cone" and p[4] == "tail" and k.y > 1.0: b = Basis(Vector3.RIGHT, -PI * 0.5) * b
			if p[0] == "cone" and p[4] == "spin": b = Basis(Vector3.RIGHT, PI) * b if k.x > 0.8 else b
			if p.size() > 6: b = Basis(Vector3(0, 0, 1), p[6]) * b
			var o := Vector3(p[1][0], p[1][1], p[1][2]) - at
			var col := (Color(p[3]) * dye).srgb_to_linear()
			var shines := float(p[5]) if p.size() > 5 else 0.0
			var first := V.size()
			var av: PackedVector3Array = A[Mesh.ARRAY_VERTEX]
			var an: PackedVector3Array = A[Mesh.ARRAY_NORMAL]
			var ni := b.inverse().transposed()
			for i in av.size():
				var v := b * av[i]
				V.append(v + o)
				var n := (ni * an[i]).normalized()
				N.append(n)
				var up := 0.80 + 0.20 * n.y
				C.append(Color(col.r * up, col.g * up, col.b * (up * 0.7 + 0.3), 1.0 - shines))
			for i: int in A[Mesh.ARRAY_INDEX]: I.append(first + i)
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = V
		arr[Mesh.ARRAY_NORMAL] = N
		arr[Mesh.ARRAY_COLOR] = C
		arr[Mesh.ARRAY_INDEX] = I
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		_made[key] = am
		return am

	func _has(c: String) -> bool: return c in ["idle", "walk", "run", "attack", "attack2", "cast", "hit", "death"]
	func _span(c: String) -> float: return {"idle": 2.4, "walk": 0.9, "run": 0.6, "attack": 0.8, "attack2": 0.9, "cast": 1.2, "hit": 0.4, "death": 0.8}.get(c, 1.0)
	func _pose(n: String, u: float, _f: float, dt: float) -> void:
		clock += dt
		now = n
		var s := sin(u * TAU)
		var go_ := 1.0 if n in ["walk", "run"] else 0.0
		# how far it is drawn back, and thrown forward
		var back := 0.0
		var fore := 0.0
		if n in ["attack", "attack2"]:
			back = smoothstep(0.0, 0.40, u) * (1.0 - smoothstep(0.40, 0.48, u))
			fore = smoothstep(0.40, 0.5, u) * (1.0 - smoothstep(0.6, 1.0, u))
		var up := 0.0
		var sq := 1.0
		if soft:
			sq = 1.0 + sin(clock * 3.0) * 0.03 - back * 0.25 + fore * 0.15 + clampf(lift, 0.0, 0.5) * 0.35 - _nudge * 0.15
			if lift <= 0.01 and speed > 0.3: sq -= 0.12
		var tip := -back * 0.22 + fore * 0.35 - _nudge * 0.12
		var roll := 0.0
		if n == "hit": tip -= sin(u * PI) * 0.35
		if n == "death":
			if soft: sq = lerpf(1.0, 0.18, smoothstep(0.0, 1.0, u))
			else: roll = smoothstep(0.0, 1.0, u) * 1.45
		if K.get("hover", 0.0) > 0.0 and n != "death": up += sin(clock * 2.3) * 0.12
		if _hidden > 0.0: up -= _hidden * float(K.tall) * 0.35
		body.position = Vector3(0, up / maxf(0.01, scale.y), fore * 0.35)
		body.rotation = Vector3(tip, 0, roll)
		var k := body.get_meta("k", body.scale.x) as float
		body.set_meta("k", k)
		body.scale = Vector3(k / sqrt(maxf(0.1, sq)), k * sq, k / sqrt(maxf(0.1, sq)))
		for role: String in limbs:
			var q: Node3D = limbs[role]
			match role:
				"wing_l", "wing_r":
					var f := sin(clock * (38.0 if K.id in ["giant_bee"] else 9.0 if n != "death" else 0.0)) * 0.55
					q.rotation = Vector3(0, 0, (f + 0.2) * (1.0 if role == "wing_r" else -1.0))
				"arm_l", "arm_r":
					var g := 1.0 if role == "arm_r" else -1.0
					var a := s * 0.5 * go_ * g
					a -= (back * 2.2 - fore * 0.4) * (1.0 if role == "arm_r" or n == "attack2" else 0.3)
					if n == "cast": a -= 2.0 + sin(clock * 6.0) * 0.15
					q.rotation = Vector3(a, 0, 0)
				"head": q.rotation = Vector3(-back * 0.35 + fore * 0.4 + sin(clock * 1.7) * 0.03, sin(clock * 0.8) * 0.12, 0)
				"tail": q.rotation = Vector3(back * 0.4 - fore * 0.7, sin(clock * 2.1) * 0.18, 0)
				"spin": q.rotation.y += dt * (3.0 + back * 12.0 + (6.0 if n == "cast" else 0.0))
				_:
					if role.begins_with("leg"):
						var i := int(role.get_slice("_", 1))
						q.rotation.x = sin(u * TAU + PI * float((i + i / 2) % 2)) * 0.5 * go_
	func look(flash: float, fade: float, tint: Color) -> void:
		if absf(flash - _was[0]) < 0.01 and absf(fade - _was[1]) < 0.01 and tint == _was[2]: return
		_was = [flash, fade, tint]
		for r_: String in limbs:
			var m: MeshInstance3D = limbs[r_]
			m.set_instance_shader_parameter("flash", flash)
			m.set_instance_shader_parameter("fade", fade)
			m.set_instance_shader_parameter("tint", tint)
			m.transparency = fade if fade < 1.0 else 0.99
	func spot(what: String) -> Variant:
		var r_: String = {"hand_r": "arm_r", "hand_l": "arm_l", "mouth": "head", "weapon": "tail" if limbs.has("tail") and str(K.id).contains("scorpion") else "arm_r"}.get(what, "")
		if not limbs.has(r_): r_ = "head"
		if not limbs.has(r_): return null
		return (limbs[r_] as Node3D).global_position
