"""[CHANGED] Yorumlara otomatik yanıt (Minik Yuvalar): izleyici bir hayvan isterse
  • o hayvanın videosu paylaşıldıysa → "videomuz yayında, X gün önce paylaştık"
  • sıradaysa → "yaklaşık N gün içinde geliyor" / "21 Aralık'ta yayında"
  • listede yoksa → konulara ekler (en sona, not: izleyici isteği) ve "listeye ekledik" der.
Sadece hayvan isteği gibi görünen kısa yorumlara yanıt verir; sohbet yorumlarına dokunmaz.
Her yoruma bir kez, tur başına en fazla MAX yanıt (spam sayılmasın). Kayıt: db["comments"].
Kullanım: python cloud/comments.py [--dry]"""
import datetime, hashlib, json, math, os, re, sys, urllib.parse

sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "studio"))
import cloudlib as C
import igpost

TOKENS = {"minik": os.environ.get("IG_MINIK_TOKEN", "").strip()}
MAX = 10            # tur başına en fazla yanıt
DAYS = 4            # bu kadar günden eski yorumlara yanıt verme
MEDIA = 12          # son kaç videonun yorumlarına bakılır

# kök (yorumda geçen hâli) → görünen ad. Uzun kökler önce denenir ("sultan papağan" > "papağan").
ANIMALS = {
    "kaplumbağ": "Kaplumbağa", "su kaplumbağ": "Su kaplumbağası", "papağan": "Papağan", "sultan papağan": "Sultan papağanı",
    "jako": "Jako papağanı", "muhabbet kuş": "Muhabbet kuşu", "kanarya": "Kanarya", "güvercin": "Güvercin", "baykuş": "Baykuş",
    "kedi": "Kedi", "yavru kedi": "Yavru kedi", "köpek": "Köpek", "köpeğ": "Köpek", "hamster": "Hamster", "tavşan": "Tavşan",
    "ginepig": "Ginepig", "gine domuz": "Ginepig", "kobay": "Ginepig", "çinçilla": "Çinçilla", "şinşila": "Çinçilla", "degu": "Degu",
    "gerbil": "Gerbil", "fare": "Süs faresi", "sıçan": "Sıçan", "kirpi": "Kirpi", "sincap": "Sincap", "gelincik": "Gelincik",
    "japon balığ": "Japon balığı", "beta": "Beta balığı", "lepistes": "Lepistes", "moli": "Moli balığı", "melek balığ": "Melek balığı",
    "oscar": "Oscar balığı", "tetra": "Tetra balığı", "discus": "Discus balığı", "vatoz": "Vatoz", "karides": "Karides",
    "yengeç": "Yengeç", "ahtapot": "Ahtapot", "denizanası": "Denizanası", "aksolotl": "Aksolotl", "axolotl": "Aksolotl",
    "semender": "Semender", "kurbağa": "Kurbağa", "iguana": "İguana", "bukalemun": "Bukalemun", "gekko": "Gekko",
    "kertenkele": "Kertenkele", "sakallı ejder": "Sakallı ejder", "ejderha": "Sakallı ejder", "yılan": "Yılan", "piton": "Piton",
    "akrep": "Akrep", "tarantula": "Tarantula", "örümcek": "Örümcek", "karınca": "Karınca çiftliği", "salyangoz": "Salyangoz",
    "peygamber deve": "Peygamber devesi", "mantis": "Peygamber devesi", "uğur böceğ": "Uğur böceği", "arı": "Arı",
    "tavuk": "Tavuk", "civciv": "Civciv", "ördek": "Ördek", "kaz": "Kaz", "hindi": "Hindi", "bıldırcın": "Bıldırcın",
    "tavus": "Tavus kuşu", "keçi": "Keçi", "kuzu": "Kuzu", "koyun": "Koyun", "inek": "İnek", "buzağı": "Buzağı",
    "midilli": "Midilli", "eşek": "Eşek", "alpaka": "Alpaka", "lama": "Lama", "domuz": "Mini domuz", "tilki": "Tilki",
    "rakun": "Rakun", "maymun": "Maymun", "kapibara": "Kapibara", "sugar glider": "Şeker planör", "şeker planör": "Şeker planör",
}
# "arı", "kaz" gibi kısa kökler yalnızca kelime başında sayılır ("at" bilerek yok: "takip at" gibi yorumlar)
SHORT = {k for k in ANIMALS if len(k) <= 4}
WANT = ("yap", "gelsin", "ister", "lütfen", "rica", "bekli", "sıra", "olsun", "çeker", "anlatır", "?")


