import sys,base64,time
from shot import serve,page
from playwright.sync_api import sync_playwright
W,H=int(sys.argv[1]),int(sys.argv[2]); ts=[float(x) for x in sys.argv[3].split(',')]; serve(8812)
with sync_playwright() as p:
    b,g=page(p,f'http://127.0.0.1:8812/index.html?w={W}&h={H}',W,H)
    for i,t in enumerate(ts):
        a=time.time(); r,u=g.evaluate(f'()=>shot({t})'); print(t,round(time.time()-a,2),[round(x,2) for x in r['box']],flush=True); open(f'/tmp/k3/{sys.argv[4]}/{t:05.2f}.jpg','wb').write(base64.b64decode(u.split(',')[1]))
    b.close()
