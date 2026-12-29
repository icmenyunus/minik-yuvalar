import base64
from shot import serve,page
from playwright.sync_api import sync_playwright
serve(8830)
with sync_playwright() as p:
    b,g=page(p,'http://127.0.0.1:8830/index.html?w=720&h=1280',720,1280)
    for i,(t,o) in enumerate([(3.9,-.23),(4.3,-.22),(1.0,-.2)]):
        g.evaluate(f'()=>{{window.OFF={o}}}'); r,u=g.evaluate(f'()=>shot({t})'); print(t,r['box']); open(f'cov/{i:05d}.jpg','wb').write(base64.b64decode(u.split(',')[1]))
    b.close()
