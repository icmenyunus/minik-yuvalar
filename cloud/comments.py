"""[CHANGED] Yorumlara otomatik yanıt (Minik Yuvalar): izleyici bir hayvan isterse
  • o hayvanın videosu paylaşıldıysa → "videomuz yayında, profilimizde"
  • sıradaysa → "yaklaşık N gün içinde geliyor" / "21 Aralık'ta yayında"
  • listede yoksa → konulara ekler (en sona, not: izleyici isteği) ve "listeye ekledik" der.
[CHANGED] Yorumdaki HER kelime hayvan adı ya da istek kelimesi (yap, gelsin, lütfen…) değilse yanıt vermez: "karides yemiyor" istek değildir.
Özel tür, genel türden önce gelir: "jako papağanı" → Jako, sultan papağanı değil.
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
    "kaplumbağa": "Kaplumbağa", "su kaplumbağa": "Su kaplumbağası", "kara kaplumbağa": "Kara kaplumbağası", "papağan": "Papağan", "sultan papağan": "Sultan papağanı",
    "jako": "Jako papağanı", "jako papağan": "Jako papağanı", "sevda papağan": "Cennet papağanı", "macaw": "Ara papağanı", "macaw papağan": "Ara papağanı", "cennet papağan": "Cennet papağanı", "ara papağan": "Ara papağanı", "muhabbet kuş": "Muhabbet kuşu", "kanarya": "Kanarya", "güvercin": "Güvercin", "baykuş": "Baykuş",
    "kedi": "Kedi", "yavru kedi": "Kedi yavrusu", "kedi yavru": "Kedi yavrusu", "kedi balığ": "Kedi balığı", "köpek": "Köpek", "köpeğ": "Köpek",
    "yavru köpek": "Köpek yavrusu", "köpek yavru": "Köpek yavrusu", "köpek balığ": "Köpek balığı", "köpekbalığ": "Köpek balığı", "fil": "Fil", "keklik": "Keklik", "koi": "Koi", "hamster": "Hamster", "tavşan": "Tavşan",
    "ginepig": "Ginepig", "gine domuz": "Ginepig", "kobay": "Ginepig", "çinçilla": "Çinçilla", "şinşila": "Çinçilla", "degu": "Degu",
    "gerbil": "Gerbil", "fare": "Süs faresi", "sıçan": "Sıçan", "kirpi": "Kirpi", "cüce kirpi": "Cüce kirpi", "sincap": "Sincap", "gelincik": "Gelincik",
    "japon balığ": "Japon balığı", "beta": "Beta balığı", "lepistes": "Lepistes", "moli": "Moli balığı", "melek balığ": "Melek balığı",
    "oscar": "Oscar balığı", "tetra": "Tetra balığı", "discus": "Discus balığı", "vatoz": "Vatoz", "karides": "Karides", "kiraz karides": "Kiraz karidesi", "neocaridina": "Neocaridina karides",
    "yengeç": "Yengeç", "ahtapot": "Ahtapot", "denizanası": "Denizanası", "aksolotl": "Aksolotl", "axolotl": "Aksolotl",
    "semender": "Semender", "kurbağa": "Kurbağa", "iguana": "İguana", "bukalemun": "Bukalemun", "gekko": "Gekko", "gecko": "Gekko", "leopar gekko": "Leopar gekko", "leopar gecko": "Leopar gekko", "crested gecko": "Crested gecko", "crested gekko": "Crested gecko",
    "kertenkele": "Kertenkele", "sakallı ejder": "Sakallı ejder", "ejderha": "Sakallı ejder", "yılan": "Yılan", "mısır yılan": "Mısır yılanı", "piton": "Piton", "piton yılan": "Piton",
    "akrep": "Akrep", "tarantula": "Tarantula", "örümcek": "Örümcek", "örümceğ": "Örümcek", "zıplayan örümcek": "Zıplayan örümcek", "zıplayan örümceğ": "Zıplayan örümcek", "karınca": "Karınca çiftliği", "salyangoz": "Salyangoz", "akhatina": "Akhatina salyangozu", "akhatina salyangoz": "Akhatina salyangozu", "elma salyangoz": "Elma salyangozu",
    "peygamber deve": "Peygamber devesi", "mantis": "Peygamber devesi", "uğur böceğ": "Uğur böceği", "arı": "Arı",
    "tavuk": "Tavuk", "civciv": "Civciv", "ördek": "Ördek", "kaz": "Kaz", "hindi": "Hindi", "bıldırcın": "Bıldırcın",
    "tavus": "Tavus kuşu", "keçi": "Keçi", "kuzu": "Kuzu", "koyun": "Koyun", "inek": "İnek", "buzağı": "Buzağı",
    "midilli": "Midilli", "eşek": "Eşek", "alpaka": "Alpaka", "lama": "Lama", "domuz": "Mini domuz", "tilki": "Tilki",
    "rakun": "Rakun", "maymun": "Maymun", "kapibara": "Kapibara", "aslan": "Aslan", "at": "At", "komodo": "Komodo ejderi", "komodo ejder": "Komodo ejderi",
    "t rex": "T-Rex", "trex": "T-Rex", "dinozor": "T-Rex", "dinazor": "T-Rex", "sopa böceğ": "Sopa böceği", "ferret": "Gelincik", "serçe": "Serçe",
    "çiyan": "Çiyan", "çekirge": "Çekirge", "fat tail gecko": "Yağlı kuyruklu gekko", "fat tailed gecko": "Yağlı kuyruklu gekko", "yağlı kuyruklu gekko": "Yağlı kuyruklu gekko", "african fat tailed gecko": "Yağlı kuyruklu gekko", "sugar glider": "Şeker planör", "şeker planör": "Şeker planör",
}
# [CHANGED] özel tür → genel tür: "papağan" isteyene bütün papağan videoları uyar; "jako papağanı" isteyene sadece Jako
PARENT = {"Sultan papağanı": "Papağan", "Jako papağanı": "Papağan", "Cennet papağanı": "Papağan", "Ara papağanı": "Papağan",
          "Su kaplumbağası": "Kaplumbağa", "Kara kaplumbağası": "Kaplumbağa", "Kedi yavrusu": "Kedi", "Köpek yavrusu": "Köpek",
          "Kiraz karidesi": "Karides", "Neocaridina karides": "Karides", "Leopar gekko": "Gekko", "Crested gecko": "Gekko",
          "Mısır yılanı": "Yılan", "Yağlı kuyruklu gekko": "Gekko", "Piton": "Yılan", "Zıplayan örümcek": "Örümcek", "Cüce kirpi": "Kirpi",
          "Akhatina salyangozu": "Salyangoz", "Elma salyangozu": "Salyangoz"}
FISH = {"Lepistes", "Tetra balığı", "Moli balığı", "Vatoz", "Oscar balığı", "Discus balığı", "Beta balığı", "Koi"}   # "lepistes balığı" da denir
SUFFIX = r"(?:n?[iu]n?|s[iu]n?|y[iu]|l[ae]r(?:[iu]n?)?|n?[ae]|y[ae]|k|g[iu]|c[iu]k)?"   # kısa ek; "kazan", "filtre" hayvan sayılmaz
# istek cümlesinde geçebilecek kelimeler (Türkçe karaktersiz hâlleri). Burada olmayan tek kelime bile varsa yorum sohbettir.
FILLER = re.compile(r"(?:abi|abim|abla|kral|kralim|reis|hocam|bro|kanka|kardes|kardesim|ya|da|de|bide|bir|bi|artik|aq|lutfen|lutfenn|rica|ederim|ederiz|acil|"
                    r"evcil|minik|siradaki|sirada|sira|sonraki|simdi|hakkinda|icin|icinde|bilgi|istiyorum|istiyoruz|isterim|isteriz|istek|bekliyorum|bekliyoruz|"
                    r"gel|gelsin|gelir|gelirmi|gelebilir|gelebilirmi|olsun|olur|olurmu|olabilir|olabilirmi|varmi|mi|mu|misin|misiniz|musun|musunuz|"
                    r"yap|yapin|yapiniz|yapsana|yapsaniz|yapsaniza|yaparmisin|yaparmisiniz|yapar|yaparsan|yaparsaniz|yapabilir|yapabilirmisin|yapabilirmisiniz|"
                    r"ceker|cekermisin|cek|ceksene|anlat|anlatir|anlatirmisin|hazirla|video|videosu|videosunu|videoda|videonu|videodu|videolari|"
                    r"kafes|kafesi|akvaryum|akvaryumu|teraryum|teraryumu|terraryum|yuva|yuvasi|duzeni|ortami|bakimi|takipteyim|tesekkurler|\d+)")
HAKK = {"hakinda"}   # words() çift harfi teke indirir
ASCII = str.maketrans("çğıöşüâî", "cgiosuai")


def norm(s):
    s = (s or "").replace("İ", "i").replace("I", "ı").lower()
    return re.sub(r"[^\wçğıöşü? ]+", " ", s).strip()


def words(s):
    """Türkçe karakter ve harf uzatması farkını siler: "Papagannn" = "papağan" """
    return [re.sub(r"(.)\1+", r"\1", w.translate(ASCII)) for w in norm(s).replace("?", " ").split()]


def locate(text):
    """→ (hayvan adı, geriye kalan kelimeler); birden çok uyuşmada en çok kelimeli, sonra en uzun kök kazanır"""
    t = words(text)
    for k in sorted(ANIMALS, key=lambda k: (len(k.split()), len(k)), reverse=True):
        kk = words(k); n = len(kk)
        for i in range(len(t) - n + 1):
            if t[i:i + n - 1] == kk[:-1] and re.fullmatch(re.escape(kk[-1]) + SUFFIX, t[i + n - 1]): return ANIMALS[k], t[:i] + t[i + n:]
    return None, t


def find_request(text):
    """yorum açıkça tek bir hayvanın videosunu istiyorsa hayvanın adı, değilse None"""
    name, rest = locate(re.sub(r"\bvar m[ıi]\b", "varmi", norm(text)))   # "papağanım var" sohbet, "papağan var mı" istek
    if not name: return None
    if name in FISH: rest = [w for w in rest if not w.startswith("balig") and w != "balik"]
    return name if all(w in HAKK or FILLER.fullmatch(w) for w in rest) else None


def clean_title(s):
    s = re.split(r"[:(]", s or "")[0]
    return re.sub(r"\s*\d+$", "", s).strip()


def matches(name, s):
    """video/konu başlığı bu hayvanı anlatıyor mu (aynı tür ya da onun özel türü)"""
    got = locate(s)[0]
    if got == "Kaplumbağa": got = "Su kaplumbağası"      # adı sadece "Kaplumbağa" olan videomuz su kaplumbağası
    return bool(got) and name in (got, PARENT.get(got))


EK = ["", "'ta", "'ta", "'ta", "'da", "'ta", "'da", "'da", "'ta", "'de", "'de", "'da", "'ta"]   # Ocak'ta … Aralık'ta
AYLAR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def pick(cid, options):
    return options[int(hashlib.md5(cid.encode()).hexdigest(), 16) % len(options)]


BUMP = []   # bu turda tekrar istenen konular (kayıtta "requests" sayısı artar)


def answer(db, ch, name, cid, user, media_title):
    """→ (yanıt metni, yeni konu ya da None) ; aynı hayvanın videosunun altındaysa None"""
    if media_title and matches(name, media_title): return None, None
    vids = sorted([v for v in db["videos"] if v["channel"] == ch and v.get("status") == "yayin"
                   and matches(name, v.get("category") or v.get("title"))], key=lambda v: v.get("postedAt") or v.get("date") or "")
    if vids:
        v = vids[-1]; t = clean_title(v.get("category") or v["title"]);   # [CHANGED] gün sayısı verme
        return pick(cid, [f"{t} videomuz zaten yayında 🐾 Profilimizde bulabilirsin!",
                          f"{t} için video hazırladık bile 🐾 Profilimize göz at!"]), None
    plan = sorted([v for v in db["videos"] if v["channel"] == ch and v.get("status") in ("plan", "uretiliyor", "onay")
                   and matches(name, v.get("category") or v.get("title"))], key=lambda v: (v.get("date") or "9", v.get("time") or ""))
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
        if matches(name, t.get("category") or t["title"]):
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
                key = find_request(c.get("text"))
                if not key: done.add(cid); continue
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
