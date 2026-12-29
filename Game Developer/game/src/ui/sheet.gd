extends UiPanel
## His own page.

func make() -> void:
	heading = "Hero"
	wide = 430.0
	side = 0.0
	pauses = false
	dark = 0.0
	put(UiHero.new())
