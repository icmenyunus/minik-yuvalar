"""Post due videos to Instagram (every 15 min). A video whose notification issue was closed is cancelled."""
import os, sys, datetime, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudlib as C   # [FIX] studio/engine has its own common.py
sys.path.insert(0, os.path.join(C.ROOT, "studio"))
import igpost

TOKENS = {"minik": os.environ.get("IG_MINIK_TOKEN", "").strip(), "avel": os.environ.get("IG_AVEL_TOKEN", "").strip()}   # [FIX] pasted secrets may end with a newline

def cover_url(v, d):
    """[CHANGED] Instagram takes the Reel cover only as a public image URL: put a JPEG of the cover in covers/ and use its raw link"""
    try:
        C.download(v["release"], "kapak.png", d)
        os.makedirs(os.path.join(C.ROOT, "covers"), exist_ok=True); rel = f"covers/{v['id']}.jpg"
        from PIL import Image   # [FIX] ffmpeg yerine
        Image.open(os.path.join(d, "kapak.png")).convert("RGB").save(os.path.join(C.ROOT, rel), quality=88)
        C.sh("git", "add", rel); C.sh("git", "-c", "user.name=minik-bot", "-c", "user.email=bot@users.noreply.github.com", "commit", "-qm", f"kapak {v['id']}", check=False)   # [FIX] aynı kapak zaten varsa da link kullanılsın
        C.sh("git", "pull", "-q", "--rebase"); C.sh("git", "push", "-q")
        return f"https://raw.githubusercontent.com/{C.REPO}/main/{rel}"
    except Exception:
        traceback.print_exc(); return None          # no cover is better than no post

LEAD = datetime.timedelta(minutes=60)     # [CHANGED] saatinden 60 dk öncesine kadar başlayan çalışma o videoyu bekler
PREP = datetime.timedelta(minutes=12)     # yükleme + Instagram işleme payı (genelde 2-5 dk)
GIT = threading.Lock()                    # aynı anda iki video paylaşılırsa git yazımları sırayla

def post(vid, force):
    """[CHANGED] tek video: saatine 12 dk kalana kadar bekle, planı tekrar oku, yükle, tam saatinde yayınla"""
    try:
        with GIT: v = next(x for x in C.load()["videos"] if x["id"] == vid)
        t = C.due(v)
        if not force and t and t - PREP > C.now():
            time.sleep((t - PREP - C.now()).total_seconds())
            with GIT:
                C.sh("git", "pull", "-q", "--rebase", check=False)
                v = next((x for x in C.load()["videos"] if x["id"] == vid), None)
            if not v or v.get("status") != "plan" or C.due(v) != t:   # bu arada panelden durduruldu / saati değişti
                print(vid, "plan değişti, atlandı"); return
        if v.get("issue") and C.issue_closed(v["issue"]):
            with GIT: C.update(vid, status="durdu")
            return
        tok = TOKENS.get(v["channel"])
        if not tok: print("token yok (secret eklenmemiş):", v["channel"]); return
        d = os.path.join(C.ROOT, "_work", vid); os.makedirs(d, exist_ok=True)
        C.download(v["release"], "video.mp4", d)
        with GIT: cover = cover_url(v, d)
        at = None if force or not t else t.timestamp()
        rel = v["release"]   # [FIX] yedek yol: Instagram videoyu bu linkten çeker
        vurl = f"https://raw.githubusercontent.com/{C.REPO}/main/{rel[5:]}/video.mp4" if rel.startswith("repo:") else f"https://github.com/{C.REPO}/releases/download/{rel}/video.mp4"
        for k in range(3):   # [FIX] Instagram bazen "ProcessingFailedError" veriyo: 3 dk arayla 3 deneme
            try:
                res = igpost.publish(C.load()["settings"]["ig"][v["channel"]], tok, os.path.join(d, "video.mp4"), v.get("caption", ""),
                                     log=lambda m: print(vid, m), cover_url=cover, at=at, video_url=vurl)
                break
            except Exception:
                if k == 2: raise
                traceback.print_exc(); print(vid, "tekrar denenecek"); time.sleep(180)
        with GIT:
            C.update(vid, status="yayin", igId=res.get("id"), igUrl=res.get("permalink"), postedAt=C.now().strftime("%Y-%m-%d %H:%M"), error="")   # [FIX] clear an earlier failed try
            if v.get("issue"): C.comment_close(v["issue"], f"✅ Paylaşıldı: {res.get('permalink') or ''}")
    except Exception:
        traceback.print_exc()        # [CHANGED] shown on the panel; no red run every 15 min while Instagram is down
        with GIT: C.update(vid, error="Instagram: " + traceback.format_exc().strip().splitlines()[-1][-300:])

