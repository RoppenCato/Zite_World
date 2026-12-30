# The look of Zite World

Written by Percy, AD, 2026-12-30. Robin asked not to be asked: "You dont have to ask me once you have decided. Use the images as inspiration. It should not look like my 3D survival game. It should be magic and wonderous." (Robin, 2026-12-30). So what is here is chosen (Roland, GD's sentence and mine) and stands until Robin says otherwise. How it is made: `tools\zite\README.md`.

## The sentence
**A painted storybook of light.** Saturated, luminous colour; big soft shapes with clear outlines; warm sun and violet-blue shade; plants, crystals and runes that glow. No ink line, no grey-brown realism.

## The look
- **Colour.** Two neighbours and one opposite accent for each thing. Shade never goes to black or grey: it goes to violet and blue; light goes to warm yellow. Painted into the corners' colours by `zw.finish()`, softly, so that the game's own sun and shade still do the most.
- **Shape.** Chunky and exaggerated: thick is thicker, thin is thinner. One great mass, a few middle ones that break the outline, few small.
- **Figures.** The hero is about 6.3 heads high: a larger head, larger hands and feet than life, an expressive face; not a child, not a doll. Mobs are freer: a goblin is three heads high.
- **Things that glow** have a colour's alpha under 1. Something glows on most things; it is the game's signature: rune, crystal, eye, sap, lantern.
- **Leaves** are brush strokes laid over dark soft hearts; the whole crown takes the light as one form.
- **Stone** is hewn in broad planes, violet in the shade, moss on top. **Wood** has a broad foot, a twist, light streaks. **Metal** is painted: dark in the turn, one clear light.
- **Places** each have their own light and pair of colours (`design.md`, 2): sunblossom fresh green, pink and gold; moonwhisper violet, teal and pink glow; dragonspine purple rock, white, pink crystal; the crownlands white, turquoise and gold; goldsands amber, coral and lapis; mistveil green-gold and black water; frostfang white, cyan and pink; stormcoast slate, sea green and coral; evernight indigo, violet and starlight.

## The eye and the size
Behind and above the hero, 6 to 20 metres off, at 3440 x 1440 and 1600 x 900: the hero is a fifth of the picture's height, a mob less. Shapes must read there. Judged with `look.py` until it has been seen in the game.

## The check
1. In black alone: who is it, and where does it look? 2. Is there one thing one remembers? 3. Is any part grey, black or muddy? 4. From behind and below: does anything float or go through? 5. In every movement: does the blow read as a shape? 6. On a sheet with its neighbours: is it another outline? 7. Would it look at home beside the goblin, the oak and the crystal of `tools\zite\make\examples`?
