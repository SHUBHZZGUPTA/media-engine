// Per-frame tracks for the 2D overlay pass (water level, projected labels and lines), computed with the same camera maths
// as engine.js but without rendering. usage: node track_gen.mjs <clips3d.json> <out_dir>
import * as T3 from '/home/claude/hfwork/node_modules/three/build/three.module.js';
import fs from 'node:fs';
const g = await import('/home/claude/hfwork/node_modules/gsap/dist/gsap.js'); const gsap = g.gsap || g.default.gsap || g.default;
const [src, out] = process.argv.slice(2); const CL = JSON.parse(fs.readFileSync(src)); fs.mkdirSync(out, { recursive: true });
for (const [id, D] of Object.entries(CL)) {
  const [L0, L1, B0, B1] = D.bbox, latm = (B0 + B1) / 2; const Wt = 100, Ht = Wt * (B1 - B0) / ((L1 - L0) * Math.cos(latm * Math.PI / 180));
  const geo = (lon, lat) => [((lon - L0) / (L1 - L0) - .5) * Wt, ((lat - B0) / (B1 - B0) - .5) * Ht];
  const cam = new T3.PerspectiveCamera(D.fov || 34, 1920 / 1080, 0.05, 4000);
  const S = { lon: D.cam[0][1], lat: D.cam[0][2], dist: D.cam[0][3], az: D.cam[0][4], tilt: D.cam[0][5], wl: D.water[0][1], satMix: D.water[0][2] ?? 0 };
  const tl = gsap.timeline({ paused: true });
  for (let i = 1; i < D.cam.length; i++) { const [t, lon, lat, dist, az, tilt, e] = D.cam[i], tp = D.cam[i - 1][0]; tl.to(S, { lon, lat, dist, az, tilt, duration: t - tp, ease: e || 'sine.inOut' }, tp); }
  for (let i = 1; i < D.water.length; i++) { const [t, wl, sm, e] = D.water[i], tp = D.water[i - 1][0]; tl.to(S, { wl, satMix: sm ?? 0, duration: t - tp, ease: e || 'power1.inOut' }, tp); }
  tl.set({}, {}, D.dur);
  const N = Math.round(D.dur * 30), tr = { wl: [], labels: {}, lines: {} }, v = new T3.Vector3();
  const pj = (lon, lat) => { const [x, y] = geo(lon, lat); v.set(x, y, 0).project(cam); return v.z < 1 && Math.abs(v.x) < 1.4 && Math.abs(v.y) < 1.4 ? [Math.round((v.x * .5 + .5) * 1920), Math.round((-v.y * .5 + .5) * 1080)] : null; };
  for (const l of D.labels || []) tr.labels[l.text] = []; for (const l of D.lines || []) tr.lines[l.name] = [];
  for (let f = 0; f < N; f++) { tl.seek(f / 30, false);
    const [x, y] = geo(S.lon, S.lat), az = S.az * Math.PI / 180, tt = S.tilt * Math.PI / 180;
    cam.position.set(x - Math.sin(az) * Math.sin(tt) * S.dist, y - Math.cos(az) * Math.sin(tt) * S.dist, Math.cos(tt) * S.dist); cam.up.set(Math.sin(az), Math.cos(az), 0); cam.lookAt(x, y, 0); cam.updateMatrixWorld();
    tr.wl.push(+S.wl.toFixed(3));
    for (const l of D.labels || []) tr.labels[l.text].push(pj(l.lon, l.lat));
    for (const l of D.lines || []) tr.lines[l.name].push(l.pts.map(p => pj(p[0], p[1]))); }
  fs.writeFileSync(`${out}/d3_${id}.json`, JSON.stringify(tr));
}
console.log('tracks', Object.keys(CL).length);
