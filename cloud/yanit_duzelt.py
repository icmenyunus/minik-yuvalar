"""Yanlış hayvana verilmiş yanıtlarımızı siler, doğrusunu yazar. Varsayılan deneme; gerçekten yapmak için --yap
Sadece aşağıdaki listede, metni kayıttaki yanıtımızla birebir aynı olan KENDİ yanıtımıza dokunur."""
import json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "studio"))
import cloudlib as C, comments as Y, igpost
# (yorumun kaydı, yanlış yanıtın başı) → doğru hayvan; None = sadece sil (istek değildi)
DUZELT = {("yuswf_7", "Kedi balığı"): "Kedi balığı", ("hazelnut_chucky", "Jako papağan"): "Jako papağanı", ("alperkgn4531", "Jako papağanı"): "Jako papağanı",
          ("efemanass1", "Abi köpek balığı"): "Köpek balığı", ("ahmet_furkan_sahsn", "Köpek balığı"): "Köpek balığı", ("ugurrfalan", "Piton"): "Piton",
          ("batu_akcy_35", "ara papağanı"): "Ara papağanı", ("arda_ogn", "Karides yemiyor"): None}
yap = "--yap" in sys.argv; db = C.load(); tok = Y.TOKENS["minik"]; host, uid = igpost.host(tok), db["settings"]["ig"]["minik"]
def U(p, **q): return f"https://{host}/{igpost.V}/{p}?" + urllib.parse.urlencode(dict(q, access_token=tok))
def hepsi(url):
    while url:
        r = igpost._req(url); yield from r.get("data", []); url = (r.get("paging") or {}).get("next")
me = igpost._req(U(uid, fields="username"))["username"]; kalan = dict(DUZELT)
for m in hepsi(U(f"{uid}/media", fields="id", limit=50)):
    for c in hepsi(U(f"{m['id']}/comments", fields="id,text,username,replies{id,text,username}", limit=50)):
        k = next((k for k in kalan if c.get("username") == k[0] and (c.get("text") or "").startswith(k[1])), None)
        if not k: continue
        kayit = {l["reply"] for l in db["comments"]["log"] if l.get("user") == k[0] and (l.get("text") or "").startswith(k[1]) and l.get("reply")}
        bizim = [r for r in (c.get("replies") or {}).get("data", []) if r.get("username") == me and r.get("text") in kayit]
        if not bizim: print("DUZELT", json.dumps({"k": k[1], "durum": "yanıt bulunamadı"}, ensure_ascii=False)); continue
        ad = kalan.pop(k); msg, new = Y.answer(db, "minik", ad, c["id"], "", None) if ad else (None, None)
        if new: db["topics"].append(new)
        d = {"k": k[1], "sil": [r["text"][:45] for r in bizim], "yaz": msg, "yeni": new, "durum": "deneme"}
        if yap:
            try:
                for r in bizim: igpost._req(urllib.request.Request(U(r["id"]), method="DELETE"))
                if msg: igpost._req(f"https://{host}/{igpost.V}/{c['id']}/replies", data=urllib.parse.urlencode({"message": msg, "access_token": tok}).encode())
                d["durum"] = "tamam"
            except Exception as e: d["durum"] = "HATA " + str(e).replace(tok, "***")[:200]
        print("DUZELT", json.dumps(d, ensure_ascii=False))
print("BULUNAMAYAN", [k[1] for k in kalan])
