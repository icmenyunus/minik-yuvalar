"""Minik Yuvalar episode in the cloud: script (Claude) → voice (Alp) → word timings → Claude writes scene.py
against studio/minik2d/engine.py and checks its own stills → render → cover. Returns the Instagram caption."""
import os, re, sys, json, shutil, subprocess, importlib
import cloudlib as C   # [FIX] studio/engine has its own common.py
M2D = os.path.join(C.ROOT, "studio", "minik2d")

def build(v, d, settings, AI):
    sys.path.insert(0, os.path.join(C.ROOT, "studio")); sys.path.insert(0, os.path.join(C.ROOT, "studio", "engine"))
    import writer_minik, align
    if not v.get("script"):
        db = C.load()
        nxt = next((t["title"] for t in sorted(db["topics"], key=lambda t: float(t.get("order") if t.get("order") is not None else 1e9))   # [FIX] some orders were stored as text
                    if t.get("channel") == "minik" and t.get("status") == "bekliyor"), "")
        res = writer_minik.write(v["title"], v.get("category", ""), v.get("notes", ""), nxt, {"webSearch": True, "claudeModel": "", "anthropicKey": ""}, AI.claude_http)
        v.update(script=res["script"], post=res.get("post"), cover=res.get("cover"), scene=res.get("scene"))
        C.update(v["id"], script=v["script"], post=v.get("post"), cover=v.get("cover"), scene=v.get("scene"))
    voice = os.path.join(d, "ses.mp3")
    AI.tts(v["script"], settings["voices"]["minik"], settings["tts"], voice)
    # one sentence per script line, emotion tags removed for timing and captions
    sents = [re.sub(r"\[[^\]]*\]\s*", "", l).strip() for l in v["script"].splitlines() if l.strip()]
    plain = " ".join(sents)
    words, dur = align.align(voice, plain)
    ep = os.path.join(d, "ep"); os.makedirs(ep, exist_ok=True)
    for f in ("m2d.py", "check.py", "RULES.md"): shutil.copy(os.path.join(M2D, f), ep)
    shutil.copytree(os.path.join(M2D, "examples"), os.path.join(ep, "examples"))
    cov = v.get("cover") or {}
    json.dump({"sentences": sents, "words": words, "duration": dur, "hook": cov.get("hook", ["", ""]), "color": cov.get("color", "sarı")},
              open(os.path.join(ep, "timing.json"), "w"), ensure_ascii=False)
    scene = v.get("scene") or {}
    prompt = (f"RULES.md'yi ve examples/hamster_scene.py'yi oku, sonra bu bölüm için scene.py yaz.\n"
              f"Hayvan: {v.get('category') or v['title']}\nYanlış kurulum: {scene.get('wrong', '')}\nDoğru kurulum: {scene.get('right', '')}\n"
              f"Twist: {scene.get('twist', '')}\nOrtam: {scene.get('env', '')}\n" + (f"Özel not (uy): {v['notes']}\n" if v.get("notes") else "") + "\nCümleler (index: metin, başlangıç-bitiş sn):\n" +
              "\n".join(f"{i}: {s}" for i, s in enumerate(sents)) + "\n\nKelime zamanları timing.json içinde. "
              "Bitince `python check.py` çalıştır, sheet.png ve cover_preview.png'ye bak, sorunları düzelt. En fazla 4 tur.")
    r = subprocess.run(["claude", "-p", prompt, "--allowedTools", "Read,Write,Edit,Bash(python check.py),Bash(python3 check.py)",
                        "--max-turns", "60", "--output-format", "json"], cwd=ep, capture_output=True, text=True, timeout=3600)
    if not os.path.exists(os.path.join(ep, "scene.py")):
        raise RuntimeError("Claude scene.py yazmadı: " + (r.stderr or r.stdout)[-500:])
    import importlib.util as U                                    # [CHANGED] unique module names: Avel has its own engine.py
    def load(name, path):
        sp = U.spec_from_file_location(name, path); m = U.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
    E = load("m2d", os.path.join(ep, "m2d.py")); S = load("scene_" + v["id"].replace("-", "_"), os.path.join(ep, "scene.py"))
    T = E.Timeline([tuple(w) for w in words], sents, dur)
    E.render(S, T, voice, os.path.join(d, "video.mp4"), ep)
    E.cover(S, T, cov.get("hook", ["", ""]), cov.get("color", "sarı"), os.path.join(d, "kapak.png"))
    fl = E.flicker(os.path.join(d, "video.mp4")); print("titreşim:", fl)
    if fl > 0.004:   # [FIX] tek karelik yanıp sönmeleri (A→B→A) 3 karelik medyanla sil, sonra tekrar ölç
        src, tmp = os.path.join(d, "video.mp4"), os.path.join(d, "video_tm.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "tmedian=radius=1", "-c:v", "libx264", "-crf", "18",
                        "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "copy", tmp], check=True)
        os.replace(tmp, src); fl = E.flicker(src); print("titreşim (düzeltildi):", fl)
    if fl > 0.004: raise RuntimeError(f"titreşim yüksek: {fl:.4f}")
    shutil.copy(os.path.join(ep, "scene.py"), os.path.join(d, "scene.py"))
    return (v.get("post") or {}).get("ig", "")
