"""[CHANGED] Otomatik prop kontrolü: python3 check_prop.py <ad> '<json args>'
auto_props/<ad>.py içindeki <ad>(**args) fonksiyonunu çizer, videodaki boyutunda koyu arka plana koyup prop_<ad>.png kaydeder."""
import importlib.util, json, os, sys
from PIL import Image
name = sys.argv[1]; args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
sp = importlib.util.spec_from_file_location("p", os.path.join(here, "auto_props", name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
im = getattr(m, name)(**args)
assert im.mode == "RGBA", "RGBA döndür"
print("boyut:", im.size, "(video 1080x1920; şema kartı ~760x620, nesne en fazla ~500x900 olmalı)")
bg = Image.new("RGB", (1080, 1300), (36, 110, 100))
x, y = (1080 - im.width) // 2, max(0, (1300 - im.height) // 2)
bg.paste(im, (x, y), im)
out = os.path.join(here, "prop_" + name + ".png"); bg.resize((540, 650)).save(out); print("önizleme:", out)
