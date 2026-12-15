"""Word timing without ASR: ffmpeg silence gaps + Turkish syllable counts, solved with DP (same method as V9–V17)."""
import re
import subprocess


def _syl(w):
    try:  # [CHANGED] spoken form decides the length ("SMS" is three syllables: es em es)
        from pron import say
        w = say(w)
    except Exception:  # noqa: BLE001
        pass
    return max(1, len(re.findall(r"[aeıioöuüAEIİOÖUÜâîû]", w)))


def probe_duration(audio):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def _eleven_key():
    """[CHANGED] the panel's ElevenLabs key (data/settings.json on the Mac), or None"""
    import json, os
    if os.environ.get("ELEVENLABS_API_KEY"):  # [CHANGED] cloud: key comes from the GitHub secret
        return os.environ["ELEVENLABS_API_KEY"].strip()
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "settings.json")
    try:
        return (json.load(open(f, encoding="utf-8")).get("elevenKey") or "").strip() or None
    except (OSError, ValueError):
        return None


def align_eleven(audio, script, key, timeout=120):
    """[CHANGED] real word timings from ElevenLabs Forced Alignment (POST /v1/forced-alignment, multipart file + text).
    Returns [[start, end, word], …] matched 1:1 to script.split(), or None when the API fails or the words don't line up."""
    import json, ssl, urllib.request, uuid
    words = script.split()
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"text\"\r\n\r\n{' '.join(words)}\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"voice.mp3\"\r\n"
            f"Content-Type: audio/mpeg\r\n\r\n").encode() + open(audio, "rb").read() + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/forced-alignment", data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": f"multipart/form-data; boundary={b}"})
    try:
        try:
            import certifi
            ctx = ssl.create_default_context(cafile=certifi.where())
        except ImportError:
            ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            got = [w for w in json.loads(r.read()).get("words", []) if (w.get("text") or "").strip()]
    except Exception as e:  # noqa: BLE001
        print("ElevenLabs hizalama başarısız, hece yöntemine dönülüyor:", e)
        return None
    if len(got) != len(words):
        print(f"ElevenLabs hizalama kelime sayısı tutmadı ({len(got)} ≠ {len(words)}), hece yöntemine dönülüyor")
        return None
    return [[round(float(g["start"]), 3), round(float(g["end"]), 3), w] for g, w in zip(got, words)]


def align(audio, script):
    key = _eleven_key()
    if key:  # [CHANGED] real timings first; syllable DP below stays as the offline fallback
        res = align_eleven(audio, script, key)
        if res:
            return res, probe_duration(audio)
    words = script.split()
    N = len(words)
    S = [_syl(w) for w in words]
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-af", "silencedetect=noise=-34dB:d=0.06", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    if len(en) < len(st):
        en.append(dur)
    gaps = list(zip(st, en))
    start, stop = 0.0, dur
    if gaps and gaps[0][0] < 0.05:
        start = gaps.pop(0)[1]
    if gaps and gaps[-1][1] > dur - 0.05:
        stop = gaps.pop()[0]
    C = [(start, start)] + gaps + [(stop, stop)]
    K = len(C)
    speech = sum(b - a for a, b in zip([c[1] for c in C[:-1]], [c[0] for c in C[1:]]))
    rate = speech / max(1, sum(S))
    INF = 1e18
    dp = [[INF] * K for _ in range(N + 1)]
    bk = [[None] * K for _ in range(N + 1)]
    dp[0][0] = 0
    pre = [0]
    for s in S:
        pre.append(pre[-1] + s)
    for j in range(1, N + 1):
        punct = bool(re.search(r"[,.:!?]$", words[j - 1]))
        for k in range(1, K):
            if j == N and k != K - 1:
                continue
            if j < N and k == K - 1:
                continue
            gl = C[k][1] - C[k][0]
            best, arg = INF, None
            for i in range(max(0, j - 14), j):
                sy = pre[j] - pre[i]
                for m_ in range(k - 1, -1, -1):
                    if dp[i][m_] >= INF:
                        continue
                    a = C[m_][1]; b = C[k][0]
                    inner = sum(C[q][1] - C[q][0] for q in range(m_ + 1, k))
                    sd = b - a - inner
                    if sd <= 0:
                        continue
                    if sd > sy * rate * 2.5 + 1:
                        break
                    c = dp[i][m_] + ((sy * rate - sd) / max(sd, 0.35)) ** 2
                    c += sum(((C[q][1] - C[q][0]) / 0.12) ** 2 * 0.5 for q in range(m_ + 1, k))
                    if j < N:
                        c += -0.3 if punct else (gl / 0.12) ** 2 * 0.3
                    if c < best:
                        best, arg = c, (i, m_)
            dp[j][k] = best; bk[j][k] = arg
    if bk[N][K - 1] is None:  # fallback: spread evenly over speech span
        res, t = [], start
        step = (stop - start) / max(1, sum(S))
        for w, s in zip(words, S):
            res.append([round(t, 3), round(t + s * step, 3), w]); t += s * step
        return res, dur
    j, k = N, K - 1
    segs = []
    while j > 0:
        i, m_ = bk[j][k]; segs.append((i, j, m_, k)); j, k = i, m_
    segs.reverse()
    res = []
    for i, j, m_, k in segs:
        a = C[m_][1]; b = C[k][0]
        inner = [(C[q][0], C[q][1]) for q in range(m_ + 1, k)]
        tot = pre[j] - pre[i]
        sd = b - a - sum(y - x for x, y in inner)

        def tmap(u, a=a, inner=inner):
            t = a
            for x, y in inner:
                if t + u <= x:
                    return t + u
                u -= (x - t); t = y
            return t + u
        acc = 0
        for w in range(i, j):
            t0 = tmap(acc * sd / tot); acc += S[w]; t1 = tmap(acc * sd / tot)
            res.append([round(t0, 3), round(t1, 3), words[w]])
    return res, dur
