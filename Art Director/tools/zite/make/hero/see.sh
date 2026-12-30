# both bodies on one sheet: see.sh out.png [more for look.py turn]
cd "C:/dev/Zite World/Art Director"; O=$1; shift
for s in m f; do python tools/zite/look.py turn work/hero/body_$s.glb work/hero/_$s.png "$@" >/dev/null || exit 1; done
python -c "
from PIL import Image; a=Image.open('work/hero/_m.png'); b=Image.open('work/hero/_f.png'); c=Image.new('RGB',(a.width,a.height*2)); c.paste(a,(0,0)); c.paste(b,(0,a.height)); c.save('$O'); print(c.size)"
