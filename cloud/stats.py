"""[CHANGED] Instagram istatistikleri: her kanalın son 40 paylaşımı + takipçi sayısı → data/db.json "stats".
Panelde haftalık tablo için. Anahtarlar sadece ortam değişkeninden okunur, yazdırılmaz.
Kullanım: python cloud/stats.py"""
import datetime, json, os, sys, urllib.parse, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "studio"))
import cloudlib as C
import igpost

TOKENS = {"minik": os.environ.get("IG_MINIK_TOKEN", "").strip(), "avel": os.environ.get("IG_AVEL_TOKEN", "").strip()}
METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "ig_reels_avg_watch_time",   # [FIX] follows/profile_visits Reels için yok
           "ig_reels_video_view_total_time", "reels_skip_rate"]   # [CHANGED] izleme süresi + ilk 3 sn geçme oranı (desteklenmeyen atlanır)


def get(host, path, **q):
    url = f"https://{host}/{igpost.V}/{path}?" + urllib.parse.urlencode(q)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try: msg = json.load(e).get("error", {}).get("message", "")
        except Exception: msg = ""
        raise RuntimeError(f"HTTP {e.code}: {msg}")


BAD = set()   # Instagram'ın desteklemediği metrikler (bir kez öğrenilir, sonraki videolarda istenmez)
ERR = {}      # [FIX] metrik neden gelmedi: Meta'nın mesajı panelde görünsün


def insights(host, tok, mid):
    """tek istekte dener; Instagram bir metriği desteklemezse tek tek ister (desteklenmeyen atlanır)"""
    out = {}
    def put(data):
        for m in data:
            vals = m.get("values") or [{}]
            out[m["name"]] = vals[0].get("value", m.get("total_value", {}).get("value"))
    try:
        put(get(host, f"{mid}/insights", metric=",".join(k for k in METRICS if k not in BAD), access_token=tok).get("data", []))
    except RuntimeError:
        for k in [k for k in METRICS if k not in BAD]:
            try: put(get(host, f"{mid}/insights", metric=k, access_token=tok).get("data", []))
            except RuntimeError as e: BAD.add(k); ERR[k] = str(e)[:160]
    return out



def daily(host, tok, uid, old):
    """[CHANGED] hesap düzeyi günlük veri (video başına yok): profil ziyareti, erişim, takip/takipten çıkma.
    Eksik günleri (en fazla 14 gün geri) doldurur; bugün yarım gün olduğu için dün dahil sayılır."""
    have = {d["date"]: d for d in old}
    out = dict(have); errs = {}
    today = C.now().replace(hour=0, minute=0, second=0, microsecond=0)
    for back in range(14, 0, -1):
        day = today - datetime.timedelta(days=back); key = day.strftime("%Y-%m-%d")
        if key in have and back > 2: continue                    # son 2 gün Instagram'da geç kesinleşir, yeniden çek
        since, until = int(day.timestamp()), int((day + datetime.timedelta(days=1)).timestamp())
        row = dict(have.get(key, {}), date=key)
        for metric, extra in (("profile_views,reach,accounts_engaged", {}), ("follows_and_unfollows", {"breakdown": "follow_type"})):
            try:
                data = get(host, f"{uid}/insights", metric=metric, period="day", metric_type="total_value",
                           since=since, until=until, access_token=tok, **extra).get("data", [])
                for m in data:
                    tv = m.get("total_value") or {}
                    if m["name"] == "follows_and_unfollows":
                        for b in (tv.get("breakdowns") or [{}])[0].get("results", []):
                            kind = (b.get("dimension_values") or [""])[0]
                            row["follows" if kind == "FOLLOWER" else "unfollows"] = b.get("value")
                    else:
                        row[m["name"]] = tv.get("value")
            except RuntimeError as e:
                errs[metric.split(",")[0]] = str(e)[:160]
        out[key] = row
    return [out[k] for k in sorted(out)][-60:], errs

def channel(ch, db):
    tok = TOKENS.get(ch)
    if not tok: return None
    host, uid = igpost.host(tok), db["settings"]["ig"][ch]
    acc = get(host, uid, fields="followers_count,media_count", access_token=tok)
    media = get(host, f"{uid}/media", fields="id,caption,timestamp,permalink,media_product_type", limit=40, access_token=tok).get("data", [])
    titles = {v.get("igId"): v.get("title") for v in db["videos"] if v.get("igId")}
    hooks = {v.get("igId"): v.get("hookType") for v in db["videos"] if v.get("igId") and v.get("hookType")}   # [CHANGED] kanca testi
    rows = []
    for m in media:
        ins = insights(host, tok, m["id"])
        cap = (m.get("caption") or "").strip().splitlines()
        rows.append(dict(id=m["id"], url=m.get("permalink", ""), date=(m.get("timestamp") or "")[:10],
                         title=titles.get(m["id"]) or (cap[0][:70] if cap else ""), hook=hooks.get(m["id"]), **{k: ins.get(k) for k in METRICS}))
    old = (db.get("stats") or {}).get(ch) or {}
    today = C.now().strftime("%Y-%m-%d")
    hist = [h for h in old.get("history", []) if h.get("date") != today][-89:] + [{"date": today, "followers": acc.get("followers_count")}]
    days, derr = daily(host, tok, uid, old.get("daily", []))
    errs = dict(ERR, **{"günlük " + k: v for k, v in derr.items()}); BAD.clear(); ERR.clear()   # [FIX] her kanal kendi hatasını görsün
    return {"updated": C.now().strftime("%Y-%m-%d %H:%M"), "followers": acc.get("followers_count"), "history": hist, "media": rows,
            "errors": errs, "daily": days}


def main():
    C.sh("git", "pull", "-q", "--rebase", check=False)
    db = C.load(); res = {}
    for ch in ("minik", "avel"):
        try:
            r = channel(ch, db)
            if r: res[ch] = r; print(ch, "takipçi", r["followers"], "video", len(r["media"]))
        except Exception as e:
            print(ch, "istatistik alınamadı:", e)
    if not res: return
    C.sh("git", "pull", "-q", "--rebase", check=False)      # aynı desen: C.update gibi oku → yaz → commit
    db = C.load(); db.setdefault("stats", {}).update(res); C.save(db); C.commit("istatistik")


if __name__ == "__main__":
    main()
