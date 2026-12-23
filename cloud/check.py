"""Pipeline check without making a video (~2 min): every key, service and engine the real run uses.
Prints ✅/❌ per item; secrets are never printed."""
import os, sys, json, subprocess, urllib.request, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudlib as C
R = []
def ok(name, fn):
    try: msg = fn(); R.append((True, name, msg or "")); print("✅", name, msg or "")
    except Exception as e: R.append((False, name, str(e)[:200])); print("❌", name, "→", str(e)[:200])

def get(url, headers=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=30) as r: return json.loads(r.read())

def claude():
    r = subprocess.run(["claude", "-p", "Sadece TAMAM yaz.", "--output-format", "json", "--max-turns", "1"], capture_output=True, text=True, timeout=180)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-200:])
    return "cevap: " + json.loads(r.stdout).get("result", "")[:20]

def eleven():
    db = C.load(); key = os.environ.get("ELEVENLABS_API_KEY") or ""
    if not key: raise RuntimeError("ELEVENLABS_API_KEY secret yok")
    vs = {v["voice_id"]: v["name"] for v in get("https://api.elevenlabs.io/v1/voices", {"xi-api-key": key})["voices"]}
    out = []
    for ch, vid in db["settings"]["voices"].items():
        if vid not in vs: raise RuntimeError(f"{ch} sesi hesapta yok ({vid})")
        out.append(f"{ch}: {vs[vid].split(' - ')[0]}")
    return ", ".join(out)

def ig(ch):
    def f():
        tok = (os.environ.get("IG_" + ch.upper() + "_TOKEN") or "").strip()
        if not tok: raise RuntimeError(f"IG_{ch.upper()}_TOKEN secret yok")
        sys.path.insert(0, os.path.join(C.ROOT, "studio")); import igpost, urllib.parse
        want = C.load()["settings"]["ig"][ch]
        kind = "Facebook türü (EAA…)" if tok.startswith("EAA") else ("Instagram türü (IG…)" if tok.startswith("IG") else "bilinmeyen tür")
        try:   # [CHANGED] same endpoint the sender uses; Instagram's own error message is shown (never the token)
            me = igpost._req(f"https://{igpost.host(tok)}/v23.0/{want}?" + urllib.parse.urlencode({"fields": "username", "access_token": tok}))
        except RuntimeError as e:
            raise RuntimeError(f"{e} · anahtar {kind}, {len(tok)} karakter")
        sys.path.insert(0, os.path.dirname(__file__)); import token_check   # [CHANGED] anahtar bitiş tarihi
        try: bitis = token_check.describe(tok)[0]
        except Exception as e: bitis = "okunamadı: " + str(e)[:80]
        return "@" + me.get("username", "") + f" · anahtar {kind} · bitiş: {bitis}"
    return f

def engines():
    sys.path.insert(0, os.path.join(C.ROOT, "studio")); sys.path.insert(0, os.path.join(C.ROOT, "studio", "engine"))
    import writer, writer_minik, template, igpost                      # Avel + writers + Instagram sender
    import importlib.util as U
    sp = U.spec_from_file_location("m2d", os.path.join(C.ROOT, "studio", "minik2d", "m2d.py")); m = U.module_from_spec(sp); sys.modules["m2d"] = m; sp.loader.exec_module(m)
    sp = U.spec_from_file_location("ham", os.path.join(C.ROOT, "studio", "minik2d", "examples", "hamster_scene.py")); s = U.module_from_spec(sp); sp.loader.exec_module(s)
    sents = ["Hamsterını cam bir tanka koydun ve işin bittiğini sandın."] * 14
    words, t = [], 0.0
    for x in sents:
        for w in x.split(): words.append((t, t + 0.3, w)); t += 0.35
    T = m.Timeline(words, sents, t); m.stills(s, T, [0.5, 5, 20], "/tmp/check.png")       # draws real frames (fonts, cairo)
    return f"Avel motoru ({len(template.PROPS)} obje) + Minik 2D motoru kare çizdi"

def tools():
    for cmd in (["ffmpeg", "-version"], ["claude", "--version"], ["gh", "--version"]): subprocess.run(cmd, capture_output=True, check=True)   # [FIX] ffmpeg uses -version
    return "ffmpeg, claude, gh"

def github():
    C.sh("git", "pull", "-q", "--rebase"); db = C.load()
    n = sum(1 for t in db["topics"] if t.get("status") == "bekliyor")
    C.gh("release", "list", "-L", "1")                                  # release access (video storage)
    return f"veri okunuyor, {n} konu bekliyor, release erişimi var"

def schedule():
    import produce as P
    db = C.load(); out = []
    for ch in ("avel", "minik"):
        s = P.slots_ahead(db, ch, 96)[:2]; t = P.next_topic(db, ch)
        out.append(f"{ch}: sıradaki {', '.join(x.strftime('%d.%m %H:%M') for x in s) or '-'} · konu: {t['title'] if t else 'YOK'}")
    return " | ".join(out)

ok("Araçlar", tools); ok("GitHub (veri + release)", github); ok("Claude (Pro)", claude); ok("ElevenLabs + sesler", eleven)
ok("Instagram · Minik Yuvalar", ig("minik")); ok("Instagram · Avel Gibi", ig("avel")); ok("Motorlar", engines); ok("Plan", schedule)
def kredi():
    import ai; left, reset = ai.credits()
    return "okunamadı (anahtarda kullanıcı okuma izni yok)" if left is None else f"kalan {left}, yenilenme {reset or '?'}"
ok("ElevenLabs kredi", kredi)   # [CHANGED]
bad = [r for r in R if not r[0]]
with open(os.environ.get("GITHUB_STEP_SUMMARY", "/dev/null"), "a") as f:
    f.write("## Stüdyo kontrolü\n\n" + "\n".join(f"- {'✅' if r[0] else '❌'} **{r[1]}** {r[2]}" for r in R) + "\n")
sys.exit(1 if bad else 0)
