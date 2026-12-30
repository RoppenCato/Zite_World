"""A long sheet of look.py clips cut into pages of two columns: python pages.py sheet.png rowheight rows out_prefix"""
import sys; from PIL import Image
a = Image.open(sys.argv[1]); h, n, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; R = round(a.height / h); hh = a.height / R; k = 0
while k * 2 * n < R:
    p = Image.new('RGB', (a.width * 2, int(hh * n)))
    for c in (0, 1): y = (k * 2 + c) * n * hh; p.paste(a.crop((0, int(y), a.width, int(min(a.height, y + n * hh)))), (a.width * c, 0))
    p.save('%s%d.png' % (o, k + 1)); k += 1
print(k, 'pages', R, 'rows', hh)
