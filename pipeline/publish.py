"""One publish slot: posts the oldest ready episode to Instagram. [CHANGED] YouTube removed.
Usage: python pipeline/publish.py [--episode ID]"""
import argparse, json, os, sys, time, subprocess, requests
from common import cfg, episodes, save, sh, commit_push

def instagram_publish(e, path):
    """Instagram fetches the video from a public URL: the file is put on a release of the public media repo, then removed."""
    c = cfg()['instagram']; v = c['api_version']; tok = os.environ['IG_ACCESS_TOKEN']; uid = os.environ['IG_USER_ID']
    media_repo = os.environ['MEDIA_REPO']; tag = f"ig-{e['id']}"; env = dict(os.environ, GH_TOKEN=os.environ['GH_PAT'])
    subprocess.run(['gh', 'release', 'create', tag, path, '-R', media_repo, '--title', tag, '--notes', ''], check=True, env=env)
    url = f'https://github.com/{media_repo}/releases/download/{tag}/video.mp4'
    try:
        r = requests.post(f'https://graph.instagram.com/{v}/{uid}/media', data={'media_type': 'REELS', 'video_url': url, 'caption': e['instagram']['caption'],
                          'share_to_feed': str(c['share_to_feed']).lower(), 'access_token': tok}, timeout=120)
        r.raise_for_status(); cid = r.json()['id']
        for _ in range(40):
            time.sleep(15)
            st = requests.get(f'https://graph.instagram.com/{v}/{cid}', params={'fields': 'status_code,status', 'access_token': tok}, timeout=60).json()
            print('instagram container:', st)
            if st.get('status_code') == 'FINISHED': break
            if st.get('status_code') in ('ERROR', 'EXPIRED'): raise RuntimeError(f'instagram container {st}')
        else: raise RuntimeError('instagram container not ready after 10 min')
        r = requests.post(f'https://graph.instagram.com/{v}/{uid}/media_publish', data={'creation_id': cid, 'access_token': tok}, timeout=120)
        r.raise_for_status(); mid = r.json()['id']; print('instagram:', mid)
        try:   # short code for the panel link
            e['instagram_code'] = requests.get(f'https://graph.instagram.com/{v}/{mid}', params={'fields': 'shortcode', 'access_token': tok}, timeout=60).json().get('shortcode')
        except Exception: pass
        return mid
    finally:
        subprocess.run(['gh', 'release', 'delete', tag, '-R', media_repo, '-y', '--cleanup-tag'], env=env)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--episode')
    a = ap.parse_args()
    if cfg().get('paused') and not a.episode: print('paused'); return
    eps = episodes()
    if a.episode: cand = [e for e in eps if e['id'] == a.episode]
    else: cand = [e for e in eps if e['status'] == 'ready' and not e.get('test_only')]
    if not cand: print('nothing ready to publish'); return
    e = cand[0]; work = f"/tmp/pub-{e['id']}"; os.makedirs(work, exist_ok=True)
    sh('gh', 'release', 'download', e['release'], '-D', work, '--clobber')
    path = f'{work}/video.mp4'; errors = []
    if not e.get('instagram_id'):
        try: e['instagram_id'] = instagram_publish(e, path)
        except Exception as ex: errors.append(f'instagram: {ex}')
    if e.get('instagram_id') and not e.get('test_only'):
        e['status'] = 'published'; e['published_at'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    if errors: e['error'] = '; '.join(errors)[:500]
    save(e); commit_push(f"publish {e['id']}")
    if errors: sys.exit('\n'.join(errors))

if __name__ == '__main__':
    main()
