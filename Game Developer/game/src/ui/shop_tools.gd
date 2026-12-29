class_name UiShopTools
## What is paid at the stall that is open (shop.gd).

static func now() -> Dictionary:
	var w: Variant = Ui.get_panel("shop").what
	return w if w else {}

static func price(q: Dictionary) -> int: return int(q.get("cost", q.get("price", 1)))
static func gives(q: Dictionary) -> int: return maxi(1, roundi(float(q.get("price", 1)) * float(now().get("buys", 0.4))))

static func buy(i: int) -> void:
	var s: Dictionary = now().sells[i]
	var q := Bag.row(s)
	if s.get("n", 1) == 0: return
	if Bag.coins < price(q): return Ui.say("You cannot pay for it", "bad")
	var one := s.duplicate(true)
	one.erase("cost")
	one.n = 1
	if Bag.give(one, 1, false): return Ui.say("The bag is full", "bad")
	Bag.pay(price(q))
	Snd.play("coins", 0.7)
	if s.has("n"): s.n = int(s.n) - 1

static func sell(i: int) -> void:
	var q := Bag.row(Bag.places[i])
	if q.is_empty(): return
	if float(q.get("price", 0)) <= 0.0 or float(now().get("buys", 0.4)) <= 0.0: return Ui.say("Nobody here wants it", "bad")
	Bag.coins += gives(q)
	Snd.play("coin", 0.7)
	var p := Bag.places[i]
	p.n = int(p.get("n", 1)) - 1
	if p.n <= 0: Bag.places[i] = {}
	Bag.tell.changed.emit()
