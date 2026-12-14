"""Automatic quality gate before anything is published. Exits non-zero with a reason when the video is not fit to post."""
import json, subprocess, sys
import numpy as np
from PIL import Image

def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height', '-of', 'json', path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)

def run(ep_dir):
    v = f'{ep_dir}/video.mp4'; info = probe(v)
    dur = float(info['format']['duration']); kinds = [s['codec_type'] for s in info['streams']]
    vs = [s for s in info['streams'] if s['codec_type'] == 'video'][0]
    problems = []
    if not 45 <= dur <= 175: problems.append(f'duration {dur:.1f}s outside 45-175s')
    if 'audio' not in kinds: problems.append('no audio')
    if (vs['width'], vs['height']) != (1080, 1920): problems.append(f"size {vs['width']}x{vs['height']}")
    # loudness: the voice must be there
    vol = subprocess.run(['ffmpeg', '-v', 'info', '-i', v, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    mean = [l for l in vol.splitlines() if 'mean_volume' in l]
    if not mean or float(mean[0].split(':')[1].split()[0]) < -40: problems.append('audio almost silent')
    # frames: none blank / single-colour
    for t in np.linspace(1, dur - 1, 12):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', v, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        import io; a = np.asarray(Image.open(io.BytesIO(raw)).convert('L').resize((108, 192)), np.float32)
        if a.std() < 6: problems.append(f'flat frame at {t:.1f}s')
    words = json.load(open(f'{ep_dir}/words.json'))
    if len(words) < 120: problems.append(f'only {len(words)} spoken words')
    if problems:
        print('CHECK FAILED: ' + '; '.join(problems)); sys.exit(1)
    print(f'checks ok ({dur:.1f}s)')

if __name__ == '__main__': run(sys.argv[1])
