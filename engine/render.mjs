// Minik Yuvalar renderer: serves engine/www + the episode's scene.html, renders every state with Chrome on the GPU,
// writes episodes/<id>/frames/fNNNNN.jpg and frames/anchors.json.   usage: node engine/render.mjs episodes/001-civciv
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { chromium } from 'playwright-core';
const EP = path.resolve(process.argv[2]); const ENGINE = path.dirname(new URL(import.meta.url).pathname); const WWW = path.join(ENGINE, 'www');
fs.copyFileSync(path.join(EP, 'scene.html'), path.join(WWW, '_scene.html'));
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png' };
const srv = http.createServer((q, r) => { const f = path.join(WWW, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(WWW) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
await new Promise(ok => srv.listen(0, '127.0.0.1', ok)); const PORT = srv.address().port;
const OUT = path.join(EP, 'frames'); fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT);
const S = JSON.parse(fs.readFileSync(path.join(EP, 'states.json')));
const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
let pageErr = null; p.on('pageerror', e => { pageErr = e.message; console.log('[page error]', e.message); });
await p.goto(`http://127.0.0.1:${PORT}/_scene.html`); await p.waitForFunction(() => window.READY, null, { timeout: 300000 });
const t0 = Date.now(); const anchors = {};
for (let f = 0; f < S.length; f++) {
  const [a, b64] = await p.evaluate(s => { const a = window.renderState(s); return [a, document.querySelector('canvas').toDataURL('image/jpeg', 0.93).split(',')[1]]; }, S[f]);
  anchors[f] = a; fs.writeFileSync(path.join(OUT, `f${String(f).padStart(5, '0')}.jpg`), Buffer.from(b64, 'base64'));
  if (f % 300 === 0) console.log(`frame ${f}/${S.length} (${((Date.now() - t0) / (f + 1)).toFixed(0)} ms/frame)`);
}
fs.writeFileSync(path.join(OUT, 'anchors.json'), JSON.stringify(anchors));
await b.close(); srv.close(); fs.rmSync(path.join(WWW, '_scene.html'), { force: true });
if (pageErr) { console.error('page error during render'); process.exit(1); }
console.log(`done: ${S.length} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
