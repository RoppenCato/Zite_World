# Drop 3x: the people of the far lands (Percy, AD, 2026-12-30)

**What:** 23 people in `out/game/models/folk/`: lantern_m, lantern_f, tree_speaker (Moonwhisper); dwarf_m, dwarf_f, dwarf_smith, dwarf_lady (the mountains); desert_f, desert_trader, desert_guard; marsh_m, marsh_f, marsh_elder; north_m, north_f, north_chief; elder_f; sailor_m, sailor_f, lightkeeper; lastlight_m, lastlight_f; ghost. With these all 57 kinds of townspeople exist.
**The ideas (mine):** each land has a way of dressing one knows from thirty metres: moths and mushrooms in the enchanted wood, dwarves as broad as they are high, straw and cattails in the marsh, quilts and painted flowers in the snow, stars at the last light. Small smiles: a chick on a miner's head, a trader who carries his shop and his sunshade on his back, a chief with candles in her crown, a ghost whose hat has not noticed.
**How the game uses them:** as the others: meshes `body` and `dye`, movements idle, talk, walk, work, sit; also tend and sit_ground, and most have idle_look, listen, greet, bless, drink, sit_drink, jog and run. 10,100 to 11,450 triangles.
- **Size is in the file:** dwarves about 1.4 m, the two old women 1.5, north_chief 1.97, marsh_m 2.0. Their rows must not get `tall`.
- **The ghost** floats when he stands and glides when he walks. Never tint him. The game makes him half transparent on top of his own shine: look at him by night.

| What `work` is | Who |
| --- | --- |
| tends something | lantern_m, dwarf_f, marsh_m, north_f, elder_f, lightkeeper |
| busy with the hands | lantern_f, dwarf_lady, marsh_f, sailor_m, sailor_f |
| stirs a pot | desert_f, north_chief |
| magic | tree_speaker, lastlight_f |
| keeps watch | desert_guard, lastlight_m |
| mines, hammers, waves | dwarf_m, dwarf_smith, desert_trader |
| throws, chops, bows | marsh_elder, north_m, ghost |

**The cloth that takes a tint**

```
id             what the dye is                              suggested tint     rows that have a tint already
lantern_m      tunic and sleeves                            #48507e dusk blue  Orin Nightjar #48507e
lantern_f      puffed sleeves, blouse, long skirt           none for Thessaly  Bettany Spindle #9a5aa0
tree_speaker   the sleeves of his shirt                     #b8a878 moss straw
dwarf_m        shirt, sleeves, its tail                     #9a6a3a ochre      Ottar Flint #9a6a3a, Stig Ironlap #8a3a3a
dwarf_f        puffed sleeves and skirt                     #c05a9a rose       Perla Quartz #c05a9a, Embla Ropes #4a7aa0, Nanna Sootwell #7a4ab0
dwarf_smith    shirt and short sleeves                      #d8c0a0 sooty linen
dwarf_lady     ruff's blouse and puffed shoulders           none (cream)
desert_f       robe and wide sleeves                        none for Zahira    Nadira Quill #7a4a9a
desert_trader  long coat and wide sleeves                   none for Tariq     Omri Vial #3a7aa0
desert_guard   sleeves and breeches                         #e8c890 sand
marsh_m        shirt and rolled sleeves                     #c8d0a0 pale reed  Bartholomew Wade #5a6a4a
marsh_f        sleeves and apron                            none for Moira     Lorna Net #8a5a3a
marsh_elder    sleeves and apron                            #f0e0b0 butter
north_m        under-robe (seen in the coat's opening), breeches, crown of the hat   #7a6a5a brown   Torvald Twofur #7a6a5a, Kettil Sledge #5a5a8a (the coat itself is ochre, painted)
north_f        quilted cape with painted flowers            none (white)
north_chief    sleeves and the painted apron                none (white)
elder_f        skirt                                        #b8a0d0 lilac grey
sailor_m       wide trousers                                none (white)
sailor_f       long coat and sleeves                        none for Philippa  Bess Goodwater #8a3a4a
lightkeeper    the thick neck of his jersey                 none (cream)
lastlight_m    tunic and sleeves                            #b0a8d8 pale violet  Hollis Grey #4a4a5a
lastlight_f    wide sleeves and the panel before            none (cream)
ghost          tailcoat                                     never: he is painted, not cream; a tint makes him dark
Not to be tinted: skin, hair, everything in `body`.
```

**Weak:** the dwarves' beards and plaits go through their arms in some movements; tree_speaker's moss brushes his head when he sits; north_chief's cloak is stiff when she sits; lastlight_m and lastlight_f have the quietest outlines.
**Not tested:** nothing seen in the game; each movement looked at in one moment only; not seen by night.
**Origin:** made here by script (`tools/zite/make/folk2/`); movements from the starter's own set.
