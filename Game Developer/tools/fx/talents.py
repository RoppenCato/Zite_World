"""The pictures of `sh tools/play.sh talents C:/folder` on sheets: storm, birds, dragon, quiet.   python tools/fx/talents.py C:/folder [columns]   Owner: Stan."""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont

folder, cols = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3
font = ImageFont.truetype("arial.ttf", 20)
for part in ("storm", "birds", "dragon", "quiet"):
    l = sorted(glob.glob(os.path.join(folder, part + "_*.png")))
    if not l:
        continue
    w, h = 640, 360
    sheet = Image.new("RGB", (cols * w, -(-len(l) // cols) * h))
    pen = ImageDraw.Draw(sheet)
    for i, f in enumerate(l):
        at = (i % cols * w, i // cols * h)
        sheet.paste(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), at)
        pen.text((at[0] + 6, at[1] + 4), os.path.basename(f)[len(part) + 1:-4], font=font, fill="white", stroke_width=3, stroke_fill="black")
    sheet.save(os.path.join(folder, "sheet_%s.jpg" % part), quality=92)
    print("sheet_%s.jpg: %d pictures" % (part, len(l)))
