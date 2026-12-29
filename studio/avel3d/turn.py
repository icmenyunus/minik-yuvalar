import sys,base64
from shot import serve,page
from playwright.sync_api import sync_playwright
S=[("",[0,2.6,11],[0,2.25,0]),("A.face('smug')",[1.6,3.9,4.2],[0,3.45,0]),("A.face('shock');A.beard(.9,.4,1.1)",[0,3.6,4.2],[0,3.45,0]),("A.face('angry');A.pose({R:[1.5,.2,0,1.5],L:[.3,.5,.3,1.6],hp:.1})",[-3.5,3.4,9],[0,2.4,0]),("A.pose({yaw:2.6})",[0,3,11],[0,2.3,0])]
serve(8841)
with sync_playwright() as p:
    b,g=page(p,'http://127.0.0.1:8841/turn.html',540,960)
    for i,(f,c,l) in enumerate(S): u=g.evaluate('([f,c,l])=>shot(f,c,l)',[f,c,l]); open(f'{sys.argv[1]}/t{i}.jpg','wb').write(base64.b64decode(u.split(',')[1]))
    b.close()
