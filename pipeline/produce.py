"""Nightly production on the Mac runner: voice -> 3D render -> overlays -> sound -> checks -> GitHub release.
Keeps `buffer_days` days of ready videos waiting. Usage: python pipeline/produce.py [episode-id]"""
import os, sys, subprocess
from common import ROOT, cfg, episodes, save, sh, commit_push
import tts, checks

def produce(e):
    d = e['_dir']; py = sys.executable
    tts.run(d)
    sh(py, 'timeline.py', cwd=d)
    sh('node', os.path.join(ROOT, 'engine', 'render.mjs'), d)
    sh(py, 'audio.py', cwd=d)
    sh(py, os.path.join(ROOT, 'engine', 'compose.py'), cwd=d)
    checks.run(d)
    tag = f"ep-{e['id']}"
    subprocess.run(['gh', 'release', 'delete', tag, '-y', '--cleanup-tag'], check=False)   # [CHANGED] re-runs replace the old release
    sh('gh', 'release', 'create', tag, f'{d}/video.mp4', f'{d}/cover.png', '--title', e['id'], '--notes', e.get('animal', ''), '--latest=false')
    e['status'] = 'ready'; e['release'] = tag; save(e)

def main():
    c = cfg()
    if c.get('paused'): print('paused'); return
    eps = episodes()
    only = sys.argv[1] if len(sys.argv) > 1 else None
    if only: todo = [e for e in eps if e['id'] == only]
    else:
        ready = sum(1 for e in eps if e['status'] == 'ready')
        need = max(0, c['buffer_days'] * len(c['publish_slots']) - ready)
        todo = [e for e in eps if e['status'] == 'planned' and not e.get('test_only')][:need]
    for e in todo:
        try:
            produce(e); commit_push(f"produce {e['id']}")
        except Exception as ex:          # one bad episode must not block the rest
            print(f"!! {e['id']} failed: {ex}"); e['status'] = 'failed'; e['error'] = str(ex)[:300]; save(e); commit_push(f"failed {e['id']}")

if __name__ == '__main__':
    main()
