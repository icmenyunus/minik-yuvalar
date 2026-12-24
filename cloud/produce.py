"""Fill the posting slots of the next hours with finished videos, Mac-free.
python cloud/produce.py            → fill empty slots (scheduled run)
python cloud/produce.py <videoId>  → (re)produce one video now (panel button)"""
import os, re, sys, json, shutil, datetime, subprocess, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudlib as C   # [FIX] studio/engine has its own common.py
STUDIO = os.path.join(C.ROOT, "studio"); sys.path.insert(0, STUDIO); sys.path.insert(0, os.path.join(STUDIO, "engine"))
WORK = os.path.join(C.ROOT, "_work")

def slots_ahead(db, ch, hrs=None):
    """free (date, time) slots of a channel within the buffer window.
    [CHANGED] a video planned at another time of that day (e.g. on the Mac panel) uses up one of that day's slots"""
    st = db["settings"]; hrs = hrs or st.get("bufferHours", 30); now = C.now()
    planned = [(v.get("date"), v.get("time")) for v in db["videos"] if v.get("channel") == ch and v.get("status") in ("plan", "uretiliyor", "yayin")]
    out = []
    for d in range(0, 5):
        day = str((now + datetime.timedelta(days=d)).date())
        free = [hm for hm in st["slots"][ch] if (day, hm) not in planned]
        extra = sum(1 for dd, hm in planned if dd == day and hm not in st["slots"][ch])
        free = free[extra:]
        for hm in free:
            t = datetime.datetime.strptime(f"{day} {hm}", "%Y-%m-%d %H:%M").replace(tzinfo=C.TZ)
            if now < t <= now + datetime.timedelta(hours=hrs): out.append(t)
    return out

def next_topic(db, ch):
    tops = sorted([t for t in db["topics"] if t.get("channel") == ch and t.get("status") == "bekliyor"], key=lambda t: float(t.get("order") if t.get("order") is not None else 1e9))   # [FIX] some orders were stored as text
    return tops[0] if tops else None

def new_video(db, ch, topic, when):
    nos = [v.get("no") for v in db["videos"] if v.get("channel") == ch and isinstance(v.get("no"), (int, float))]
    vid = ("mk-" if ch == "minik" else "av-") + C.now().strftime("%m%d%H%M%S") + f"-{len(db['videos'])}"   # [FIX] unique when several are queued in one run
    v = dict(id=vid, channel=ch, no=int(max(nos or [0])) + 1, title=topic["title"], category=topic.get("category", ""), topicId=topic["id"],
             notes=topic.get("notes", ""), status="uretiliyor", where="cloud", date=str(when.date()), time=when.strftime("%H:%M"))
    db["videos"].append(v); topic["status"] = "secildi"; topic["videoId"] = vid
    return v

