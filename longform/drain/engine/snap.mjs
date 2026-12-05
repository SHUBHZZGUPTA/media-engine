// Preview stills of a drain clip (QC only; CPU WebGL is fine for stills, never for the video).
// Usage: node snap.mjs <work_dir> <clip_id> <out_prefix> t1 t2 ...
import { chromium } from '/home/claude/hfwork/node_modules/playwright/index.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [wk, cid, pre, ...ts] = process.argv.slice(2);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(wk, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(8791);
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
p.on('pageerror', e => console.log('PAGEERR', e.message)); p.on('console', m => console.log('CONSOLE', m.text().slice(0, 200)));
await p.goto(`http://127.0.0.1:8791/${cid}/index.html${process.env.PREVIEW===undefined?'?preview':''}`);
await p.waitForFunction(() => !!(window.__timelines && window.__timelines.main), null, { timeout: 240000, polling: 1000 });
for (const t of ts) { await p.evaluate(t => { window.__timelines.main.seek(t, false); }, Number(t));
  await p.screenshot({ path: `${pre}_${t}.jpg`, type: 'jpeg', quality: 90 }); console.log('snap', t, Date.now()); }
await b.close(); srv.close();
