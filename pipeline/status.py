"""Writes STATUS.md: the panel you see on GitHub (also in the GitHub phone app)."""
import os, time, datetime
from common import ROOT, cfg, episodes

ICON = {'planned': '📝 planlandı', 'ready': '🎬 hazır, yayın bekliyor', 'published': '✅ yayında', 'failed': '⚠️ hata'}
def tr_time(iso):
    if not iso: return ''
    t = datetime.datetime.strptime(iso, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=3)
    return t.strftime('%d.%m %H:%M')

def write():
    c = cfg(); eps = [e for e in episodes() if not e.get('test_only')]
    ready = [e for e in eps if e['status'] == 'ready']; planned = [e for e in eps if e['status'] == 'planned']
    pub = [e for e in eps if e['status'] == 'published']
    now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)
    L = ['# Minik Yuvalar paneli', '',
         f"Son güncelleme: {now:%d.%m.%Y %H:%M} (TR)", '',
         f"**Durum:** {'⏸️ DURAKLATILDI' if c.get('paused') else '▶️ çalışıyor'} · "
         f"yayında **{len(pub)}** · hazır bekleyen **{len(ready)}** (~{len(ready) / max(1, len(c['publish_slots'])):.1f} gün) · planlanan **{len(planned)}**", '',
         f"Yayın saatleri: {', '.join(c['publish_slots'])} · Yönetmek için: **Actions → kontrol → Run workflow**", '',
         '| Bölüm | Hayvan | Durum | YouTube | Instagram | Yayın | Not |', '|---|---|---|---|---|---|---|']
    order = {'failed': 0, 'ready': 1, 'planned': 2, 'published': 3}
    for e in sorted(eps, key=lambda e: (order.get(e['status'], 9), e['id'] if e['status'] != 'published' else -int(time.mktime(time.strptime(e.get('published_at') or '1970-01-01T00:00:00Z', '%Y-%m-%dT%H:%M:%SZ'))))):
        yt = f"[izle](https://youtu.be/{e['youtube_id']})" if e.get('youtube_id') else '—'
        ig = f"[gör](https://www.instagram.com/reel/{e['instagram_code']}/)" if e.get('instagram_code') else ('✓' if e.get('instagram_id') else '—')
        note = (e.get('error') or '').replace('|', '/')[:90]
        L.append(f"| {e['id']} | {e.get('animal', '')} | {ICON.get(e['status'], e['status'])} | {yt} | {ig} | {tr_time(e.get('published_at'))} | {note} |")
    open(os.path.join(ROOT, 'STATUS.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')

if __name__ == '__main__': write()