# [CHANGED] The Mac rules now ask for 3D clips rendered on the Mac (style "cine"); the cloud has no clips,
# so cloud videos use the 2D flow style of the boyun/HGS videos: real locations, cards, Avel acting every sentence.
CLOUD_RULES = """

=== BULUT MODU (bu kurallar yukarıdakilerin ÖNÜNDE gelir) ===
[CHANGED] KLASİK STİL (referans: "Tıraş olunca kıl gürleşir mi?" videosu). Şu bölümleri TAMAMEN YOK SAY: "AKIŞ MODU", "KART TÜRLERİ", "SAHNE KÜTÜPHANESİ", "3D'YE GEÇİŞ", "CINE STİLİ", "CINE METİN", "KANAL KURALI (Avel sadece kapakta)", plan.tempo, plan.clips.
- plan.style YAZMA. plan.sets, facts[i].set, facts[i].card, loc, cam, focus, shots, then YAZMA. Mekan/oda/sokak sahnesi YOK; arka planlar motorun sade bölüm temaları (kanca, olum, gerçek, kural).
- METİN YAPISI bölümündeki 7 paragraf düzeni geçerli. A/B sorusu YOK.
- HER SAHNE KONUYU ÇİZER: hook_prop = Avel'in yanlışını yaptığı nesne (Avel yanında durur). facts'in her birinde "prop" = o paragrafta anlatılan şeyi gösteren ÇİZİM (şema/kesit/karşılaştırma: ör. hair_diagram(mode="root") "jilet burayı keser, kök dokunulmaz"; tooth_diagram(mode="rinse") "tükürünce flor kalır / çalkalayınca gider"). Chips o çizimin üstüne cümle cümle eklenen kısa etiketlerdir.
- Listede uygun prop YOKSA uydurma isimle yazma; bunun yerine plan.new_props'a çizilmesini iste:
  plan.new_props = [{"name": "konu_adi_snake", "args": {"mode": "..."} , "desc": "TÜRKÇE: ne çizilecek, hangi yazılar (BÜYÜK HARF, kısa) kutunun içinde, iki taraflı karşılaştırma mı, tek nesne mi"}]
  ve o prop'u facts/hook_prop/cover içinde bu isimle kullan. Çizimler bir sonraki adımda otomatik yapılır. En fazla 5 yeni prop; nesne prop'u (ör. fırça, kemer, mont) ya da beyaz kutulu şema kartı (ör. diş kesiti, damar, kıyas) olabilir.
- [CHANGED] CANLI SAHNE (ZORUNLU): hook_prop ve HER facts[i].prop o paragrafta ANLATILANI CANLANDIRAN 2D sahne olsun (izleyici Avel'i değil olayı görmek istiyo). new_props'ta "anim": true ve desc'te sahnenin başı→ortası→sonu: ör. {"name": "shave_against_grain", "anim": true, "args": {}, "desc": "Banyo aynası, yakın plan yanak: jilet tüy yönüne TERS kayar, deri kızarır"}, {"name": "ingrown_hair", "anim": true, "args": {}, "desc": "Deri kesiti büyüteç: kısa kesilmiş tüy uzar, geri kıvrılır, deriye batar, etrafı kızarıp kabarır"}. Her sahne farklı bir an; aynı sahneyi tekrar kullanma. Kanca sahnesinde canlı sahne varsa Avel orada görünmez (kapak, olum ve kural sahnelerinde görünür). cover.prop canlı sahne OLMAZ (nesne prop'u).
- Avel hook, olum ve rule'da görünür (acts yaz: p1, p2, p6). facts'te prop varsa Avel görünmez; o yüzden facts'te act YAZMA.
- plan.olum.chip ve plan.olum.bottom yaz. plan.rule (2–3 madde) ve plan.end (3 satır) yaz.
[CHANGED] BÜYÜME KURALLARI (Instagram analizi, Aralık 2026; hedef 10B+ izlenme):
- [CHANGED] UZUNLUK: toplam 90–115 kelime (≈35–45 sn). 54 sn'lik videolarda izleyicinin %90'ı sona kalmıyo; 43 sn'lik video en iyi tuttu. Her paragraf en fazla 2 kısa cümle.
- [CHANGED] AÇILIŞ = AVEL'İN SÖZÜ: P1, Avel'in yanlış inancını "Abi ..." diye kendinden emin söylemesiyle kurulur (KANCA notundaki kalıba uy; not "Abi" YOK diyorsa sözü, kapağı ve ig_desc'i "Abi"siz yaz). Bilgi sorusuyla ("... mı?", "Herkes ... sanıyo") AÇMA. İlk cümlede cevap YOK.
- [CHANGED] plan.hook ve cover.l1/l2 = Avel'in sözü, iki satır, BÜYÜK HARF, "!" ile biter, soru DEĞİL (ör. ["ABİ BAKİYE YOKTU", "KÖPRÜ BEDAVA!"], ["ABİ ŞARJ ALETİ", "ELEKTRİK YAKMAZ!"]). Konu başlığı soru olsa bile kapağa soruyu yazma, Avel'in yanlış iddiasına çevir.
- [CHANGED] post.ig_desc 1. satırı Avel'in sözü tırnak içinde: "Abi bakiye yoktu, köprü bedava" 🤦
- post.ig_desc'in SON satırı yorumu tetikleyen kısa bir soru: ör. "Sen de böyle mi yapıyodun? Yorumlara yaz 👇".
- Konu herkesin hayatına dokunsun (para, sağlık, araba, ev, mutfak); dar uzmanlık konusu ise P1'de herkesin bildiği bir sahneye bağla.
"""

