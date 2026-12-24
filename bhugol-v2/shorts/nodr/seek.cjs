// node seek.cjs <build_dir> <t1,t2,...> [shot]  -> seeks the timeline, reports errors, optional screenshots /tmp/sk_<t>.jpg
const puppeteer = require('/home/claude/work/node_modules/puppeteer-core');
(async () => { const b = await puppeteer.launch({ executablePath: '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--allow-file-access-from-files', '--no-sandbox'] });
 const p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920 }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (!m.text().includes('ERR_FILE')) console.log('CON', m.type(), m.text().slice(0, 300)); });
 await p.goto('file://' + process.argv[2] + '/index.html'); await new Promise(r => setTimeout(r, 6000));
 for (const t of (process.argv[3] || '1,10').split(',').map(Number)) { const r = await p.evaluate(t => { try { window.__timelines.main.seek(t); return 'ok ' + JSON.stringify(CS); } catch (e) { return 'THROW ' + e.message; } }, t); console.log(t, r);
   if (process.argv[4]) await p.screenshot({ path: `/tmp/sk_${t}.jpg`, type: 'jpeg', quality: 70 }); }
 await b.close(); })();
