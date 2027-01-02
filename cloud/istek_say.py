"""Bütün videolardaki izleyici yorumlarını okur, sadece metinleri yazar (kullanıcı adı yok, yanıt göndermez). Konu sıralaması için."""
import hashlib, json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "studio"))
import cloudlib as C, comments as Y, igpost
db = C.load(); tok = Y.TOKENS["minik"]; host, uid = igpost.host(tok), db["settings"]["ig"]["minik"]
def G(url): return igpost._req(url)
def U(p, **q): return f"https://{host}/{igpost.V}/{p}?" + urllib.parse.urlencode(dict(q, access_token=tok))
def hepsi(url):
    while url:
        r = G(url); yield from r.get("data", []); url = (r.get("paging") or {}).get("next")
me = G(U(uid, fields="username")).get("username", "")
for m in hepsi(U(f"{uid}/media", fields="id,timestamp", limit=50)):
    for c in hepsi(U(f"{m['id']}/comments", fields="id,text,username,timestamp", limit=50)):
        if c.get("username") == me: continue
        kim = hashlib.sha256((os.environ.get("GITHUB_RUN_ID", "") + str(c.get("username"))).encode()).hexdigest()[:6]   # aynı kişiyi tekrar saymamak için
        print("YORUM", json.dumps([m["id"][-5:], c.get("timestamp", "")[:10], kim, c.get("text", "")[:160]], ensure_ascii=False))
