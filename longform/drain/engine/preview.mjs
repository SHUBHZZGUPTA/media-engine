// Local CPU preview stills of station clips (QC only). usage: node preview.mjs <station_dir> <out_prefix> <id>:<t>,<t> ...
import { chromium } from '/home/claude/hfwork/node_modules/playwright/index.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [wk, pre, ...jobs] = process.argv.slice(2);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' };
const srv = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') u = '/index.html'; const f = path.join(wk, u);
  fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(8795);
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 900 } }); p.on('pageerror', e => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:8795/'); await p.waitForFunction(() => !!window.previewAt, null, { timeout: 60000, polling: 500 });
for (const j of jobs) { const [id, ts] = j.split(':'); for (const t of ts.split(',')) {
  const d = await p.evaluate(async ([id, t]) => { try { return await window.previewAt(id, +t); } catch (e) { return 'ERR ' + e; } }, [id, t]);
  if (d.startsWith('ERR')) { console.log(id, t, d); continue; } fs.writeFileSync(`${pre}_${id}_${t}.jpg`, Buffer.from(d.split(',')[1], 'base64')); } }
await b.close(); srv.close();
