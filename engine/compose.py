"""Draw the 2D layer (captions, tags, bubbles...) over the rendered frames and mux with the sound mix -> video.mp4.
Run with the episode folder as the working directory (it imports the episode's timeline.py / overlay.py)."""
import json, subprocess, sys, os
sys.path.insert(0, os.getcwd())
import cairocffi as cairo, numpy as np
from PIL import Image
import overlay as O

meta = json.load(open('meta.json'))['metas']
A = {int(k): v for k, v in json.load(open('frames/anchors.json')).items()}
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', '1080x1920', '-r', '30', '-i', '-', '-i', 'mix.wav',
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                      '-shortest', '-movflags', '+faststart', 'video_tmp.mp4'], stdin=subprocess.PIPE)
for f in range(len(meta)):
    arr = np.array(Image.open(f'frames/f{f:05d}.jpg').convert('RGBA'))[:, :, [2, 1, 0, 3]]
    buf = bytearray(arr.tobytes()); surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, 1080, 1920); c = cairo.Context(surf)
    O.overlay(c, surf, f, meta[f], A[f]); surf.flush(); p.stdin.write(bytes(buf))
p.stdin.close(); p.wait()
if p.returncode: sys.exit('ffmpeg failed')
os.replace('video_tmp.mp4', 'video.mp4'); print('video.mp4 ready')
