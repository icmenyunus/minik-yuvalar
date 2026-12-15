"""Post due videos to Instagram (every 15 min). A video whose notification issue was closed is cancelled."""
import os, sys, datetime, traceback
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
        C.sh("ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "kapak.png"), "-q:v", "3", os.path.join(C.ROOT, rel))
        C.sh("git", "add", rel); C.sh("git", "-c", "user.name=minik-bot", "-c", "user.email=bot@users.noreply.github.com", "commit", "-qm", f"kapak {v['id']}")
        C.sh("git", "pull", "-q", "--rebase"); C.sh("git", "push", "-q")
        return f"https://raw.githubusercontent.com/{C.REPO}/main/{rel}"
    except Exception:
        traceback.print_exc(); return None          # no cover is better than no post

def main(force=None):
    C.sh("git", "pull", "-q", "--rebase", check=False)
    db = C.load(); now = C.now(); bad = 0
    for v in db["videos"]:
        if v.get("where") != "cloud" or v.get("status") != "plan": continue
        if force and v["id"] != force: continue
        t = C.due(v)
        if not force and (not t or t > now): continue
        if not force and now - t > datetime.timedelta(hours=6):          # missed by far: leave it for the panel
            C.update(v["id"], status="kacti"); continue
        if v.get("issue") and C.issue_closed(v["issue"]):
            C.update(v["id"], status="durdu"); continue
        tok = TOKENS.get(v["channel"])
        if not tok: print("token yok (secret eklenmemiş):", v["channel"]); continue
        try:
            d = os.path.join(C.ROOT, "_work", v["id"]); os.makedirs(d, exist_ok=True)
            C.download(v["release"], "video.mp4", d)
            cover = cover_url(v, d)
            res = igpost.publish(db["settings"]["ig"][v["channel"]], tok, os.path.join(d, "video.mp4"), v.get("caption", ""), log=print, cover_url=cover)
            C.update(v["id"], status="yayin", igId=res.get("id"), igUrl=res.get("permalink"), postedAt=C.now().strftime("%Y-%m-%d %H:%M"), error="")   # [FIX] clear an earlier failed try
            if v.get("issue"): C.comment_close(v["issue"], f"✅ Paylaşıldı: {res.get('permalink') or ''}")
        except Exception:
            traceback.print_exc()        # [CHANGED] shown on the panel; no red run every 15 min while Instagram is down
            C.update(v["id"], error="Instagram: " + traceback.format_exc().strip().splitlines()[-1][-300:])
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
