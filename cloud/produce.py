"""Fill the posting slots of the next hours with finished videos, Mac-free.
python cloud/produce.py            → fill empty slots (scheduled run)
python cloud/produce.py <videoId>  → (re)produce one video now (panel button)"""
import os, sys, json, shutil, datetime, subprocess, traceback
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
Bu video Mac'siz, bulutta üretiliyo: 3D klip YOK. Şu kuralları YOK SAY: "3D'YE GEÇİŞ", "CINE STİLİ", "CINE METİN", "KANAL KURALI (Avel sadece kapakta)", plan.tempo, plan.clips, screen type "clip".
- plan.style = "flow". Hiçbir set'te {"screen": {"type": "clip"}} ve plan.clips OLMAYACAK.
- METİN YAPISI bölümündeki 7 paragraf düzeni geçerli (P1 "Avel diyo ki:", P2 "Olum mal mısın?", P3 "Bak şimdi,", P6 "Kural basit:", P7 "… avellere at gitsin."). A/B sorusu YOK.
- Avel videoda VAR ve her cümlede bir şey yapar: hook, olum, rule ve final set'lerinde "avel": "center"; acts ve gerektiğinde bubbles yaz (AVEL ANİMASYONU ve AKIŞ MODU kuralları).
- SAHNE KÜTÜPHANESİ'ndeki 2D mekanları (loc) kullan; konuyla ilgili mekanı seç (ev/ısınma → living, bedroom, kitchen; araba → parking, street; spor → gym). Her cümle ayrı çekim ("then"/"shots").
- olum set'i SADECE {"loc": ..., "mood": "alarm", "avel": "center"} olsun (cam/focus YAZMA, kamera Avel'e kendisi yaklaşır); plan.olum.chip ve plan.olum.bottom yaz (ör. chip ["FATURA ARTAR", "red", "x"], bottom ["kelime", "KISA AÇIKLAMA", "amber"]).
- facts: üç gerçek sahnesi; en az ikisi resimli kart (card) kullansın, kart konuyu gösterir (fatura/ödeme → doc, oran/sayı → stat, aşamalar → timeline, uyarı → alert …; listede olmayan kart türü UYDURMA). Diğerinde big + chips.
- plan.rule (2–3 madde) ve plan.end (3 satır) yaz. Örnek akış: boyun/bel çıtlatma ve HGS videoları (Kasım 2026).
"""

def build_avel(v, d):
    import writer, template as T
    if CLOUD_RULES not in writer.AVEL_RULES: writer.AVEL_RULES += CLOUD_RULES
    if not v.get("script") or not v.get("plan") or v["plan"].get("style") == "cine" or v["plan"].get("clips"):
        res = writer.write(v["title"], v.get("category", ""), "", {"webSearch": True, "claudeModel": "", "anthropicKey": ""}, AI.claude_http, T.PROPS, notes=v.get("notes", ""))
        v.update(res); C.update(v["id"], script=v["script"], plan=v["plan"], post=v.get("post"))
    # [FIX] "olum" beat: Avel centred and fully in frame (engine default dolly-zoom on Avel), not a camera aimed at some prop
    om = (v["plan"].get("sets") or {}).get("olum")
    if isinstance(om, dict) and "screen" not in om:
        om = {k: x for k, x in om.items() if k not in ("cam", "focus", "to", "zoom", "then", "shots")}
        om.update(avel="center", avel_x=540); v["plan"]["sets"]["olum"] = om
    AI.tts(v["script"], DB["settings"]["voices"]["avel"], DB["settings"]["tts"], os.path.join(d, "ses.mp3"))
    T.build(v["plan"], v["script"], os.path.join(d, "ses.mp3"), d, no=v.get("no"), log=print)
    post = v.get("post") or {}
    return ((post.get("ig_desc") or "") + "\n\n" + (post.get("ig_tags") or "")).strip()

def build_minik(v, d):
    import minik_cloud                                  # 2D Minik Yuvalar (cloud)
    return minik_cloud.build(v, d, DB["settings"], AI)

def produce(vid):
    global DB
    DB = C.load(); v = next(x for x in DB["videos"] if x["id"] == vid)
    d = os.path.join(WORK, vid); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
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
    t = next((x for x in db["topics"] if x["id"] == v.get("topicId")), None)
    if t: t["status"] = "bekliyor"; t.pop("videoId", None); t["lastError"] = err[-300:]
    db["videos"].remove(v); C.save(db); C.commit(f"{vid}: hata, konu geri alındı")

if __name__ == "__main__":
    import ai as AI
    C.sh("git", "pull", "-q", "--rebase", check=False)
    args = [a for a in sys.argv[1:] if not a.startswith("--kanal=")]
    only = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--kanal=")), "")   # [CHANGED] panel: per-channel "Şimdi üret"
    if args:
        produce(args[0]); sys.exit()
    db = C.load(); jobs = []
    for ch in ("avel", "minik"):
        if only and ch != only: continue
        if db["settings"].get("paused", {}).get(ch): continue
        if ch == "minik" and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minik_cloud.py")): continue
        for when in (slots_ahead(db, ch, 96)[:1] if only else slots_ahead(db, ch)):   # panel button: the next free slot, one video
            t = next_topic(db, ch)
            if not t: print(ch, ": konu kalmadı"); break
            jobs.append(new_video(db, ch, t, when)["id"])
    C.save(db); C.commit("yeni videolar sıraya alındı")
    failed = 0
    for vid in jobs:
        try: produce(vid)
        except Exception:
            traceback.print_exc(); failed += 1
            release(vid, traceback.format_exc()[-600:])
    sys.exit(1 if failed else 0)
