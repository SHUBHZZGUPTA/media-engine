// Render the 2D diagrams listed in <proj>/diagrams.json to <proj>/lib/clips/<key>.mp4 (CPU is fine: flat 2D canvas).
// usage: node render_diagrams.mjs <work_dir with index.html+assets> <proj> [key,key]
import { chromium } from '/home/claude/hfwork/node_modules/playwright/index.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const [wk, proj, only] = process.argv.slice(2);
const L = JSON.parse(fs.readFileSync(proj + '/diagrams.json')); const ONLY = only ? only.split(',') : null;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(wk, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(8796);
const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell' });
const pg = await b.newPage({ viewport: { width: 1920, height: 1080 } }); pg.on('pageerror', e => console.log('PAGEERR', e.message));
for (const d of L) {
  if (ONLY && !ONLY.includes(d.key)) continue;
  const out = `${proj}/lib/clips/${d.key}.mp4`, tmp = out.replace('.mp4', '.tmp.mp4');
  await pg.goto(`http://127.0.0.1:8796/index.html?d=${d.d}&dur=${d.dur}&p=${encodeURIComponent(JSON.stringify(d.p))}`);
  await pg.waitForFunction(() => window.__ok || window.__err, null, { polling: 300, timeout: 120000 });
  const err = await pg.evaluate(() => window.__err); if (err) { console.log('ERR', d.key, err); continue; }
  const enc = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
  const N = Math.ceil(d.dur * 30); const t0 = Date.now();
  for (let f = 0; f < N; f++) { await pg.evaluate(t => window.__seek(t), f / 30); const buf = await pg.screenshot({ type: 'jpeg', quality: 93 }); if (!enc.stdin.write(buf)) await new Promise(r => enc.stdin.once('drain', r)); }
  enc.stdin.end(); await new Promise(r => enc.on('close', r)); fs.renameSync(tmp, out); console.log('DONE', d.key, N, ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
await b.close(); srv.close();