def norm(s):
    s = (s or "").replace("İ", "i").replace("I", "ı").lower()
    return re.sub(r"[^\wçğıöşü? ]+", " ", s).strip()


def find_animal(text):
    t = " " + norm(text) + " "
    for k in sorted(ANIMALS, key=len, reverse=True):
        if k in SHORT:
            if re.search(rf"(?<![\wçğıöşü]){re.escape(k)}[a-zçğıöşü]{{0,4}}(?![\wçğıöşü])", t): return k
        elif k in t:
            return k
    return None


def is_request(text, key):
    t = norm(text); words = t.split()
    if len(words) > 10: return False                     # uzun yorum = sohbet
    if len(words) <= 3: return True                      # "kaplumbağa", "papağan lütfen"
    return any(w in t + " " for w in WANT)


def clean_title(s):
    s = re.split(r"[:(]", s or "")[0]
    return re.sub(r"\s*\d+$", "", s).strip()


def matches(key, s):
    t = " " + norm(s)
    return (" " + key) in t if key in SHORT else key in t      # [FIX] kısa kök başka kelimenin içinde eşleşmesin


def when(day):
    try: d = (C.now().date() - datetime.date.fromisoformat(day[:10])).days
    except Exception: return "daha önce"
    return "bugün" if d <= 0 else "dün" if d == 1 else f"{d} gün önce"


EK = ["", "'ta", "'ta", "'ta", "'da", "'ta", "'da", "'da", "'ta", "'de", "'de", "'da", "'ta"]   # Ocak'ta … Aralık'ta
AYLAR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def pick(cid, options):
    return options[int(hashlib.md5(cid.encode()).hexdigest(), 16) % len(options)]


BUMP = []   # bu turda tekrar istenen konular (kayıtta "requests" sayısı artar)


def answer(db, ch, key, cid, user, media_title):
    """→ (yanıt metni, yeni konu ya da None) ; aynı hayvanın videosunun altındaysa None"""
    if media_title and matches(key, media_title): return None, None
    name = ANIMALS[key]
    vids = sorted([v for v in db["videos"] if v["channel"] == ch and v.get("status") == "yayin"
                   and matches(key, v.get("category") or v.get("title"))], key=lambda v: v.get("postedAt") or v.get("date") or "")
    if vids:
        v = vids[-1]; t = clean_title(v.get("category") or v["title"]); w = when(v.get("postedAt") or v.get("date") or "")
        return pick(cid, [f"{t} videomuz zaten yayında 🐾 {w[0].upper() + w[1:]} paylaştık, profilimizde bulabilirsin!",
                          f"{t} için video hazırladık bile 🐾 {w[0].upper() + w[1:]} paylaştık, profilimize göz at!"]), None
    plan = sorted([v for v in db["videos"] if v["channel"] == ch and v.get("status") in ("plan", "uretiliyor", "onay")
                   and matches(key, v.get("category") or v.get("title"))], key=lambda v: (v.get("date") or "9", v.get("time") or ""))
    if plan and plan[0].get("date"):
        d = datetime.date.fromisoformat(plan[0]["date"]); t = clean_title(plan[0].get("category") or plan[0]["title"])
        gap = (d - C.now().date()).days
        w = "bugün" if gap <= 0 else "yarın" if gap == 1 else f"{d.day} {AYLAR[d.month]}{EK[d.month]}"
        return pick(cid, [f"{t} videosu {w} yayında 🐾 Kaçırmamak için takipte kal!",
                          f"Çok yakında! {t} videosu {w} geliyor 🐾 Takipte kal!"]), None
    queue = sorted([t for t in db["topics"] if t["channel"] == ch and t.get("status") == "bekliyor"], key=lambda t: t.get("order", 0))
    planned = len([v for v in db["videos"] if v["channel"] == ch and v.get("status") in ("plan", "uretiliyor", "onay")])
    per_day = max(1, len(db["settings"]["slots"].get(ch, [1, 1])))
    for i, t in enumerate(queue):
        if matches(key, t.get("category") or t["title"]):
            BUMP.append(t["id"])
            # [CHANGED] gün sayısı verme
            return pick(cid, [f"{clean_title(t['title'])} sırada, yakın zamanda geliyor 🙏🏻 Kaçırmamak için takipte kal!",
                              f"Listemizde var! {clean_title(t['title'])} çok yakında geliyor 🙏🏻 Takipte kal!"]), None
    top = max([t.get("order", 0) for t in db["topics"] if t["channel"] == ch] or [0])
    new = {"id": f"mkt-r{cid[-8:]}", "channel": ch, "order": top + 1, "title": name, "category": name, "status": "bekliyor",
           "notes": "İzleyici isteği", "requests": 1}   # [CHANGED] kullanıcı adı yazılmaz
    return pick(cid, [f"Harika fikir! {name} listemize eklendi 🐾 Gelince kaçırmamak için takipte kal!",
                      f"Not aldık! {name} videosu listede 🐾 Takipte kal, gelince görürsün!"]), new


