import base64,sys,os
from shot import serve,page
from playwright.sync_api import sync_playwright
serve(8850); os.makedirs(sys.argv[1],exist_ok=True)
with sync_playwright() as p:
    b,g=page(p,'http://127.0.0.1:8850/index.html?w=720&h=1280',720,1280)
    for i,(t,o) in enumerate([(5.45,-.19),(2.0,-.25),(6.8,-.24)]):
        g.evaluate(f'()=>{{window.OFF={o}}}'); r,u=g.evaluate(f'()=>shot({t})'); open(f'{sys.argv[1]}/{i:05d}.jpg','wb').write(base64.b64decode(u.split(',')[1]))
    b.close()