class _AnyProps(dict):
    """[CHANGED] writer'a verilen prop listesi: bilinmeyen isim de geçer (plan.new_props sonra çizilir, çizilemeyen silinir)"""
    def __contains__(self, k): return isinstance(k, str) and bool(re.fullmatch(r"[a-z][a-z0-9_]{2,40}", k))
    def __getitem__(self, k):
        if dict.__contains__(self, k): return dict.__getitem__(self, k)
        from PIL import Image
        def _ph(**kw): return Image.new("RGBA", (8, 8))
        return _ph

PROP_EXAMPLES = ("toothbrush", "tooth_diagram", "hair_diagram", "razor")

def draw_props(plan, T):
    """[CHANGED] planda kullanılan ama kütüphanede olmayan her prop'u Claude Code çizer (auto_props/<ad>.py), kontrol eder"""
    eng = os.path.dirname(os.path.abspath(T.__file__))
    used = [p for p in [plan.get("hook_prop"), (plan.get("cover") or {}).get("prop")] + [f.get("prop") for f in plan.get("facts", [])] if isinstance(p, dict)]
    specs = {x.get("name"): x for x in plan.get("new_props") or [] if isinstance(x, dict)}
    todo = {}
    for p in used:
        if p.get("name") not in T.PROPS: todo.setdefault(p["name"], p.get("args") or {})
    src = open(os.path.join(eng, "extra_props.py"), encoding="utf-8").read()
    ex = "\n\n".join(src[src.index(f"def {n}("):].split("\n\n\ndef ")[0] for n in PROP_EXAMPLES if f"def {n}(" in src)
    for name, args in list(todo.items())[:5]:   # [CHANGED] canlı sahneler: kanca + 4 bilgi sahnesine kadar
        desc = (specs.get(name) or {}).get("desc", "")
        anim = bool((specs.get(name) or {}).get("anim"))
        if anim: args = {k: v for k, v in args.items() if k != "t"}
        ANIM_RULE = """
BU BİR CANLI SAHNE (animasyon): fonksiyon imzası def NAME(t=1.0, ...) — t 0→1 sahnenin başından sonuna ilerleme. Her t için bir kare döndür.
- HER KARE AYNI BOYUTTA tuval (2x: 1800x1200 önerilir, en-boy 3:2). Arka plan şeffaf DEĞİL: sahnenin kendi sade arka planı olsun (ör. banyo duvarı, deri kesiti zemini), köşeleri yuvarlatılmış (yarıçap 60) OL konturlu bir pencere içinde.
- Anlatılan olay t ile ADIM ADIM olur: başta durum, ortada değişim, sonda sonuç (ör. t 0–0.4 jilet ters yönde kayar, 0.4–0.7 tüy kısa kesilir, 0.7–1 tüy kıvrılıp deriye batar ve kızarıklık büyür). Hareket yumuşak: ara değerler için doğrusal/ease geçiş, t'ye göre konum/boy/renk/opaklık değiştir. Rastgele sayı kullanma (her çağrıda aynı t aynı kareyi versin).
- İnsan gerekiyorsa sade çizgi film: yuvarlak kafa, nokta göz, basit ten rengi; yüz yakın planı ya da kesit büyüteci tercih et. Avel karakterini ÇİZME.
- Yazı en fazla 2 kısa BÜYÜK HARF etiket (font 70–90) ya da hiç; sahne anlatsın.
- Kontrolde 4 kare yan yana gelir (t=0, .33, .66, 1): olay soldan sağa net okunmalı.
Örnek canlı sahne (auto_props/ingrown_hair.py):
""".replace("NAME", name) + open(os.path.join(eng, "auto_props", "ingrown_hair.py"), encoding="utf-8").read() if anim else ""
        prompt = f"""Avel Gibi videosu için bir çizim (prop) yaz. Dosya: auto_props/{name}.py, içinde def {name}(...) fonksiyonu.
Ne çizilecek: {desc or name}
Videoda şu argümanlarla çağrılacak: {json.dumps(args, ensure_ascii=False)} — her argümanın varsayılanı olsun; farklı değerler (ör. mode) farklı çizer.
Kurallar:
- Sadece Pillow (PIL) ve art.py yardımcıları: `from art import OL, WHITE, ell, down, font` (OL koyu kontur rengi, font(boyut) Poppins Bold, ell(d, cx, cy, rx, ry, fill=, outline=, width=), down(im) 2x çizimi yarıya indirir).
- 2x boyutta çiz, sonda `return down(im)`; RGBA, arka plan şeffaf. Kalın koyu kontur (width 12–16), düz canlı renkler, çizgi film stili. Fotoğraf/gerçekçi doku YOK.
- Şema/kıyas ise: beyaz kart (fill (250,246,240), OL kontur 16, köşe 60), 2x tuval 1520x1240; içinde kısa BÜYÜK HARF Türkçe etiketler (font 64–96), en fazla 4 yazı. Nesne ise: 2x tuval en fazla 900x1800, tek nesne ortada.
- Yazılar kartın dışına taşmasın, üst üste binmesin. Konu Türkçe sokak dili değil, etiket kısa ve net.
- İlk satırda kısa Türkçe docstring (ne çizdiği).{ANIM_RULE}
Örnek prop'lar (stil bu olsun):
{ex}

Yazınca kontrol et: `python3 check_prop.py {name} '{json.dumps(args, ensure_ascii=False)}'` → prop_{name}.png önizlemesini Read ile aç, bak; yazı taşması, boş alan, anlaşılmayan çizim varsa düzelt ve tekrar kontrol et. En fazla 3 tur. Bitince başka bir şey yapma."""
        r = subprocess.run(["claude", "-p", prompt, "--allowedTools", "Read,Write,Edit,Bash(python3 check_prop.py:*)", "--max-turns", "30",
                            "--output-format", "json"], cwd=eng, capture_output=True, text=True, timeout=1500)
        print("prop çizildi mi:", name, os.path.exists(os.path.join(eng, "auto_props", name + ".py")), (r.stderr or "")[-300:])
    T.load_auto_props()
    def ok(p):
        try: return isinstance(p, dict) and p.get("name") in T.PROPS and T.PROPS[p["name"]](**(p.get("args") or {})).size[0] > 20
        except Exception as e: print("prop bozuk, çıkarıldı:", p.get("name"), e); return False
    if "hook_prop" in plan and not ok(plan["hook_prop"]): plan.pop("hook_prop")
    if (plan.get("cover") or {}).get("prop") and not ok(plan["cover"]["prop"]): plan["cover"].pop("prop")
    for f in plan.get("facts", []):
        if "prop" in f and not ok(f["prop"]): f.pop("prop")
    plan.pop("new_props", None)
    try:                                                     # çizilenler kalıcı: sonraki videolar da kullanır
        C.sh("git", "add", os.path.join(eng, "auto_props"))
        C.sh("git", "-c", "user.name=minik-bot", "-c", "user.email=bot@users.noreply.github.com", "commit", "-qm", "yeni prop'lar", check=False)
        if C.sh("git", "pull", "-q", "--rebase", check=False).returncode: C.sh("git", "rebase", "--abort", check=False)   # [FIX] yarım rebase bırakma
        C.sh("git", "push", "-q", check=False)
    except Exception as e: print("prop commit:", e)

