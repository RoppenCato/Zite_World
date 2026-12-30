class_name Trade
extends RefCounted
## The stalls: what is laid out, buying, selling, buying back; and the stables. Owner: Dale. Who has what: data/shops.json. The board shows Trade.now and calls what stands here; each deed gives why not, or "".

const MOUNTS := ["mount_moonstag", "mount_emberlion"]      ## what the stables sell; the price: data/goods.json

static var now := {}                 ## the open stall: {"npc", "title", "words", "sells": [{"item", "cost", "why", "mount"?}], "back": [{"item", "n", "cost"}]}
static var back: Array = []          ## all that he sold in this town, the last of it first: it can be had again until he leaves the town
static var _hears := false

static func start() -> void:
	now = {}
	back = []
	if _hears: return
	_hears = true
	Bus.it.hub.connect(func(_id: String) -> void: back.clear())

static func open(who: String) -> void:
	var r := Folk.who(who)
	var s: Dictionary = Data.table("shops").get(r.get("shop", ""), {})
	now = {"npc": who, "title": s.get("title", r.get("name", "")), "words": s.get("words", "") if has_for_him(who) else "Nothing here would fit you. But I buy, and I pay at once.", "sells": wares(s), "back": back}
	Ui.shop(now)

## Whether a stall has anything for his class: a tailor's robes are nothing for a warrior, and are not offered to him; he may sell there all the same.
static func has_for_him(who: String) -> bool: return Data.table("shops").get(Folk.who(who).get("shop", ""), {}).get("for", Sheet.cls) == Sheet.cls

const SCROLLS := ["might", "fortune", "heart", "vigour", "stone", "wind"]
const STRENGTHS := ["sure", "bold", "mad"]

## What is laid out for him: nothing that his class can never use, and what he can use now before what is still to come (Vera's walk as a stranger).
static func wares(s: Dictionary) -> Array:
	var l := _all(s).filter(func(w: Dictionary) -> bool: return w.item.cls == "" or w.item.cls == Sheet.cls)
	return l.filter(func(w: Dictionary) -> bool: return w.why == "") + l.filter(func(w: Dictionary) -> bool: return w.why != "")

static func _all(s: Dictionary) -> Array:
	var o := []
	if s.has("scrolls"):
		var z := size(s.scrolls)
		for h: String in STRENGTHS: for k: String in SCROLLS: o.append(_ware(Items.make("scroll_%s_%s_%d" % [k, h, z])))
	for id: String in s.get("sells", []): o.append(_ware(Items.make(id)))
	var tier := best(s.get("tiers", []))
	if tier >= 0:
		var cls: String = s.get("for", Sheet.cls)
		if s.get("arms", false):
			for k: String in ["sword", "axe", "mace", "greatsword", "greataxe", "greatmace", "shield"] if Sheet.cls == "warrior" else ["staff", "wand", "orb"]: o.append(_ware(Items.make("%s_%02d" % [k, tier])))
		if s.get("armour", false):
			for k: String in ["head", "shoulders", "chest", "hands", "legs", "feet"]: o.append(_ware(Items.make("%s_%s_%02d" % [cls, k, tier])))
	return o

## The best tier of these that he can wear, else the least; -1: none.
static func best(tiers: Array) -> int:
	var t := -1
	for q: Variant in tiers: if t < 0 or Items.tier_level(int(q)) <= Sheet.level: t = int(q)
	return t

## The largest size of scrolls that is for his level, else the least of these: as large as the potions of that size.
static func size(sizes: Array) -> int:
	var z := int(sizes[0])
	for q: Variant in sizes: if int(Items.make("potion_health_%d" % int(q)).level) <= Sheet.level: z = maxi(z, int(q))
	return z

static func _ware(i: Dictionary) -> Dictionary:
	return {"item": i, "cost": Items.price(i), "why": Sheet.why_not(i)}

static func buy(i: int, n := 1) -> String:
	if now.is_empty() or i < 0 or i >= now.sells.size(): return "It is gone"
	var w: Dictionary = now.sells[i]
	if w.has("mount"): return Mounts.buy(w)
	return _so(Sheet.buy(w.item.duplicate(true), n, int(w.cost)))

static func sell(bag_place: int, n := -1) -> String:
	if bag_place < 0 or bag_place >= Sheet.bag.size() or Sheet.bag[bag_place].is_empty(): return "There is nothing"
	if _over(bag_place, n) <= 0: return _no("Nobody would pay for that")
	Snd.play("ui_sell")
	return ""

## Many places of the bag at once, with one sound; what they brought.
static func sell_all(places: Array) -> int:
	var got := 0
	for i: int in places: got += _over(i)
	if got: Snd.play("ui_sell")
	return got

static func _over(bag_place: int, n := -1) -> int:
	var p: Dictionary = Sheet.bag[bag_place]
	var item: Dictionary = p.item
	var m := int(p.n) if n < 1 else mini(n, int(p.n))
	var got := Sheet.sell(bag_place, m)
	if got > 0: back.push_front({"item": item, "n": m, "cost": got})
	return got

static func buy_back(i: int) -> String:
	if i < 0 or i >= back.size(): return "It is gone"
	var w: Dictionary = back[i]
	if Sheet.coins < int(w.cost): return _no("Not enough coins")
	var why := _so(Sheet.buy(w.item, int(w.n), 0))
	if why: return why
	Sheet.gain_coins(-int(w.cost))
	back.remove_at(i)
	return ""

static func stable(who: String) -> void:
	var l := []
	for id: String in MOUNTS:
		var i := Items.make(id)
		l.append({"item": i, "cost": Items.price(i), "why": "He is yours already" if Mounts.owned.has(id) else Sheet.why_not(i), "mount": id})
	now = {"npc": who, "title": "The Stables of Aurenhal", "words": "They choose you as well, you know.", "sells": l, "back": back}
	Ui.shop(now)

static func _so(why: String) -> String:
	if why: return _no(why)
	Snd.play("ui_buy")
	return ""
static func _no(why: String) -> String:
	Bus.it.refused.emit(why)
	return why
