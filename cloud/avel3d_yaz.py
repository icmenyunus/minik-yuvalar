"""KANAL=avel|minik videosunun 3D bölümünü yazar (gece üretiminden sonra). 2D sürüm yayında yedek kalır.
python cloud/avel3d_yaz.py yaz [videoId]     → bolum/<slug> yazılır, kontrol edilir, repoya konur; GITHUB_OUTPUT: bolum, video
python cloud/avel3d_yaz.py sirala <videoId> <klasör> → biten 3D videoyu 2D'nin yerine sıraya koyar"""
import os, re, sys, json, shutil, subprocess, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudlib as C
KANAL = os.environ.get("KANAL", "avel"); MOTOR = "avel3d" if KANAL == "avel" else "minik3d"   # [CHANGED] iki kanal
E3 = os.path.join(C.ROOT, "studio", MOTOR)
GIZLI = ("ELEVENLABS_API_KEY", "GH_TOKEN", "GITHUB_TOKEN")

def pick(db):
    """sıradaki, henüz 3D denenmemiş, saatine en az 3 saat olan ilk video"""
    c = [v for v in db["videos"] if v["channel"] == KANAL and v.get("status") == "plan" and str(v.get("release", "")).startswith("v-") and not v.get("ucboyut") and v.get("script")
         and C.due(v) and C.due(v) > C.now() + datetime.timedelta(hours=3)]
    return min(c, key=C.due) if c else None

def out(**kw):
    p = os.environ.get("GITHUB_OUTPUT")
    for k, x in kw.items():
        print(k, "=", x)
        if p: open(p, "a").write(f"{k}={x}\n")

def claude(prompt, turns, tools="Read,Write,Edit,Glob,Grep,Bash(bash kontrol.sh:*)", timeout=5400):
    env = {k: x for k, x in os.environ.items() if k not in GIZLI}
    r = subprocess.run(["claude", "-p", prompt, "--allowedTools", tools, "--max-turns", str(turns), "--output-format", "json"], cwd=E3, capture_output=True, text=True, timeout=timeout, env=env)
    print("claude:", r.returncode, (r.stdout or r.stderr)[-500:])
    try: return json.loads(r.stdout).get("result") or ""
    except Exception: return ""

