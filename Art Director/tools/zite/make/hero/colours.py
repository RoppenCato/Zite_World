"""The colours the game multiplies on (plain Python): writes out/game/models/hero/colours.json and prints them. A tone is reckoned so that skin's or hair's own light paint, multiplied, gives the colour wanted."""
import json, os
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')); hx = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4; srgb = lambda c: c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
def tone(want, base): return '#' + ''.join('%02x' % round(255 * min(1, srgb(min(1, lin(a) / lin(b))))) for a, b in zip(hx(want), hx(base)))
SKIN = [('porcelain', '#fbe0d0'), ('fair', '#f6cfb3'), ('peach', '#eabf9f'), ('golden', '#d9a981'), ('tan', '#bf8d66'), ('bronze', '#9a694b'), ('brown', '#7d4c34'), ('deep', '#5a3529')]
HAIR = [('raven', '#2e2b40'), ('dark brown', '#4b2f28'), ('chestnut', '#7b4a30'), ('auburn', '#9c4428'), ('copper', '#d0622c'), ('honey', '#bd8646'), ('gold', '#eabd62'), ('platinum', '#f6e6c4'), ('silver', '#c3c9d8'), ('moon violet', '#8f6cc4')]
EYES = [('sky', '#4f9fd8'), ('deep blue', '#3566c4'), ('leaf', '#55ad5c'), ('teal', '#2fb0a6'), ('hazel', '#a9793a'), ('brown', '#7c4a30'), ('amber', '#e09a30'), ('violet', '#9566dc')]
out = {'how': 'sRGB hex, multiplied in linear light (Godot: Color(hex) as source_color). skin: body, face_n. hair: hair_n, beard_n, brows_n. eyes: iris_n. never: eyes_n, under', 'skin': [{'name': n, 'multiply': tone(c, '#f7dcc9')} for n, c in SKIN], 'hair': [{'name': n, 'multiply': tone(c, '#d6ccbf')} for n, c in HAIR], 'eyes': [{'name': n, 'multiply': c} for n, c in EYES]}
json.dump(out, open(os.path.join(R, 'out', 'game', 'models', 'hero', 'colours.json'), 'w'), indent=1)
for k in ('skin', 'hair', 'eyes'): print(k, ' '.join('%s %s' % (q['name'], q['multiply']) for q in out[k]))