NEW, DONE = [], set()


def run(dry=False):
    C.sh("git", "pull", "-q", "--rebase", check=False)
    db = C.load(); log = []; global NEW; NEW = []
    for ch, tok in TOKENS.items():
        if not tok or not db["settings"].get("autoReply", {}).get(ch, True): continue
        host, uid = igpost.host(tok), db["settings"]["ig"][ch]
        G = lambda p, **q: igpost._req(f"https://{host}/{igpost.V}/{p}?" + urllib.parse.urlencode(dict(q, access_token=tok)))
        me = G(uid, fields="username").get("username", "")
        done = set((db.get("comments") or {}).get("done", []))
        titles = {v.get("igId"): (v.get("category") or v.get("title")) for v in db["videos"] if v.get("igId")}
        limit = C.now() - datetime.timedelta(days=DAYS); sent = 0
        for m in G(f"{uid}/media", fields="id,timestamp,comments_count", limit=MEDIA).get("data", []):
            cs = G(f"{m['id']}/comments", fields="id,text,username,timestamp,replies{username}", limit=50).get("data", [])
            print(f"{ch} {m['id']} yorum sayısı {m.get('comments_count')} / API'den gelen {len(cs)}")   # [CHANGED] tanı
            for c in cs:
                if sent >= MAX: break
                cid = c["id"]
                if cid in done or c.get("username") == me: continue
                try: ts = datetime.datetime.fromisoformat(c["timestamp"].replace("+0000", "+00:00"))
                except Exception: ts = C.now()
                if ts < limit: done.add(cid); continue
                if any(r.get("username") == me for r in (c.get("replies") or {}).get("data", [])): done.add(cid); continue
                key = find_animal(c.get("text"))
                if not key or not is_request(c.get("text"), key): done.add(cid); continue
                msg, new = answer(db, ch, key, cid, c.get("username", ""), titles.get(m["id"]))
                done.add(cid)
                if not msg: continue
                print(f"@{c.get('username')}: {c.get('text')!r} → {msg}")
                if not dry:
                    try: igpost._req(
                        f"https://{host}/{igpost.V}/{cid}/replies", data=urllib.parse.urlencode({"message": msg, "access_token": tok}).encode())
                    except RuntimeError as e:
                        print("yanıt gönderilemedi:", e); log.append({"at": C.now().strftime("%Y-%m-%d %H:%M"), "ch": ch, "error": str(e)[:200]})
                        done.discard(cid); break
                if new: db["topics"].append(new); NEW.append(new)
                sent += 1
                log.append({"at": C.now().strftime("%Y-%m-%d %H:%M"), "ch": ch, "user": c.get("username"), "text": (c.get("text") or "")[:120],
                            "reply": msg, "new": bool(new)})
        DONE.update(done)
    if dry: return log
    C.sh("git", "pull", "-q", "--rebase", check=False)          # [FIX] panel bu arada değiştirmiş olabilir: taze oku, sadece bizimkini ekle
    db = C.load(); ids = {t["id"] for t in db["topics"]}
    db["topics"] += [t for t in NEW if t["id"] not in ids]
    for t in db["topics"]:
        if t["id"] in BUMP: t["requests"] = t.get("requests", 1) + BUMP.count(t["id"])
    cm = db.setdefault("comments", {})   # [FIX] ilk çalışmada "comments" yoktu → KeyError, hiçbir şey kaydedilmiyodu
    cm["done"] = sorted(set(cm.get("done", [])) | DONE)[-3000:]
    db["comments"]["log"] = (db["comments"].get("log", []) + log)[-60:]
    db["comments"]["checked"] = C.now().strftime("%Y-%m-%d %H:%M")
    C.save(db); C.commit(f"yorum yanıtları: {len([l for l in log if 'reply' in l])}")
    return log


if __name__ == "__main__":
    run("--dry" in sys.argv)
