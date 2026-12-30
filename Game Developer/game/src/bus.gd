class_name Bus
extends RefCounted
## What happens in the game, told to whoever listens: `Bus.it.felled.connect(func(u, by): ...)`. Whoever does a thing tells it here once; nobody calls the other parts directly for it.
## Owner: Roland, GD. A new signal is a line here; none is ever renamed.

static var it := Bus.new()

# ---- fighting (told by src/combat)
signal hit(src: Unit, dst: Unit, amount: float, how: Dictionary)      ## how: {"id": ability id or "swing", "school": "physical fire frost thunder nature shadow holy", "crit": bool, "dot": bool, "blocked": float, "absorbed": float, "miss": bool}
signal healed(src: Unit, dst: Unit, amount: float, how: Dictionary)
signal felled(unit: Unit, by: Unit)                                    ## anybody falls, the hero too
signal rose                                                            ## the hero stands again
signal target_changed(unit: Unit)                                      ## the hero's target; null: none
signal cast_began(unit: Unit, id: String, seconds: float)
signal cast_done(unit: Unit, id: String)
signal cast_broken(unit: Unit, id: String, why: String)                ## "moved", "broken" (somebody broke it), "let go"
signal used(id: String)                                                ## the hero used an ability, trinket or potion
signal refused(why: String)                                            ## he could not: "Not enough rage", "Too far away", "Not ready yet" ...
signal aura_on(unit: Unit, aura: Dictionary)
signal aura_off(unit: Unit, aura: Dictionary)
signal fight_began
signal fight_ended
signal boss_began(unit: Unit)
signal boss_act(unit: Unit, act: int)                                  ## it changes: the second act, the third
signal boss_ended(unit: Unit, won: bool)

# ---- the hero grows (told by src/rules/sheet.gd)
signal made                                                            ## a new hero stands, or one was loaded: read everything anew
signal xp(n: int, why: String)
signal level_up(level: int)
signal learned(id: String, rank: int)
signal talents_changed
signal stats_changed
signal got(item: Dictionary, n: int)
signal crafted(item: Dictionary)                                        ## a smith, a tailor, a scribe has made him something
signal scrolled(item: Dictionary, took: bool)                           ## a scroll was laid on a piece: did it take
signal bags_changed                                                     ## a bag was hung on a peg or taken off
signal lost(item: Dictionary, n: int)
signal worn(slot: String, item: Dictionary)                            ## {} taken off
signal coins(n: int, all: int)
signal bar_changed

# ---- the world and its people (told by src/world and src/folk)
signal zone(id: String)
signal area(id: String)                                                ## "" when he left it
signal hub(id: String)                                                 ## "" when he left it
signal quest(id: String, state: String)                                ## "taken", "step", "ready", "done", "dropped"
signal waystone(id: String)
signal mounted(id: String)                                             ## "" when he got off