def ensure_scenes(v, T):
    """[CHANGED] ZORUNLU canlı sahne: kanca ve her bilgi paragrafı kendi 2D animasyonunu alır.
    Yazar istemediyse paragraf metninden sahne siparişi eklenir; draw_props (Claude Code) çizer."""
    plan = v["plan"]; base = re.sub(r"[^a-z0-9_]", "", C.slug(v["title"]).lower().replace("-", "_"))[:24].strip("_") or "avel"
    paras = [re.sub(r"\[[^\]]*\]", "", x).strip() for x in re.split(r"\n\s*\n", v["script"].strip())]
    specs = plan.setdefault("new_props", [])
    def order(name, text, kanca=False):
        if not any(x.get("name") == name for x in specs):
            specs.append({"name": name, "anim": True, "args": {}, "desc": ("Bu cümlelerde anlatılan YANLIŞIN YAPILDIĞI ANI canlandır (kişi yanlışı yaparken, sonucu başlar): " if kanca
                          else "Bu paragrafta anlatılanı adım adım canlandır (nesneler/insan/kesit, olay t ile ilerler): ") + text})
    if not T.is_anim(plan.get("hook_prop")) and paras:
        plan["hook_prop"] = {"name": f"{base}_kanca", "args": {}}; order(f"{base}_kanca", paras[0], True)
    rule = next((i for i in range(2, len(paras) - 1) if paras[i].lower().startswith("kural")), None)
    fps = [i for i in range(2, len(paras) - 1) if i != rule]
    facts = plan.setdefault("facts", [])
    while len(facts) < len(fps): facts.append({"chips": []})
    for n, i in enumerate(fps):
        if not T.is_anim(facts[n].get("prop")):
            nm = (facts[n].get("prop") or {}).get("name")
            if nm and any(x.get("name") == nm and x.get("anim") for x in specs): continue   # yazar istedi, birazdan çizilecek
            facts[n]["prop"] = {"name": f"{base}_s{n + 1}", "args": {}}; order(f"{base}_s{n + 1}", paras[i])


