"""Instagram Reels publisher (Instagram API with Instagram Login, resumable upload: no public video URL needed).
Used by the panel for Avel Gibi and Minik Yuvalar (one account + token each, stored only in data/settings.json)."""
import json
import time
import urllib.parse
import urllib.request
import urllib.error

V = "v23.0"


def _req(url, data=None, headers=None, method=None, timeout=300):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method or ("POST" if data is not None else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            m = json.loads(body).get("error", {}).get("message") or body
        except ValueError:
            m = body
        raise RuntimeError(f"Instagram {e.code}: {m}"[:300])


def refresh(token):
    """long-lived token → new 60-day token (works once the token is ≥24 h old)"""
    q = urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": token})
    return _req(f"https://graph.instagram.com/refresh_access_token?{q}")["access_token"]


def host(token):
    """[CHANGED] Instagram-login tokens (IG…) live on graph.instagram.com, Facebook-login tokens (EAA…) on graph.facebook.com"""
    return "graph.facebook.com" if token.strip().startswith("EAA") else "graph.instagram.com"


def publish(user_id, token, video_path, caption, log=lambda m: None, cover_url=None, at=None, video_url=None):
    """returns {"id","permalink"}. at: epoch saniye — video önceden yüklenir, tam bu anda yayınlanır"""
    token = token.strip(); G = host(token)
    size = __import__("os").path.getsize(video_path)
    log("Instagram: video hazırlanıyor…")
    c = _req(f"https://{G}/{V}/{user_id}/media",
             urllib.parse.urlencode(dict({"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true",
                                          "access_token": token, "is_ai_generated": "true"},   # [CHANGED] Instagram "AI info" label (videos are AI-made)
                                         **({"cover_url": cover_url} if cover_url else {}))).encode())   # [CHANGED] our own cover
    cid, uri = c["id"], c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{V}/{c['id']}"
    log("Instagram: video yükleniyor…")
    with open(video_path, "rb") as f:
        data = f.read()
    try:
        _req(uri, data, {"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"}, timeout=600)
    except RuntimeError as e:   # [FIX] yükleme sunucusu "ProcessingFailedError" verirse: Instagram videoyu herkese açık linkten kendisi çeksin
        if not video_url: raise
        log(f"Instagram: yükleme reddedildi ({str(e)[:80]}), linkten deneniyor…")
        c = _req(f"https://{G}/{V}/{user_id}/media",
                 urllib.parse.urlencode(dict({"media_type": "REELS", "video_url": video_url, "caption": caption, "share_to_feed": "true",
                                              "access_token": token, "is_ai_generated": "true"},
                                             **({"cover_url": cover_url} if cover_url else {}))).encode())
        cid = c["id"]
    for i in range(60):
        time.sleep(10)
        st = _req(f"https://{G}/{V}/{cid}?" + urllib.parse.urlencode({"fields": "status_code,status", "access_token": token}))
        log(f"Instagram: işleniyor ({st.get('status_code')})…")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram videoyu reddetti: {st.get('status')}")
    else:
        raise RuntimeError("Instagram 10 dakikada hazır olmadı")
    if at and at > time.time():   # [CHANGED] tam saatinde yayınla (yükleme önceden bitti)
        log(f"Instagram: hazır, {int(at - time.time())} sn sonra yayınlanacak")
        time.sleep(at - time.time())
    log("Instagram: yayınlanıyor…")
    m = _req(f"https://{G}/{V}/{user_id}/media_publish", urllib.parse.urlencode({"creation_id": cid, "access_token": token}).encode())
    mid = m["id"]
    try:
        pl = _req(f"https://{G}/{V}/{mid}?" + urllib.parse.urlencode({"fields": "permalink", "access_token": token})).get("permalink", "")
    except RuntimeError:
        pl = ""
    return {"id": mid, "permalink": pl}
