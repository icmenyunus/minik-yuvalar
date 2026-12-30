import os,sys,base64,threading,http.server,functools
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(port):
    h=functools.partial(Q,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'www')); s=http.server.ThreadingHTTPServer(('127.0.0.1',port),h); threading.Thread(target=s.serve_forever,daemon=True).start()
def page(p,url,w,h):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--disable-background-networking','--js-flags=--max-old-space-size=3000']); g=b.new_page(viewport=dict(width=w,height=h))
    g.on('console',lambda m: print('JS',m.text[:600]) if m.type in('error',) or 'ERR' in m.text else None); err=[]; g.on('pageerror',lambda e:(print('PE',e),err.append(str(e)))); g.on('console',lambda m: err.append(m.text) if m.text.startswith('ERR') else None); g.goto(url)
    for _ in range(180):   # [FIX] hatalı sahnede 3 dk bekleme, hemen söyle
        if err: b.close(); raise SystemExit('SAHNE HATASI: '+err[0][:900])
        if g.evaluate('!!window.ready'): break
        g.wait_for_timeout(1000)
    g.wait_for_timeout(100)
    if err or not g.evaluate('!!window.shot'): b.close(); raise SystemExit('SAHNE HATASI: '+(err or ['build() bitmedi'])[0][:900])
    return b,g
if __name__=='__main__':
    serve(8811)
    with sync_playwright() as p:
        b,g=page(p,'http://127.0.0.1:8811/turn.html',720,900)
        for i,a in enumerate(['.75,1.1,5','-.35,.55,3.2,.8,.45','2.6,1.5,5','1.57,.35,2.6,.75,.35']):
            ms,u=g.evaluate(f'()=>shot({a})'); print(i,round(ms)); open(f'turn{i}.jpg','wb').write(base64.b64decode(u.split(',')[1]))
        b.close()
