import json, os, glob, subprocess, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def cfg(): return yaml.safe_load(open(os.path.join(ROOT, 'config.yml')))
def episodes():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'episodes', '*', 'episode.json'))):
        e = json.load(open(p, encoding='utf-8')); e['_dir'] = os.path.dirname(p); out.append(e)
    return out
def save(e):
    d = {k: v for k, v in e.items() if not k.startswith('_')}
    json.dump(d, open(os.path.join(e['_dir'], 'episode.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
def sh(*cmd, cwd=None):
    print('$', ' '.join(cmd)); subprocess.run(cmd, cwd=cwd, check=True)
def commit_push(msg):
    """commit state changes made by the workflow; retry on a concurrent push"""
    sh('git', 'config', 'user.name', 'minik-yuvalar-bot'); sh('git', 'config', 'user.email', 'bot@users.noreply.github.com')
    import status; status.write()
    sh('git', 'add', '-A', 'episodes', 'state', 'STATUS.md', 'config.yml')
    if subprocess.run(['git', 'diff', '--cached', '--quiet']).returncode == 0: return
    sh('git', 'commit', '-m', msg)
    for _ in range(4):
        if subprocess.run(['git', 'pull', '--rebase', '--autostash']).returncode == 0 and subprocess.run(['git', 'push']).returncode == 0: return
    raise SystemExit('push failed')