def main(force=None):
    C.sh("git", "pull", "-q", "--rebase", check=False)
    db = C.load(); now = C.now(); jobs = []
    for v in db["videos"]:
        if v.get("where") != "cloud" or v.get("status") != "plan": continue
        if force and v["id"] != force: continue
        t = C.due(v)
        if not force and (not t or t > now + LEAD): continue
        if not force and now - t > datetime.timedelta(hours=6):          # missed by far: leave it for the panel
            C.update(v["id"], status="kacti"); continue
        jobs.append(threading.Thread(target=post, args=(v["id"], force)))
    for j in jobs: j.start()          # aynı saatteki iki kanal birlikte, tam saatinde
    for j in jobs: j.join()

def watch(hours=5.2):
    """[CHANGED] GitHub'ın 15 dk'lık zamanlayıcısı güvenilmez (saatlerce atlıyor). Bekçi: ~5 saat açık kalır,
    her dakika planı okur, saati yaklaşan videoyu tam saatinde paylaşır; 02:00 ve 14:00'te üretimi başlatır.
    Bitince workflow kendini yeniden başlatır."""
    end = C.now() + datetime.timedelta(hours=hours); started, jobs, fired = set(), [], set()
    while C.now() < end:
        try:
            with GIT:
                C.sh("git", "pull", "-q", "--rebase", check=False)
                vids = [dict(v) for v in C.load()["videos"]]
            now = C.now()
            for v in vids:
                if v.get("where") != "cloud" or v.get("status") != "plan" or v["id"] in started: continue
                t = C.due(v)
                if not t or t > now + LEAD or t > end: continue        # sonraki bekçiye kalır
                if now - t > datetime.timedelta(hours=6):
                    with GIT: C.update(v["id"], status="kacti")
                    started.add(v["id"]); continue
                started.add(v["id"]); j = threading.Thread(target=post, args=(v["id"], None)); j.start(); jobs.append(j)
            key = now.strftime("%Y-%m-%d %H")
            if now.hour == 9 and ("st" + key) not in fired:                  # [CHANGED] her sabah 09:00 istatistik
                fired.add("st" + key)
                try:
                    import stats
                    with GIT: stats.main()
                except Exception: traceback.print_exc()
            if 8 <= now.hour <= 23 and now.minute >= 5 and ("cm" + key) not in fired:   # [CHANGED] saatte bir yorum yanıtları
                fired.add("cm" + key)
                try:
                    import comments, importlib; importlib.reload(comments)   # [FIX] kod düzeltmesi bekçi yeniden başlamadan geçerli olsun
                    with GIT: comments.run()
                except Exception: traceback.print_exc()
            if now.hour in (2, 14) and now.minute < 30 and key not in fired:   # üretim zamanı
                fired.add(key); print("üretim başlatılıyor", key)
                C.sh("gh", "workflow", "run", "produce.yml", "--ref", "main", "-R", C.REPO, check=False)
        except Exception:
            traceback.print_exc()
        time.sleep(60)
    for j in jobs: j.join()

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else ""
    if a == "--watch": watch()
    else: main(a or None)
