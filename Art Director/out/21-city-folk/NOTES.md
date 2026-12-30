# Drop 3q: the crown city's people (Percy, AD, 2026-12-30)

**What:** 18 people of Aurenhal in `out/game/models/folk/`: regent, archmage, city_guard, city_guard_f, warrior_f, mage_m, smith_m, innkeeper_m, villager_m_2, villager_m_3, villager_f_2, villager_f_3, noble_m, noble_f, scholar, gardener, stable_f, bard. Mended from the valley: warrior_m (round soft fur), forester_f (clean hem), beekeeper (one sees the face), mage_f, smith_f, miller (narrower gold borders).
**The idea (mine):** bodies far apart, one small smile each: a duckling on the regent's train, the archmage's rabbit slippers, a guard's shield that is a town gate, a goldfish bowl, a kitten in a pocket, a ship aground in a lady's hair, a tree with a door in it.
**How the game uses them:** meshes `body` and `dye`, five movements each (idle, talk, walk, work, sit). At most 11,500 triangles. `dye` is nearly white and is tinted by multiplying.

```
id              dyed cloth                                   tint
--------------- -------------------------------------------- ------------------------------------------------
THE VALLEY (Hearthglade, Millbrook)
forester_m      shirt and rolled sleeves under the waistcoat Odrin #e8c878; Hask game #5d7a4a
forester_f      tunic, its short skirt and sleeves           #e8b45a (Junia)
herb_woman      apron with the flower pocket                 white
innkeeper_f     great apron with its bib                     white (Dovey); Rosa game #c8803c; for a cool place #9fc8c0
merchant_m      long coat with sleeves                       Pim game #7a4a8c; untinted #4f8fb0
merchant_f      long coat with sleeves                       Ellery game #4f8a86; untinted #b0486a
warrior_m       cloak                                        Brannoc #8a3a34; Kester game #8a5a3a
child_m         cape made of a blanket                       Fenno #d9483c; the others: game
mage_f          robe and wide sleeves                        Ilsabet #7a68d0; Linnet game #5a6fc0
child_f         apron of the dress                           white (Posy); the others: game
smith_f         shirt with short sleeves                     #e0a060 (Bergit); Greta #6f8fb8
miller          smock and sleeves                            white (it is the flour)
beekeeper       smock and sleeves                            white
elder_m         shirt under the knitted waistcoat            white; Basim game #b0703a
villager_m_1    shirt under the dungarees                    #f0d8a0 (Wilhelm); Nox game #3a3a5a is very dark: #6a6aa0 keeps the folds
villager_f_1    skirt                                        Hettie game #b8506a; untinted #5f9ad0

THE CITY (Aurenhal)
regent          gown and wide sleeves                        white (white and turquoise is hers)
archmage        the robe that shows in the open coat         white; or pale gold #ffe2a0
city_guard      tunic: skirt and sleeves under the tabard    white at the gates; Rufus, of the plaza #a8c4ff
city_guard_f    tunic: skirt and upper sleeves               white at the gates; Petronel, of the plaza #a8c4ff
warrior_f       long coat with sleeves                       Roswitha game #b03a3a; Jorun #2f8f7a; the others: game
mage_m          robe and wide sleeves                        Emrys game #d07a3a; lighter and better by the glass: #f0b050
smith_m         sleeveless shirt                             Osric #f0d8b0; Gareth #8fae6a; Marlo #7ab0d8; Gorse #b0b070
innkeeper_m     nightshirt                                   white (Humphrey); Fadil game #c0503a.   tall .94
villager_m_2    shirt with full sleeves                      white (Jot).   tall .9 as in the game
villager_m_3    baker's jacket                               white; game #d8c090 does as well
villager_f_2    skirt                                        Marigold #8a3a5a; Gilly game #4a7a9a; Esme game #8a8aa0
villager_f_3    skirt with its flounces                      Gwendolyn #4fa8a0; Primula, Ada, Cordelia: game
noble_m         short cloak                                  #f0a838
noble_f         over-gown and sleeves                        #f09ab4
scholar         stole, both ends                             white
gardener        shirt and rolled sleeves                     white
stable_f        shirt and rolled sleeves                     white; or #ffe0a0
bard            short cape                                   Lysander #2f9f98; Eyvind game #4a6a9a
```

**Weak:** the regent must not play `work`: her train lifts off the ground. warrior_f is plain without a tint. villager_m_2 and stable_f have the plainest outlines. The gardener's face is too dark and is being mended.
**Not tested:** nothing seen in the game: tints, heights, wide gowns in doors and on stairs, many people at once. Spears and tools sit on back, hip or shoulder, not in the hand.
**Origin:** made here by script (`tools/zite/make/folk/`), movements from the starter's own set.
