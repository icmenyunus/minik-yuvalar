# 3D kareleri çizer; kaldığı yerden devam eder. python3 render3d.py klasör [t1,t2,...]
import sys,os,json,base64,time
from shot import serve,page
from ev import T
from playwright.sync_api import sync_playwright
W,H=720,1280; out=sys.argv[1]; os.makedirs(out,exist_ok=True); N=int(T.TOTAL*30)
todo=[round(float(x)*30) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(N)
# [CHANGED] PARCA=i/n: kareler n işe bölünür (bulutta yan yana çizilir)
if os.environ.get('PARCA'): i,n=map(int,os.environ['PARCA'].split('/')); todo=list(todo)[N*i//n:N*(i+1)//n]
serve(8820 if len(sys.argv)>2 else 8821); port=8820 if len(sys.argv)>2 else 8821
with sync_playwright() as p:
    b=None; k=0; a=time.time()
    for f in todo:
        fn=f'{out}/{f:05d}'
        if os.path.exists(fn+'.json'): continue
        if b is None or k%250==249:
            if b: b.close()
            b,g=page(p,f'http://127.0.0.1:{port}/index.html?w={W}&h={H}',W,H)
        ts=T.source_time(f/30)[0]; r,u=g.evaluate(f'()=>shot({ts})')
        open(fn+'.jpg','wb').write(base64.b64decode(u.split(',')[1])); json.dump(r,open(fn+'.json','w')); k+=1
        if k%30==0: print(f,round((time.time()-a)/k,2),flush=True)
    b and b.close()
print('BITTI',flush=True)
