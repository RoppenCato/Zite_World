class_name Heard
extends RefCounted
## Everything heard of the fight, in one place: which of Melvin's sounds (Sound Director/out/drop-1-spells-and-steel/NOTES.md) goes with what. Whoever does a deed asks for "<ability>_cast", "_go", "_hit"; here it finds its name.
##   Heard.play("w_charge_cast", null, 1.0, 1.0, "swish")      null: with himself, or a place; the last one is heard while there is no other
##   Heard.met(unit)                         flesh wood stone armour slime bone ghost: what a blade meets there
##   Heard.on("m_blizzard_loop", 0.8, at)    goes on until it was taken off as often as it was put on: Heard.off("m_blizzard_loop")

## A name asked for -> what is heard. A name that is not here: itself, or without its _cast or _go (a deed that is done at once has one sound).
const LIKE := {
	"m_wand_cast": "m_wand", "m_meteor_fly": "m_meteor_fall", "m_crystal_tomb_hit": "m_crystal_tomb_end", "m_chain_lightning_go": "m_thunderbolt_go", "m_cinderbrand_hit": "m_cinderbrand", "m_hush_hit": "m_hush", "m_wildfire_hit": "m_wildfire",
	"m_discharge_hit": "m_discharge", "m_phoenix_rise": "m_phoenix_end", "m_ice_lance_hit": "m_frostbolt_hit", "conflagration": "m_wildfire", "flashover": "m_discharge", "rime_mirror": "m_frost_ring", "absolute_zero": "shatter", "thundering_hit": "proc_thundering",
	"dive_in": "water_dive", "dive_out": "water_rise", "breath_low": "water_low", "hero_gasp": "water_breath",
	"potion": "potion_drink", "elixir": "elixir_drink", "w_earthshaker_cast": "swing_heavy", "w_earthshaker_hit": "w_earthshaker", "w_faultline_cast": "swing_heavy", "w_faultline_hit": "w_faultline", "hot_streak": "static_full", "volley_hit": "arrow_hit", "zite_wave": "m_kindled_mind"}
const RACES := {"slime": "slime", "undead": "bone", "elemental": "stone", "construct": "stone", "plant": "wood", "shadow": "ghost"}
## Those whose race says it wrongly.
const MADE := {"dummy": "wood", "mummy": "flesh", "mummy_priest": "flesh", "drowned_dead": "flesh", "frost_wraith": "ghost", "dark_knight": "armour", "sand_spirit": "ghost", "water_elemental": "slime", "forest_sprite": "wood", "stone_golem": "stone"}
const TICK := {"fire": "burn_tick", "nature": "poison_tick", "frost": "", "physical": "bleed_tick"}

static var _on := {}                       ## what goes on -> how many hold it
static var _flies := {}                    ## the same for what flies by
static var _cry := 0.0
static var _hears := false
static var _tick_t := 0.0

static func start() -> void:
	quiet()
	_cry = 0.0
	_tick_t = 0.0
	if _hears: return
	_hears = true
	Bus.it.hit.connect(_hit)
	Bus.it.healed.connect(func(_s: Unit, d: Unit, n: float, how: Dictionary) -> void: if d == Combat.hero and not how.dot and n > d.hp_max * 0.03: Snd.play("heal", 0.8))
	Bus.it.aura_on.connect(_laid)
	Bus.it.cast_broken.connect(func(u: Unit, _id: String, why: String) -> void: if why != "let go": Snd.at("cast_break", u.chest(), 0.9 if why == "broken" else 0.5))

## Nothing goes on any more.
static func quiet() -> void:
	for n: String in _on: Snd.bed(n, 0.0)
	for n: String in _flies: Snd.cut(n)
	_on = {}
	_flies = {}

static func sex() -> String: return "f" if str(Sheet.look.get("sex", "m")) == "f" else "m"

static func name_of(n: String, meanwhile := "") -> String:
	if LIKE.has(n) and Snd.has(LIKE[n]): return LIKE[n]
	if Snd.has(n): return n
	for end: String in ["_cast", "_go"]: if n.ends_with(end) and Snd.has(n.trim_suffix(end)): return n.trim_suffix(end)
	return meanwhile if meanwhile else n

static func play(n: String, at: Variant = null, loud := 1.0, pitch := 1.0, meanwhile := "") -> void:
	n = name_of(n, meanwhile)
	if at == null: Snd.play(n, loud, pitch * randf_range(0.96, 1.05))
	else: Snd.at(n, at, loud, pitch * randf_range(0.96, 1.05))

static func on(n: String, loud := 1.0, at: Variant = null) -> void:
	_on[n] = int(_on.get(n, 0)) + 1
	Snd.bed(n, loud, at)
static func off(n: String) -> void:
	if not _on.has(n): return
	_on[n] -= 1
	if _on[n] > 0: return
	_on.erase(n)
	Snd.bed(n, 0.0)

## A bolt on its way: its sound goes on until it is there.
static func flies(n: String, from: Vector3, secs: float) -> void:
	if not Snd.has(n): return
	_flies[n] = int(_flies.get(n, 0)) + 1
	if _flies[n] == 1: Snd.at(n, from, 0.8)
	Combat.later(secs, func() -> void:
		if not _flies.has(n): return
		_flies[n] -= 1
		if _flies[n] > 0: return
		_flies.erase(n)
		Snd.cut(n, 0.06))

