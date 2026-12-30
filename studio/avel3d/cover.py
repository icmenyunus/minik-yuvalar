# Bölümün kapağı: python3 cover.py çıktı.png  (ayarlar overlay.json → kapak)
import sys,types,json,base64
sys.argv=[sys.argv[0],'/tmp',sys.argv[1]]
from ev import T,m2d
from shot import serve,page
from playwright.sync_api import sync_playwright
import compose
K=json.load(open('overlay.json'))['kapak']; serve(8850)
with sync_playwright() as p:
    b,g=page(p,'http://127.0.0.1:8850/index.html?w=1080&h=1920',1080,1920); g.evaluate(f"()=>{{window.OFF={K['kaydir']}}}"); r,u=g.evaluate(f"()=>shot({K['t']})"); open('/tmp/00000.jpg','wb').write(base64.b64decode(u.split(',')[1])); b.close()
s=compose.base(0)
def fr(scene,T,t,surf,overlays=False):
    c=m2d.cairo.Context(surf); c.set_source_surface(s,0,0); c.paint(); g=m2d.cairo.LinearGradient(0,0,0,760); g.add_color_stop_rgba(0,0,0,.05,.55); g.add_color_stop_rgba(1,0,0,.05,0); c.set_source(g); c.paint()
m2d.frame=fr; m2d.cover(types.SimpleNamespace(),T,K['satir'],K['renk'],sys.argv[2])