def check(ad, total):
    """bütün videodan 24 kare çekilebiliyor mu, siyah/boş kare var mı"""
    ts = ",".join(f"{0.3 + i * (total - 0.6) / 23:.2f}" for i in range(24))
    k = os.path.join(E3, "kontrol.jpg")
    if os.path.exists(k): os.remove(k)
    r = subprocess.run(["bash", "kontrol.sh", ad, ts], cwd=E3, capture_output=True, text=True, timeout=1500, env={k: x for k, x in os.environ.items() if k not in GIZLI + ("CLAUDE_CODE_OAUTH_TOKEN",)}); log = (r.stdout + r.stderr)[-1500:]
    if not os.path.exists(k): return False, log
    from PIL import Image; import numpy as np
    a = np.asarray(Image.open(k).convert("L"), float)
    flat = [i for i in range(24) if a[(i // 6) * 587 + 200:(i // 6) * 587 + 400, (i % 6) * 330 + 20:(i % 6) * 330 + 310].std() < 6]
    return not flat, log + (f" boş/düz kareler (sıra no): {flat}" if flat else "")

def judge(v):
    t = claude(f"""kontrol.jpg dosyasını Read ile aç: "{v['title']}" videosunun baştan sona 24 karesi (soldan sağa, satır başı 6). Metin:
{re.sub(r'\[[^\]]*\]', '', v['script'])}
Yönetmen gibi bak. İki tür sorun var:
AĞIR (yayına engel): yüzü tamamen kapatan ya da kafanın/gövdenin içinden geçen eşya; asıl olayın hiç görünmediği ya da anlaşılmadığı sahne; metinle açıkça çelişen görüntü; okunmayan altyazı; boş/bozuk kare; marka/logo/gerçek kişi.
HAFİF (engel değil, sadece not): kadraj/etiket ince ayarı, kısmi örtüşme, ufak devamlılık ya da renk farkı, daha iyisi olabilirdi türü zevk notları.
SADECE JSON yaz: {{"sorun": [{{"kare": 3, "agir": true|false, "not": "..."}}, ...]}}""", 6, "Read", 900)
    try:   # [CHANGED] sadece ağır sorun yayını durdurur; hafifler not olarak düzeltme turuna gider
        q = json.loads(t[t.index("{"):t.rindex("}") + 1]).get("sorun") or []
        return {"agir": sum(1 for x in q if x.get("agir") is not False), "sorun": [f"kare {x.get('kare')}: {x.get('not')}" + ("" if x.get("agir") is False else " (AĞIR)") for x in q]}
    except Exception: return {"agir": 1, "sorun": ["değerlendirme okunamadı"]}

def yaz(vid):
    db = C.load(); v = next(x for x in db["videos"] if x["id"] == vid) if vid else pick(db)
    if not v: print("3D yapılacak video yok:", KANAL); return
    ad = re.sub(r"[^a-z0-9]+", "-", C.slug(v["title"]).lower()).strip("-")[:32].strip("-"); d = os.path.join(E3, "bolum", ad); os.makedirs(d, exist_ok=True)
    import ai as AI; sys.path.insert(0, os.path.join(C.ROOT, "studio", "engine")); import align
    if not os.path.exists(os.path.join(d, "timing.json")):
        AI.tts(v["script"], db["settings"]["voices"][KANAL], db["settings"]["tts"], os.path.join(d, "ses.mp3"))   # aynı metin: arşivden gelir, kredi gitmez
        sents = [re.sub(r"\[[^\]]*\]\s*", "", l).strip() for l in v["script"].splitlines() if l.strip()]
        words, dur = align.align(os.path.join(d, "ses.mp3"), " ".join(sents)); json.dump({"sentences": sents, "words": words, "duration": dur}, open(os.path.join(d, "timing.json"), "w"), ensure_ascii=False)
    j = json.load(open(os.path.join(d, "timing.json"))); total = j["duration"] + .6
    vakit = " ".join(f"{w[0]:.2f}:{w[2]}" for w in j["words"]); cov = (v.get("plan") or {}).get("cover") or {}
    base = f"""Avel kanalı için "{v['title']}" videosunun 3D bölümünü yazıyorsun. Çalışma klasörü studio/avel3d.
Önce KIT.md'yi, sonra bolum/sac-beyazi/scene.js ve overlay.json'u, www/kit.js'i baştan sona oku; gerekirse www/avel.js ve bolum/sakal-yagi/scene.js'e bak.
Yaz: bolum/{ad}/scene.js ve bolum/{ad}/overlay.json. BAŞKA DOSYAYI DEĞİŞTİRME.
Metin (köşeli parantezler ses duygusu):
{v['script']}
Kelime zamanları (saniye:kelime), toplam {total:.1f} sn:
{vakit}
Kapak yazıları: {json.dumps([cov.get('l1'), cov.get('l2'), cov.get('top')], ensure_ascii=False)}
Kontrol: `bash kontrol.sh {ad} t1,t2,...` (tek seferde en çok 24 zaman) → kontrol.jpg'yi Read ile aç ve bak. Her planı en az bir karede gör. Kadraj, içinden geçme, havada durma, okunmayan yazı, anlaşılmayan olay varsa düzelt, tekrar bak. En az 3, en çok 8 kontrol turu. Son turda ilk 2 saniyeyi de kontrol et. Bitince dur."""
    if KANAL == "minik":
        cv = v.get("cover") or {}
        base = f"""Minik Yuvalar kanalı için "{v['title']}" videosunun 3D bölümünü yazıyorsun. Çalışma klasörü studio/minik3d.
Önce KIT.md'yi, sonra www/kit.js'i ve örnek bölümü baştan sona oku: hayvan suda yaşıyorsa bolum/tetra (scene.js + www/akvaryum.js), karada/kafeste ise bolum/jako (model.py + hayvan.js + scene.js). Kürklü/sürüngen gövde için bolum/kaplumbaga/model.py de örnektir.
Yaz: bolum/{ad}/ içinde scene.js, overlay.json ve hayvan için gerekiyorsa model.py + hayvan.js. BAŞKA DOSYAYI DEĞİŞTİRME.
Metin (her satır bir cümle, cümle no 0'dan başlar; köşeli parantezler ses duygusu; "Geri saralım" cümlelerinde önceki cümle otomatik geri oynatılır, sahne yazma):
{v['script']}
Sahne tarifi: {json.dumps(v.get('scene'), ensure_ascii=False)}
Kelime zamanları (saniye:kelime), toplam {total:.1f} sn:
{vakit}
Kapak: {json.dumps(cv.get('hook'), ensure_ascii=False)} renk {cv.get('color')}
İŞ SIRASI: 1) hayvan modeli; önce yalnız hayvanı yakından gören 3-4 kareyle türe benzediğinden, sevimli ve dokulu durduğundan emin ol. 2) sahneler. 3) kontrol turları.
Kontrol: `bash kontrol.sh {ad} t1,t2,...` (tek seferde en çok 24 zaman) → kontrol.jpg'yi Read ile aç ve bak. Her cümleyi en az bir karede gör; kadraj, içinden geçme, havada durma, okunmayan yazı, anlaşılmayan olay varsa düzelt. En az 4, en çok 10 tur. Bitince dur."""
    ok = False; note = ""
    for tur in range(3):
        claude(base if tur == 0 else base + f"\n\nDOSYALAR ZATEN YAZILDI; baştan yazma. Kontrolde şu sorunlar çıktı, sadece bunları düzelt ve kontrol et (yenisini bozma):\n{note}", (90 if KANAL == "avel" else 130) if tur == 0 else 50)
        if not all(os.path.exists(os.path.join(d, f)) for f in ("scene.js", "overlay.json")): note = "scene.js / overlay.json yazılmamış"; continue
        try: good, log = check(ad, total)
        except Exception as e: good, log = False, str(e)[-500:]
        if not good: note = log; print("kontrol:", log); continue
        q = judge(v); print("değerlendirme:", q)
        note = "\n".join(q["sorun"])
        if q["agir"] == 0 and (tur > 0 or not note): ok = True; break   # ilk turda hafif notlar da bir kez düzeltilir
    C.sh("git", "checkout", "-q", "--", f"studio/{MOTOR}/www", f"studio/{MOTOR}/KIT.md", f"studio/{MOTOR}/compose.py", f"studio/{MOTOR}/kontrol.sh", check=False)   # ortak dosyalar korunur
    if vid is None: C.update(v["id"], ucboyut="cekiliyor" if ok else "olmadi", ucboyutNot="" if ok else note[-300:])
    C.sh("git", "add", os.path.join("studio", MOTOR, "bolum", ad), cwd=C.ROOT); C.sh("git", "commit", "-qm", f"3D bölüm: {ad}" + ("" if ok else " (kontrolden geçmedi)"), check=False)
    for _ in range(4):
        C.sh("git", "pull", "-q", "--rebase", check=False)
        if C.sh("git", "push", "-q", check=False).returncode == 0: break
    if ok: out(bolum=ad, video=v["id"])
    else: print("3D kontrolden geçmedi, 2D sürüm yayında kalıyor:", note)

def sirala(vid, d):
    C.sh("git", "pull", "-q", "--rebase", check=False); v = next(x for x in C.load()["videos"] if x["id"] == vid)
    if v.get("status") != "plan" or not C.due(v) or C.due(v) < C.now() + datetime.timedelta(minutes=30): print("geç kaldı ya da paylaşıldı, 2D kaldı"); return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "video.mp4"), "-c:v", "libx264", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", os.path.join(d, "son.mp4")], check=True)
    os.replace(os.path.join(d, "son.mp4"), os.path.join(d, "video.mp4")); open(os.path.join(d, "aciklama.txt"), "w", encoding="utf-8").write(v.get("caption") or "")
    tag = f"v3d-{vid}"; C.upload(tag, v["title"] + " (3D)", [os.path.join(d, f) for f in ("video.mp4", "kapak.png", "aciklama.txt")])
    old = v["release"]; C.update(vid, release=tag, release2d=old, ucboyut="tamam")
    if v.get("issue"): C.gh("issue", "comment", str(v["issue"]), "-b", f"@{C.OWNER} 3D sürüm hazır ve 2D'nin yerine geçti: https://github.com/{C.REPO}/releases/tag/{tag}")

if __name__ == "__main__":
    if sys.argv[1] == "yaz": yaz(sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None)
    else: sirala(sys.argv[2], sys.argv[3])