static func met(u: Unit) -> String:
	if u == Combat.hero: return "armour" if Sheet.cls == "warrior" else "flesh"
	if MADE.has(u.id): return MADE[u.id]
	return str(RACES.get(u.race, "flesh"))

## His blade goes through the air. lands: seconds until it meets, as Moves.play gives them: its sound begins so that it is loudest just before, and a slower blow is lower.
## What he holds (Hero.arms) -> its sound, when that is loudest, and when a plain blow with it lands (Melvin, SD, 2026-12-31: drop 17).
const SWINGS := {"sword": ["swing_light", 0.07, 0.15], "axe": ["swing_blunt", 0.09, 0.15], "mace": ["swing_blunt", 0.09, 0.17], "greatsword": ["swing_heavy", 0.11, 0.19], "greataxe": ["swing_great", 0.17, 0.29], "greatmace": ["swing_great", 0.17, 0.32]}
## What it says on a body; a sword and all else: strike_flesh.
const BITES := {"axe": "strike_flesh_axe", "mace": "strike_flesh_mace", "greatsword": "strike_flesh_heavy", "greataxe": "strike_flesh_heavy", "greatmace": "strike_flesh_maul"}
## What strikes all round again and again: only its own short sound for each, not the whole blow of the weapon twice every half second (Melvin, SD, 2026-12-31: drop 18).
const WHIRLS := ["w_bladestorm", "w_steelstorm"]
## His other hand: the same sounds, softer and a little higher, so that the ear tells the two apart.
const OFF := [0.6, 1.07]
static func swing(loud := 0.8, lands := 0.0, off := false) -> void:
	var S: Array = SWINGS.get(Hero.it.arms_l if off else Hero.it.arms, SWINGS.sword)
	var pitch := clampf(float(S[2]) / lands, 0.85, 1.12) if lands > 0.0 else 1.0
	if lands > float(S[2]) * 1.2: loud *= 1.25      # the third of a row, with all of him behind it
	var wait := lands - 0.035 - float(S[1]) / pitch      # a hair before the hit, or the hit hides it
	if off:
		loud *= OFF[0]
		pitch *= OFF[1]
	if wait < 0.02: play(S[0], null, loud, pitch, "swish")
	else: Combat.later(wait, func() -> void: play(S[0], null, loud, pitch, "swish"))

## A blow has met somebody (Feel.hit: not for burns). The ability's own sound, what the blade meets under it, and the crit on top.
static func blow(u: Unit, how: Dictionary, at: Vector3, mine: bool) -> void:
	var id := str(how.id)
	if id == "m_wand" and mine and Hero.it.grip == "staff": id = "m_staff"
	var among := int(how.get("among", 0))
	var loud := (1.0 if mine else 0.7) * (1.0 if among == 0 else 0.6)
	var whirls := id in WHIRLS and Snd.has(id + "_hit")
	if whirls:      # one of a beat after the other, or the ear takes them for one
		if among < 4: Combat.later(0.035 * among, func() -> void: play(id + "_hit", at, loud))
	elif how.school == "physical":
		if among < 2:
			var m := met(u)
			if how.get("off"): loud *= OFF[0]
			play(BITES.get(Hero.it.arms_l if how.get("off") else Hero.it.arms, "strike_flesh") if m == "flesh" and mine else "strike_" + m, at, loud, OFF[1] if how.get("off") else 1.0, "hit")
			var own := id + "_foe" if Snd.has(id + "_foe") else id + "_hit" if Snd.has(id + "_hit") else id      # _foe: where _hit is the whole of it, once (Faultline)
			if id != "swing" and Snd.has(own) and not how.get("heard"): play(own, at, loud)
	elif among < 3:
		var own := name_of(id + "_hit")
		if Snd.has(own) and not (among > 0 and own == LIKE.get(id + "_hit", "")): play(own, at, loud)
	if how.crit and among < 2: play("crit", at, (0.45 if whirls else 0.85) * loud)

static func _hit(_src: Unit, dst: Unit, n: float, how: Dictionary) -> void:
	var him := dst == Combat.hero
	if how.miss: return play("dodge" if him else "miss", dst.chest(), 0.8)
	if how.dot:
		var t: String = TICK.get(how.school, "")
		if t and n > 0.0 and Combat.clock - _tick_t > 0.14:
			_tick_t = Combat.clock
			play(t, dst.chest(), 0.5)
		return
	if float(how.absorbed) > 0.0: play("ward_hit", dst.chest(), 0.8)
	if not him: return
	if float(how.blocked) > 0.0: play("shield_block", null, 0.9, 1.0, "block")
	elif n > 0.0 and how.school == "physical": play("struck_plate" if met(dst) == "armour" else "struck_cloth", dst.chest(), 0.7)
	if n > dst.hp_max * 0.05 and Combat.clock - _cry > (1.1 if n > dst.hp_max * 0.12 else 7.0) and not dst.dead:      # a hard blow always, the many small ones now and then
		_cry = Combat.clock
		play("hero_%s_hurt" % sex(), null, 0.8)

static func _laid(u: Unit, a: Dictionary) -> void:
	if not a.get("bad"): return
	var n := "frozen" if a.get("frozen") else "dazed" if a.get("stun") else "silenced" if a.get("silence") else "slowed" if a.has("slow") and u == Combat.hero else ""
	if n: play(n, u.chest(), 0.7)
