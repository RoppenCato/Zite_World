"""The pictures of the Book of Beasts out of the raw ones the game takes of itself:
    T=600 MOST=580 sh tools/play.sh beast_pics C:/raw            every creature, or who=green_slime,skarn
    python tools/ui/beasts.py C:/raw [sheet=C:/sheet.png]        trimmed, half as large, into game/ui/beasts/<id>.webp, and what is known of each into frames.json
    W=1280 H=720 T=500 MOST=480 sh tools/play.sh beast_pics C:/raw lands=all clock=10 weather=clear  and  python tools/ui/beasts.py C:/raw lands       a view of each land (VIEWS: the one chosen), laid into the mist: land_<id>.webp
What comes out of the game is multiplied by its own alpha in linear light: here it is made whole again, or every edge would be dark. Owner: Vera."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game/ui/beasts/")
VIEWS = {"sunblossom": 2, "moonwhisper": 2, "dragonspine": 1, "goldsands": 5, "mistveil": 4, "frostfang": 5, "stormcoast": 5, "evernight": 0}
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)


def keep(im, name, **how):
    """The file, and beside it the wish that Godot makes the smaller sizes of it: they are drawn at a third as well."""
    im.save(TO + name + ".webp", method=6, **how)
    f = TO + name + ".webp.import"
    if not os.path.exists(f): open(f, "w", newline="\n").write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\nmipmaps/generate=true\ndetect_3d/compress_to=0\n')
    return os.path.getsize(TO + name + ".webp")


def creature(f, big):
    a = np.asarray(Image.open(f).convert("RGBA")).astype(np.float32) / 255
    n = a.shape[0]
    a[..., :3] = lin(a[..., :3])
    e = a[..., 3]
    if max(e[0].max(), e[-1].max(), e[:, 0].max(), e[:, -1].max()) > .03: print("!! cut off by the edge of its picture:", f)
    ys, xs = np.nonzero(e > .02)
    x0, x1, y0, y1 = max(0, xs.min() - 6), min(n, xs.max() + 7), max(0, ys.min() - 6), min(n, ys.max() + 7)
    a = a[y0:y1, x0:x1]
    k = min(1.0, big / max(a.shape[:2]))
    size = (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k)))
    b = np.stack([np.asarray(Image.fromarray(a[..., i], "F").resize(size, Image.LANCZOS)) for i in range(4)], -1)
    al = np.clip(b[..., 3:], 0, 1)
    rgb = enc(np.clip(b[..., :3] / np.maximum(al, .02), 0, 1))
    im = Image.fromarray((np.concatenate([rgb, al], -1) * 255 + .5).astype(np.uint8), "RGBA")
    return im, [round(v / n, 5) for v in (x0, y0, x1, y1)]


def lands(raw):
    for land, n in VIEWS.items():
        f = "%s/land_%s_view_%d.png" % (raw, land, n)
        if not os.path.exists(f): continue
        im = Image.open(f).convert("RGB")
        w = 1280
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        h = round(w * 576 / 1186)
        y = round((im.height - h) * .42)
        im = im.crop((0, y, w, y + h))
        soft = im.filter(ImageFilter.GaussianBlur(5))
        a = np.asarray(soft).astype(np.float32) / 255
        mean = a.reshape(-1, 3).mean(0)
        t = np.linspace(0, 1, h)[:, None, None]
        g = a.mean(-1, keepdims=True)
        a = np.clip(g + (a - g) * 1.30 + .03, 0, 1)
        mist = np.clip(mean.mean() + (mean - mean.mean()) * 1.5 + np.array([.13, .14, .20]), 0, 1)
        a = a * (1 - (.12 + .46 * t ** .8)) + mist * (.12 + .46 * t ** .8)      # the lower, the deeper in the mist
        xx = np.linspace(-1, 1, w)[None, :, None]
        a *= 1 - .17 * np.clip(np.abs(xx) ** 3 * .8 + (t - .5) ** 2 * .9, 0, 1)
        print(land, "%d KB" % (keep(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), "land_" + land, quality=82) // 1024))


def main():
    raw = sys.argv[1].rstrip("/\\")
    os.makedirs(TO, exist_ok=True)
    if "lands" in sys.argv[2:]: return lands(raw)
    F = json.load(open(raw + "/frames.json", encoding="utf8"))
    at = TO + "frames.json"
    all_ = json.load(open(at, encoding="utf8")) if os.path.exists(at) else {}
    pics, much = [], 0
    for id_, q in F.items():
        im, cut = creature("%s/%s.png" % (raw, id_), 720 if q.pop("boss") else 460)
        much += keep(im, id_, quality=88, alpha_quality=92)
        all_[id_] = dict(q, cut=cut)
        pics.append((id_, im))
    open(at, "w", encoding="utf8", newline="\n").write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in sorted(all_.items())) + "\n}\n")
    print("%d creatures, %.1f MB" % (len(pics), much / 1e6))
    for a in sys.argv[2:]:
        if not a.startswith("sheet="): continue
        n, c = 11, 200
        s = Image.new("RGB", (n * c, -(-len(pics) // n) * c), (118, 136, 190))
        d = ImageDraw.Draw(s)
        for i, (id_, im) in enumerate(pics):
            im = im.copy()
            im.thumbnail((c - 12, c - 26), Image.LANCZOS)
            s.paste(im, (i % n * c + (c - im.width) // 2, i // n * c + c - 20 - im.height), im)
            d.text((i % n * c + 6, i // n * c + c - 16), id_, fill=(255, 255, 255))
        s.save(a[6:])


main()
