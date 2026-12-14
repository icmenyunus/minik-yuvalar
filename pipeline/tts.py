"""ElevenLabs TTS with per-character timestamps -> src.mp3 + words.json ([[start, end, word], ...]) in the episode folder.
Skips the call when src.mp3 and words.json already exist (e.g. a voice recorded by hand)."""
import base64, json, os, sys, requests, yaml

def run(ep_dir):
    if os.path.exists(f'{ep_dir}/src.mp3') and os.path.exists(f'{ep_dir}/words.json'):
        print('tts: existing voice kept'); return
    cfg = yaml.safe_load(open('config.yml'))['elevenlabs']
    text = open(f'{ep_dir}/script.txt', encoding='utf-8').read().strip()
    voice = os.environ['ELEVENLABS_VOICE_ID']
    r = requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128',
                      headers={'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'},
                      json={'text': text, 'model_id': cfg['model_id']}, timeout=300)
    r.raise_for_status(); d = r.json()
    open(f'{ep_dir}/src.mp3', 'wb').write(base64.b64decode(d['audio_base64']))
    al = d.get('alignment') or d['normalized_alignment']
    words, cur, s, e = [], '', None, None
    for ch, cs, ce in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
        if ch.isspace():
            if cur: words.append([s, e, cur]); cur = ''
            continue
        if not cur: s = cs
        cur += ch; e = ce
    if cur: words.append([s, e, cur])
    # drop v3 audio tags such as [curious] that are not spoken
    words = [w for w in words if not (w[2].startswith('[') and w[2].rstrip('.,!?').endswith(']'))]
    json.dump(words, open(f'{ep_dir}/words.json', 'w'), ensure_ascii=False)
    print(f'tts: {len(words)} words')

if __name__ == '__main__': run(sys.argv[1])
