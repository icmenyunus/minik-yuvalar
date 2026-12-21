"""Instagram anahtarlarının süresini kontrol eder (anahtarın kendisini asla yazdırmaz).
EAA… (Facebook türü) anahtarlar yenilenemez; süresi debug_token ile okunur.
IG… (Instagram türü) anahtarlar refresh_access_token ile yenilenir.
Çıktı: her satır  AD<TAB>durum<TAB>mesaj   (durum: ok | yeni:<token dosyası> | uyari)"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

WARN_DAYS = 10

def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:   # [FIX] Meta'nın kendi hata mesajını göster (anahtar yazılmaz)
        try: msg = json.load(e).get("error", {}).get("message", "")
        except Exception: msg = ""
        raise RuntimeError(f"HTTP {e.code}: {msg}" if msg else f"HTTP {e.code}")

def expiry(tok):
    """EAA anahtar için bitiş zamanı (epoch). 0 = süresiz. Hata olursa exception."""
    q = urllib.parse.urlencode({"input_token": tok, "access_token": tok})
    d = _get("https://graph.facebook.com/v23.0/debug_token?"  # [FIX] sürümlü adres
                  + q)["data"]
    if not d.get("is_valid", False):
        raise RuntimeError("anahtar geçersiz: " + str(d.get("error", {}).get("message", "")))
    return int(d.get("expires_at") or 0)

def describe(tok):
    if tok.startswith("EAA"):
        exp = expiry(tok)
        if exp == 0: return "süresiz", None
        days = (exp - time.time()) / 86400
        return time.strftime("%d.%m.%Y", time.localtime(exp)) + f" ({days:.0f} gün kaldı)", days
    return "Instagram türü, ayda iki kez otomatik yenilenir", None

def main():
    for name in ("IG_MINIK_TOKEN", "IG_AVEL_TOKEN"):
        tok = (os.environ.get(name) or "").strip()
        if not tok: continue
        try:
            if tok.startswith("EAA"):
                try: text, days = describe(tok)
                except RuntimeError as e:
                    if "#100" not in str(e): raise
                    # [FIX] sistem kullanıcısı anahtarı debug_token'a kendini sorduramıyo (#100) → yanlış alarm veriyodu.
                    #       Bunun yerine anahtarın çalıştığını doğrula; sistem kullanıcısı anahtarları süresiz.
                    _get("https://graph.facebook.com/v23.0/me?" + urllib.parse.urlencode({"fields": "id", "access_token": tok}))
                    text, days = "süresiz (sistem kullanıcısı, çalışıyor)", None
                state = "uyari" if days is not None and days < WARN_DAYS else "ok"
                print(f"{name}\t{state}\tbitiş: {text}")
            else:
                q = urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": tok})
                new = _get("https://graph.instagram.com/refresh_access_token?" + q).get("access_token", "")
                if not new: raise RuntimeError("yenileme cevabı boş")
                path = f"/tmp/{name}.new"
                open(path, "w").write(new)
                print(f"{name}\tyeni:{path}\tyenilendi")
        except Exception as e:
            print(f"{name}\tuyari\t{str(e)[:200]}")

if __name__ == "__main__":
    main()
