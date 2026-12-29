"""Only the voice + word timings of one video → release ses-<id> (ses.mp3, timing.json). Used by the 3D episodes."""
import json, os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cloudlib as C, ai as AI
sys.path.insert(0, os.path.join(C.ROOT, "studio", "engine"))
import align

vid = sys.argv[1]; db = C.load(); v = next(x for x in db["videos"] if x["id"] == vid)
d = os.path.join(C.ROOT, "_work", vid); os.makedirs(d, exist_ok=True); voice = os.path.join(d, "ses.mp3")
AI.tts(v["script"], db["settings"]["voices"][v["channel"]], db["settings"]["tts"], voice)
sents = [re.sub(r"\[[^\]]*\]\s*", "", l).strip() for l in v["script"].splitlines() if l.strip()]
words, dur = align.align(voice, " ".join(sents))
json.dump({"sentences": sents, "words": words, "duration": dur}, open(os.path.join(d, "timing.json"), "w"), ensure_ascii=False)
tag = f"ses-{vid}"
subprocess.run(["gh", "release", "delete", tag, "-y", "--cleanup-tag", "-R", C.REPO], capture_output=True)
C.sh("gh", "release", "create", tag, voice, os.path.join(d, "timing.json"), "-t", f"Ses · {v['title']}", "-n", "3D bölüm için ses.", "--prerelease", "-R", C.REPO)
print("ses hazır:", round(dur, 1), "sn,", len(words), "kelime")