def build_avel(v, d):
    import writer, template as T
    if CLOUD_RULES not in writer.AVEL_RULES: writer.AVEL_RULES += CLOUD_RULES
    if not v.get("script") or not v.get("plan") or v["plan"].get("style") in ("cine", "flow") or v["plan"].get("clips") or v["plan"].get("sets"):   # [CHANGED] eski akış planları da yeniden yazılır
        res = writer.write(v["title"], v.get("category", ""), "", {"webSearch": True, "claudeModel": "", "anthropicKey": ""}, AI.claude_http, _AnyProps(T.PROPS), notes=v.get("notes", ""))
        v.update(res)
    if not T.is_anim(v["plan"].get("hook_prop")) or any(not T.is_anim(f.get("prop")) for f in v["plan"].get("facts", [])) or v["plan"].get("new_props"):
        ensure_scenes(v, T); draw_props(v["plan"], T)   # [CHANGED] canlı sahneler zorunlu (eski planlar da yeniden üretimde alır)
        C.update(v["id"], script=v["script"], plan=v["plan"], post=v.get("post"))
    # [FIX] "olum" beat: Avel centred and fully in frame (engine default dolly-zoom on Avel), not a camera aimed at some prop
    om = (v["plan"].get("sets") or {}).get("olum")
    if isinstance(om, dict) and "screen" not in om:
        om = {k: x for k, x in om.items() if k not in ("cam", "focus", "to", "zoom", "then", "shots")}
        om.update(avel="center", avel_x=540); v["plan"]["sets"]["olum"] = om
    v["plan"].setdefault("cover", {}).setdefault("marks", False)   # [CHANGED] kapakta kırmızı halka/"?"/kırmızı etiket yok (16.12 sonrası)
    AI.tts(v["script"], DB["settings"]["voices"]["avel"], DB["settings"]["tts"], os.path.join(d, "ses.mp3"))
    T.build(v["plan"], v["script"], os.path.join(d, "ses.mp3"), d, no=v.get("no"), log=print)
    post = v.get("post") or {}
    return ((post.get("ig_desc") or "") + "\n\n" + (post.get("ig_tags") or "")).strip()

def build_minik(v, d):
    import minik_cloud                                  # 2D Minik Yuvalar (cloud)
    return minik_cloud.build(v, d, DB["settings"], AI)

