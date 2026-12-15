"""Claude + ElevenLabs for the cloud studio.
Claude runs through the Claude Code CLI with CLAUDE_CODE_OAUTH_TOKEN (the Pro plan): no API bill.
claude_http() has the same shape as the panel's http_post, so writer.py / writer_minik.py run unchanged."""
import json, os, re, subprocess, urllib.request, urllib.error

def claude_http(url, headers, body, timeout=900):
    user = body["messages"][-1]["content"]
    tools = "WebSearch" if body.get("tools") else ""
    cmd = ["claude", "-p", user, "--system-prompt", body.get("system", ""), "--output-format", "json", "--max-turns", "8"]
    if tools: cmd += ["--allowedTools", tools]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0: raise RuntimeError("claude CLI: " + (r.stderr or r.stdout)[-400:])
    text = json.loads(r.stdout).get("result", "")
    return json.dumps({"content": [{"type": "text", "text": text}]}).encode()

def eleven(path, body=None, accept="application/json", timeout=180):
    key = os.environ["ELEVENLABS_API_KEY"]
    req = urllib.request.Request("https://api.elevenlabs.io/v1" + path, method="POST" if body is not None else "GET",
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": key, "Accept": accept, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")

def tts(script, voice_id, cfg, out_path):
    """same request the Mac panel sends (eleven_v4 via text-to-dialogue, audio tags kept)"""
    import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "studio", "engine"))
    text = re.sub(r"\n\s*\n", "\n\n", script.strip())
    try:
        import pron; text = pron.say(text)       # SMS → es em es etc.
    except Exception: pass
    body = {"inputs": [{"text": text, "voice_id": voice_id}], "model_id": cfg.get("model", "eleven_v4"), "language_code": "tr",
            "settings": {"stability": float(cfg.get("stability", 0.7)), "similarity": float(cfg.get("similarity", 0.75))}}
    open(out_path, "wb").write(eleven("/text-to-dialogue?output_format=mp3_44100_128", body, accept="audio/mpeg"))
    return out_path
