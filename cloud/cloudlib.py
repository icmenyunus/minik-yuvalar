"""Shared helpers for the cloud studio (runs on GitHub's ubuntu runners; no Mac needed).
The single source of truth is data/db.json in this repo; the web panel (docs/) edits the same file."""
import json, os, re, subprocess, time, datetime, unicodedata
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "db.json")
TZ = ZoneInfo("Europe/Istanbul")
REPO = os.environ.get("GITHUB_REPOSITORY", "icmenyunus/minik-yuvalar")
OWNER = REPO.split("/")[0]

def now(): return datetime.datetime.now(TZ)
def load(): return json.load(open(DB, encoding="utf-8"))
def save(db):
    tmp = DB + ".tmp"; json.dump(db, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, DB)

def sh(*cmd, check=True, capture=False, **kw):
    r = subprocess.run(cmd, check=check, text=True, capture_output=capture, **kw)
    return r.stdout.strip() if capture else r

def commit(msg):
    """commit data/db.json and push; on a race with the panel, rebase onto the new version and retry"""
    sh("git", "add", "data/db.json")
    if not sh("git", "status", "--porcelain", "data/db.json", capture=True): return
    sh("git", "-c", "user.name=minik-bot", "-c", "user.email=bot@users.noreply.github.com", "commit", "-qm", msg)
    for _ in range(5):
        if subprocess.run(["git", "push", "-q"]).returncode == 0: return
        sh("git", "pull", "-q", "--rebase", "-X", "theirs")
        time.sleep(2)
    raise RuntimeError("git push failed")

def update(vid, **fields):
    """re-read db (panel may have edited it), change one video, save + commit"""
    sh("git", "pull", "-q", "--rebase", check=False)
    db = load(); v = next(x for x in db["videos"] if x["id"] == vid); v.update(fields)
    v["updated"] = now().strftime("%Y-%m-%dT%H:%M:%S"); save(db); commit(f"{vid}: {fields.get('status', 'update')}")
    return v

def slug(s):
    s = unicodedata.normalize("NFKD", s.replace("ı", "i").replace("İ", "I")).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:60]

def due(v):
    """scheduled datetime of a video (Istanbul time) or None"""
    if not (v.get("date") and v.get("time")): return None
    try: return datetime.datetime.strptime(f"{v['date']} {v['time']}", "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
    except ValueError: return None

# ---------- GitHub: releases hold the files, issues are the phone notification ----------
def gh(*args, capture=True): return sh("gh", *args, "-R", REPO, capture=capture)

def upload(tag, title, files):
    subprocess.run(["gh", "release", "delete", tag, "-y", "--cleanup-tag", "-R", REPO], capture_output=True)
    sh("gh", "release", "create", tag, *files, "-t", title, "-n", "Otomatik üretildi.", "-R", REPO)

def download(tag, name, dest):
    if tag.startswith("repo:"):   # [CHANGED] Mac'ten taşınan videolar repoda durur (release yerine)
        import shutil; shutil.copy(os.path.join(ROOT, tag[5:], name), dest); return
    sh("gh", "release", "download", tag, "-p", name, "-D", dest, "--clobber", "-R", REPO)

def notify(v, when):
    """open an issue that mentions the owner → push notification in the GitHub app. Closing it cancels the post."""
    url = f"https://github.com/{REPO}/releases/tag/{v['release']}"
    ch = "Minik Yuvalar" if v["channel"] == "minik" else "Avel Gibi"
    body = (f"@{OWNER} **{ch}** videosu hazır: **{v['title']}**\n\n"
            f"📅 Paylaşım: **{when:%d.%m %H:%M}** (İstanbul)\n\n▶️ Video ve kapak: {url}\n\n"
            f"Paylaşılmasın istiyorsan **bu kaydı kapat** (Close issue). Saati panelden değiştirebilirsin.")
    out = gh("issue", "create", "-t", f"🎬 {ch}: {v['title']} — {when:%d.%m %H:%M}", "-b", body)
    return int(out.rstrip("/").split("/")[-1])

def issue_closed(n):
    try: return gh("issue", "view", str(n), "--json", "state", "-q", ".state") == "CLOSED"
    except Exception: return False

def comment_close(n, text):
    subprocess.run(["gh", "issue", "close", str(n), "-c", text, "-R", REPO], capture_output=True)