# [CHANGED] kanca testi: her video bir kanca türüyle yazılır (en az denenen tür önce), istatistikte türler karşılaştırılır
HOOKS = {
    # [CHANGED] Avel: veri "Abi ..." açılışlarını destekliyo (köprü 30B, protein 18B, diploma 13B; soru açılışları 0,3–2,8B). Test bu kalıbın içinde sürer.
    "avel": {"abi_sahne": 'P1: Avel yanlışı YAPARKEN tek kısa sahne cümlesi ("Avel köprüye giriyo, HGS bakiyesi bitmiş."), hemen ardından Avel\'in sözü: "Abi ..." (kendinden emin, yanlış inanç). Sonra P2 "Olum mal mısın?"',
             "abi_direkt": 'P1\'in İLK KELİMESİ "Abi": Avel\'in yanlış inancı doğrudan alıntı ("Abi şarj aleti prizde kalsa ne olcak ya, elektrik yakmaz."). Sahne cümlesi YOK. Sonra P2 "Olum mal mısın?"',
             # [CHANGED] kanalın en çok izlenen videosunun açılışı (338B): "Ne kadar tıraş olursam sakalım o kadar gür çıkar."
             "inanis": 'P1 herkesin duyduğu HALK İNANIŞINI Avel\'in ağzından, sebep-sonuç kuran TEK kısa cümleyle söyler; "Abi" kelimesi YOK ("Ne kadar tıraş olursam sakalım o kadar gür çıkar.", "Lastiğin üstünde 51 PSI yazıyor, o kadar basarım."). Kapak ve ig_desc 1. satırı da bu cümleden, "ABİ" olmadan. Sonra P2 "Olum mal mısın?"'},
    "minik": {"yasak": '1. cümle KESİN YASAK kalıbında ("... asla ... yapma." / "... asla ...")',
              "ters": '1. cümle TERS KÖŞE ipucu kalıbında ("... şunu yap" ama şaşırtıcı)',
              "yanilgi": '1. cümle YAYGIN YANILGI kalıbında ("Herkes ... sanıyor.")',
              "sir": '1. cümle GÜNDELİK DAVRANIŞIN SIRRI kalıbında ("... neden hep ...?")',
              "sorun": '1. cümle SORUN kalıbında ("... koydun ve artık ...")'}}


def pick_hook(ch):
    used = [x.get("hookType") for x in DB["videos"] if x.get("channel") == ch and x.get("hookType")]
    return min(HOOKS[ch], key=lambda k: (used.count(k), list(HOOKS[ch]).index(k)))


def produce(vid):
    global DB
    DB = C.load(); v = next(x for x in DB["videos"] if x["id"] == vid)
    d = os.path.join(WORK, vid); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    if not v.get("script") and v["channel"] in HOOKS:                 # [CHANGED] yeni metin → kanca türü seç
        ht = v.get("hookType") or pick_hook(v["channel"])
        v["hookType"] = ht; v["notes"] = (v.get("notes") or "") + "\nKANCA (zorunlu): " + HOOKS[v["channel"]][ht]
        C.update(vid, hookType=ht)
    caption = (build_avel if v["channel"] == "avel" else build_minik)(v, d)
    # smaller file for the upload (same look), cover from the engine
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "video.mp4"), "-c:v", "libx264", "-crf", "21", "-maxrate", "9M", "-bufsize", "18M", "-preset", "medium",   # [FIX] film grain made 300+ MB files; cap ~9 Mbit/s for Instagram
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", os.path.join(d, "final.mp4")], check=True)
    os.replace(os.path.join(d, "final.mp4"), os.path.join(d, "video.mp4"))
    open(os.path.join(d, "aciklama.txt"), "w", encoding="utf-8").write(caption)
    tag = f"v-{vid}"; C.upload(tag, f"{v['title']}", [os.path.join(d, f) for f in ("video.mp4", "kapak.png", "aciklama.txt") if os.path.exists(os.path.join(d, f))])
    v = C.update(vid, release=tag, caption=caption)
    review = int(C.load()["settings"].get("reviewMinutes", 120))
    when = max(C.due(v) or C.now(), C.now() + datetime.timedelta(minutes=review))
    n = C.notify(dict(v, release=tag), when)
    C.update(vid, status="plan", issue=n, date=str(when.date()), time=when.strftime("%H:%M"))
    print("hazır:", vid, when)

def release(vid, err):
    """[CHANGED] a failed automatic video gives its topic back (first in line again) instead of piling up as 'hata'"""
    C.sh("git", "pull", "-q", "--rebase", check=False); db = C.load()
    v = next((x for x in db["videos"] if x["id"] == vid), None)
    if v is None: return
    if "quota_exceeded" in err and v.get("script"):   # [CHANGED] metin hazır: atma, kredi gelince devam eder
        v.update(status="hata", error=err[-300:]); C.save(db); C.commit(f"{vid}: kredi bekliyor"); return
    t = next((x for x in db["topics"] if x["id"] == v.get("topicId")), None)
    if t: t["status"] = "bekliyor"; t.pop("videoId", None); t["lastError"] = err[-300:]
    db["videos"].remove(v); C.save(db); C.commit(f"{vid}: hata, konu geri alındı")

if __name__ == "__main__":
    import ai as AI
    C.sh("git", "pull", "-q", "--rebase", check=False)
    args = [a for a in sys.argv[1:] if not a.startswith("--kanal=")]
    only = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--kanal=")), "")   # [CHANGED] panel: per-channel "Şimdi üret"
    if args:   # [CHANGED] virgülle birden çok video: "id1,id2"
        bad = 0
        for vid_ in [x.strip() for x in args[0].split(",") if x.strip()]:
            old_ = next((x for x in C.load()["videos"] if x["id"] == vid_), {})
            C.update(vid_, status="uretiliyor")             # [CHANGED] panelde "üretiliyor" görünsün, bekçi bu arada paylaşmasın
            try: produce(vid_)
            except Exception:
                traceback.print_exc(); bad += 1
                C.update(vid_, status="plan" if old_.get("release") else "hata", error=traceback.format_exc()[-300:])   # [FIX] eski video planda kalır
        sys.exit(1 if bad else 0)
    left, reset = AI.credits(); print("ElevenLabs kalan kredi:", left, "yenilenme:", reset)
    if left is not None and left < 400:   # [CHANGED] kredi yoksa metin/sahne üretip yarıda kalma; bir kez haber ver
        title = "⚠️ ElevenLabs kredisi bitti, yeni video üretilemiyor"
        if title not in (C.gh("issue", "list", "--state", "open", "--limit", "100", "--json", "title", "-q", ".[].title") or ""):
            C.gh("issue", "create", "-t", title, "-b", f"@{C.OWNER} Kalan kredi: {left}. Yenilenme: {reset or 'bilinmiyor'}. Hazır videolar saatinde paylaşılmaya devam eder.")
        sys.exit(0)
    db = C.load(); jobs = []
    for ch in ("avel", "minik"):
        if only and ch != only: continue
        if db["settings"].get("paused", {}).get(ch): continue
        if ch == "minik" and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minik_cloud.py")): continue
        for when in (slots_ahead(db, ch, 96)[:1] if only else slots_ahead(db, ch)):   # panel button: the next free slot, one video
            w = next((x for x in db["videos"] if x["channel"] == ch and x.get("status") == "hata" and x.get("script")
                      and "quota_exceeded" in (x.get("error") or "") and x["id"] not in jobs), None)
            if w:   # [CHANGED] kredi yüzünden yarım kalan (metni hazır) video önce tamamlanır
                w.update(date=when.strftime("%Y-%m-%d"), time=when.strftime("%H:%M"), status="uretiliyor"); jobs.append(w["id"]); continue
            t = next_topic(db, ch)
            if not t: print(ch, ": konu kalmadı"); break
            jobs.append(new_video(db, ch, t, when)["id"])
    C.save(db); C.commit("yeni videolar sıraya alındı")
    failed = 0
    for vid in jobs:
        try: produce(vid)
        except Exception:
            traceback.print_exc(); failed += 1; err = traceback.format_exc()[-600:]
            if "quota_exceeded" in err:   # [CHANGED] kredi bitti: kalanları boşuna yazdırma, konuları geri ver, bir kez haber ver
                for x in jobs[jobs.index(vid):]: release(x, err)
                title = "⚠️ ElevenLabs kredisi bitti, yeni video üretilemiyor"
                if title not in (C.gh("issue", "list", "--state", "open", "--limit", "100", "--json", "title", "-q", ".[].title") or ""):
                    C.gh("issue", "create", "-t", title, "-b", f"@{C.OWNER} Hazır videolar saatinde paylaşılır; yeni üretim kredi gelince kendiliğinden sürer.")
                break
            release(vid, err)
    sys.exit(1 if failed else 0)
