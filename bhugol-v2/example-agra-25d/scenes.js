  // ---------- helpers for this video ----------
  const A = (name, h, parent) => { const [w0, h0] = D.art[name]; const e = mk('img', { src: `assets/${name}.png`, class: 'act', alt: '' }, parent || fx);
    e.W = w0 * h / h0; e.H = h; e.style.height = h + 'px'; e.style.width = e.W.toFixed(1) + 'px'; return e; };
  const pos = (el, cx, bot) => { el.X = cx - el.W / 2; el.Y = bot - el.H; tl.set(el, { x: el.X, y: el.Y }, 0); return el; };
  const rideA = (el, key, dx, dy) => { ride(el, key, -el.W / 2 + (dx || 0), -el.H + (dy || 0)); return el; };
  const popA = (el, at, snd) => { tl.fromTo(el, { opacity: 0, scale: .55 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(1.7)', ...IR }, at); if (snd !== false) ev(at, snd || 'card'); };
  const dropA = (el, at) => { tl.fromTo(el, { opacity: 0, y: (el.Y || 0) - 520 }, { opacity: 1, y: el.Y || 0, duration: .3, ease: 'power3.in', ...IR }, at); ev(at + .3, 'thud'); };
  const swap = (a, b, at) => { tl.to(a, { opacity: 0, duration: .12 }, at); tl.fromTo(b, { opacity: 0, scale: .92 }, { opacity: 1, scale: 1, duration: .22, ease: 'power3.out', ...IR }, at); };
  const TT = (html, top) => { const e = mk('div', { class: 'ttl' }, $('titles')); e.style.top = top + 'px'; e.innerHTML = html; return e; };
  const big = (txt, px) => `<div style="font-size:${px}px;-webkit-text-stroke-width:${Math.round(px * .15)}px">${txt}</div>`;
  const stampAt = (txt, x, y, at, rot) => { const s = mk('div', { class: 'stamp' }, hud); s.innerHTML = txt; x = Math.max(30, Math.min(x, 1035 - s.offsetWidth)); place(s, x, y);
    tl.fromTo(s, { opacity: 0, scale: 2.2, rotation: (rot || -8) - 6 }, { opacity: 1, scale: 1, rotation: rot || -8, duration: .26, ease: 'power4.in', ...IR }, at); ev(at + .24, 'stamp'); return s; };
  const bubble = (txt, x, y, at) => { const b = mk('div', { class: 'bubble' }, hud); b.textContent = txt; place(b, x, y); pop(b, at, .3); ev(at, 'card'); return b; };
  const along = (pts, u) => { u = Math.min(1, Math.max(0, u)) * (pts.length - 1); const i = Math.min(pts.length - 2, Math.floor(u)), f = u - i; return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f]; };
  const draw = (r, at, dur) => { for (const p of r) { tl.set(p, { attr: { opacity: p.OP } }, at); tl.fromTo(p, { attr: { 'stroke-dashoffset': 1 } }, { attr: { 'stroke-dashoffset': 0 }, duration: dur, ease: 'power1.inOut', ...IR }, at); } ev(at, 'whoosh'); };
  const hide = (r, at) => { for (const p of r) tl.to(p, { attr: { opacity: 0 }, duration: .3, ...IR }, at); };
  const fill = (k, v, at, d) => tl.to(TER[k], { attr: { 'fill-opacity': v }, duration: d || .4, ...IR }, at);
  const F0 = { MUG: .26, MAR: .8 };
  const panel = (x, y, w, h) => { const p = mk('div', { class: 'panel' }, fx); Object.assign(p.style, { width: w + 'px', height: h + 'px' }); place(p, x, y); return p; };

  // ===== frame 0 / L0 hook: How do you escape the most powerful emperor on Earth? =====
  const cov = TT(big('HOW DID HE', 118) + big('ESCAPE THE <span class="box">EMPEROR?</span>', 100), 150);
  tl.set(cov, { opacity: 1 }, 0); tl.to(cov, { opacity: 0, y: -30, scale: .92, duration: .28, ease: 'power2.in' }, .12);
  tl.fromTo($('badge'), { opacity: 1 }, { opacity: 1, duration: .1, ...IR }, 0);
  const hero = pos(A('s_basket', 560), 540, 1230); tl.set(hero, { opacity: 1 }, 0);
  const agP = pin('agra', 'AGRA'); ride(agP, 'agra'); tl.set(agP, { opacity: 1 }, 0);
  const h1 = TT(big('ESCAPE <span class="k">HOW?</span>', 170), 190);
  tl.fromTo(h1, { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: .3, ease: 'expo.out', ...IR }, .45); ev(.45, 'slam'); out(h1, C(0, 2, .1));
  PUN(C(0, 1, .05), 1.1, C(0, 2)); PUN(C(0, 2, .1), 1.16, C(1, 0));
  fill('MUG', .6, C(0, 1), .3); fill('MUG', F0.MUG, C(0, 2, .3), .4);
  tl.to(hero, { keyframes: [{ rotation: -4, duration: .12 }, { rotation: 4, duration: .12 }, { rotation: 0, duration: .12 }] }, C(0, 0, .3));
  out(hero, C(1, 0, -.05)); out(agP, C(1, 0, -.05));

  // ===== L1 Step one: get invited to his birthday =====
  const sc = pos(A('scroll', 520), 540, 1010); dropA(sc, C(1, 0, -.05));
  const s1 = stampAt('STEP 1', 110, 300, C(1, 0, .15), -9);
  const cake = emo('🎂', 190); place(cake, 445, 640); pop(cake, C(1, 2, -.05)); ev(C(1, 2, -.05), 'chime');
  const inv = TT(big('YOU\'RE <span class="k">INVITED</span>', 110), 1050); MO.textIn(inv, C(1, 1));
  out(sc, C(2, 0, -.08)); out(s1, C(2, 0, -.08)); out(cake, C(2, 0, -.08)); out(inv, C(2, 0, -.08));

  // ===== L2 It's 1666. Aurangzeb rules most of India =====
  const tT = C(2, 0, -.05);
  tl.to($('flash'), { keyframes: [{ opacity: .8, duration: .07 }, { opacity: 0, duration: .5 }] }, tT); ev(tT, 'flash');
  const yr = TT(big('⏪ <span class="k n">2026</span>', 190), 200);
  MO.textIn(yr, tT); { const n = yr.querySelector('.n'); const st = { v: 2026 }; tl.fromTo(st, { v: 2026 }, { v: 1666, duration: .9, ease: 'power3.out', ...IR, onUpdate: () => { n.textContent = Math.round(st.v); } }, C(2, 0)); }
  out(yr, C(2, 1, .3));
  const emp = pos(A('emperor', 620), 250, 1250); popA(emp, C(2, 1, .1));
  fill('MUG', .62, C(2, 2, -.1), .5); tl.to(TER.MUGo, { attr: { 'stroke-width': 6 }, duration: .4, ...IR }, C(2, 2, -.1));
  const mLab = lab('MUGHAL EMPIRE'); mLab.style.fontSize = '64px'; ride(mLab, 'mug_c', -200, -40); pop(mLab, C(2, 2)); ev(C(2, 2), 'boom');

  // ===== L3 Kings everywhere bow to him =====
  const bows = [[690, 800], [880, 1010], [660, 1230]].map(([x, b], i) => { const k = pos(A('king_bow', 300), x, b); tl.set(k, { transformOrigin: '60% 100%' }, 0);
    tl.fromTo(k, { opacity: 0, scale: .5, rotation: -14 }, { opacity: 1, scale: 1, rotation: 0, duration: .35, ease: 'back.out(1.6)', ...IR }, C(3, 0, i * .32)); ev(C(3, 0, i * .32), 'card');
    tl.to(k, { keyframes: [{ rotation: 9, duration: .22 }, { rotation: 0, duration: .25 }] }, C(3, 1, i * .12)); return k; });
  for (const k of bows) out(k, C(4, 0, -.1)); out(emp, C(4, 0, -.1)); out(mLab, C(4, 0, -.1));
  fill('MUG', F0.MUG, C(4, 0, -.1)); tl.to(TER.MUGo, { attr: { 'stroke-width': 3 }, duration: .4, ...IR }, C(4, 0, -.1));

  // ===== L4 But near today's Pune, one Maratha leader won't. Shivaji Maharaj. =====
  const puP = pin('pune', 'PUNE'); ride(puP, 'pune'); tl.fromTo(puP, { opacity: 0, y: -50 }, { opacity: 1, y: 0, duration: .35, ease: 'back.out(2)', ...IR }, C(4, 0, .25)); ev(C(4, 0, .25), 'card');
  fill('MAR', 1, C(4, 1, -.1), .25); fill('MAR', F0.MAR, C(4, 1, .5), .4);
  const shv = pos(A('shivaji', 680), 760, 1250); popA(shv, C(4, 1, .05), 'boom'); PUN(C(4, 1, .1), 1.12, C(4, 2));
  const nm = TT(big('<span class="k">SHIVAJI</span> MAHARAJ', 112), 210);
  tl.fromTo(nm, { opacity: 0, scale: 1.5 }, { opacity: 1, scale: 1, duration: .3, ease: 'expo.out', ...IR }, C(4, 2)); ev(C(4, 2), 'slam');
  out(nm, C(5, 0, -.05)); out(shv, C(5, 0, -.05)); out(puP, C(5, 1));

  // ===== L5 So the emperor sends a giant army =====
  const emp2 = pos(A('e_point', 520), 820, 760); popA(emp2, C(5, 0));
  const army = A('army', 300); { const t0 = C(5, 1, -.1), t1 = C(6, 1, -.2); ANCH.push({ el: army, dx: -army.W / 2, dy: -army.H + 40, fn: t => along(M.rpts.army, EASE.soft((t - t0) / (t1 - t0))) }); }
  popA(army, C(5, 1, -.1), 'whoosh'); draw(RT.army, C(5, 1, -.1), 2.2);
  out(emp2, C(6, 0, -.05));

  // ===== L6 cornered at Purandar fort... signs a peace deal =====
  const fortP = rideA(A('fort', 230), 'purandar', -150, 40); popA(fortP, C(6, 0, .1));
  const ring = mk('div', { class: 'ring' }, hud); ride(ring, 'purandar', -150, -60); ring.style.borderColor = '#FF3B30'; ring.style.width = '330px'; ring.style.height = '330px'; ring.style.margin = '-165px 0 0 -165px';
  tl.fromTo(ring, { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: .35, ease: 'power3.out', ...IR }, C(6, 1)); ev(C(6, 1), 'boom');
  const pLab = lab('PURANDAR'); ride(pLab, 'purandar', -270, -260); pop(pLab, C(6, 1, .05));
  const y65 = stampAt('1665', 650, 330, C(6, 1, .3), 8);
  const tre = pos(A('scroll', 360), 800, 1250); dropA(tre, C(6, 2, -.05));
  const treT = TT(big('PEACE <span class="k">DEAL</span>', 96), 620); treT.style.left = '260px'; MO.textIn(treT, C(6, 2, .1));
  out(army, C(6, 1, -.1)); hide(RT.army, C(6, 0, .2));
  for (const e of [fortP, ring, pLab, y65, tre, treT]) out(e, C(7, 0, -.08));

  // ===== L7 The price? 23 of his forts. He keeps just 12. =====
  const pn1 = panel(96, 500, 888, 680); pop(pn1, C(7, 0, -.1), .8, 'power3.out');
  const GRID = []; for (let i = 0; i < 35; i++) { const f = A('fort', 104); pos(f, 174 + (i % 7) * 122, 640 + Math.floor(i / 7) * 122); GRID.push(f); }
  const LOST = [0, 1, 2, 3, 5, 6, 7, 9, 10, 12, 13, 14, 16, 17, 19, 20, 22, 23, 26, 27, 30, 31, 34];
  GRID.forEach((f, i) => tl.fromTo(f, { opacity: 0, scale: .3 }, { opacity: 1, scale: 1, duration: .25, ease: 'back.out(2)', ...IR }, C(7, 0, -.05 + i * .012))); ev(C(7, 0, -.05), 'card');
  const n23 = TT(big('<span class="k n">0</span> FORTS <span style="color:#FF5A4F">GONE</span>', 128), 300); MO.textIn(n23, C(7, 1, -.05)); MO.countUp(n23.querySelector('.n'), 23, C(7, 1, -.05), { dur: 1.0, noScale: true });
  LOST.forEach((gi, j) => { const t = C(7, 1, j * .042); tl.set(GRID[gi], { filter: 'grayscale(1) brightness(.5)' }, t); tl.fromTo(GRID[gi], { scale: 1.25 }, { scale: .86, duration: .2, ease: 'power2.out', ...IR }, t); });
  ev(C(7, 1), 'thud'); ev(C(7, 1, .95), 'boom');
  const k12 = stampAt('KEEPS 12', 300, 1090, C(7, 2, .1), -5); k12.style.color = '#1E9E55'; k12.style.borderColor = '#1E9E55';
  GRID.forEach((f, i) => { if (!LOST.includes(i)) tl.to(f, { keyframes: [{ scale: 1.22, duration: .15 }, { scale: 1, duration: .25 }] }, C(7, 2, .1)); });
  out(pn1, C(8, 0, -.08)); for (const f of GRID) out(f, C(8, 0, -.08), .2); out(n23, C(8, 0, -.08)); out(k12, C(8, 0, -.08));

  // ===== L8 one more thing: he must travel to Agra, to the emperor's court =====
  const one = stampAt('+1 CONDITION', 200, 300, C(8, 0, .05), -6); out(one, C(8, 1, .2));
  const agP2 = pin('agra', 'AGRA'); ride(agP2, 'agra'); tl.fromTo(agP2, { opacity: 0, y: -50 }, { opacity: 1, y: 0, duration: .35, ease: 'back.out(2)', ...IR }, C(8, 1, .1)); ev(C(8, 1, .1), 'thud');
  const puP2 = pin('pune', 'PUNE'); ride(puP2, 'pune'); pop(puP2, C(8, 1, -.1));
  const thr0 = rideA(A('e_throne', 300), 'agra', 190, 60); popA(thr0, C(8, 2));
  draw(RT.north, C(8, 1, .3), 2.6);

  // ===== L9 over 1,000 km from home =====
  const horse = emo('🐎', 120); { const t0 = C(9, 0, -.1), t1 = C(10, 0, -.1); ANCH.push({ el: horse, dx: -60, dy: -110, fn: t => along(M.rpts.north, EASE.soft((t - t0) / (t1 - t0))) }); }
  tl.set(horse, { scaleX: -1 }, 0); pop(horse, C(9, 0, -.1));
  const cK = mk('div', { class: 'card' }, hud); cK.innerHTML = '<div class="lbl">PUNE → AGRA</div><div class="big"><span class="n">0</span><span class="u">+ KM</span></div>';
  place(cK, 260, 300); pop(cK, C(9, 1, -.1)); ev(C(9, 1, -.1), 'card'); MO.countUp(cK.querySelector('.n'), 1000, C(9, 1, -.05), { dur: 1.2, noScale: true });
  out(cK, C(10, 0, -.08)); out(horse, C(10, 0, .1)); out(puP2, C(9, 2)); out(thr0, C(10, 0, -.1)); hide(RT.north, C(10, 0, .2));

  // ===== L10 arrives May 12th... the emperor's 50th birthday =====
  fill('MUG', .1, C(10, 0, -.1), .6);
  const dT = TT(big('12 MAY <span class="k">1666</span>', 120), 190); MO.textIn(dT, C(10, 0)); ev(C(10, 0), 'slam');
  const thr = pos(A('e_throne', 440), 540, 750); popA(thr, C(10, 1, -.1));
  const b50 = stampAt('🎂 50', 700, 800, C(10, 2), 8);
  out(dT, C(11, 0, -.08)); out(b50, C(11, 0, -.08)); out(agP2, C(10, 1));

  // ===== L11 So where does the court make him stand? (open loop 1) =====
  const ROWS = [[300, 775, 'FRONT ROW'], [210, 850, ''], [120, 925, 'BACK ROW']].map(([x, y, t], i) => { const r = mk('div', { class: 'row' }, fx); r.style.width = (1080 - 2 * x) + 'px'; r.textContent = t; place(r, x, y);
    tl.fromTo(r, { opacity: 0, scaleX: .2 }, { opacity: 1, scaleX: 1, duration: .3, ease: 'power3.out', ...IR }, C(11, 0, .1 + i * .18)); return r; }); ev(C(11, 0, .1), 'whoosh');
  const qm = TT(big('<span class="k">WHERE?</span>', 170), 190); tl.fromTo(qm, { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: .3, ease: 'expo.out', ...IR }, C(11, 1)); ev(C(11, 1), 'slam');
  PUN(C(11, 1, .1), 1.12, C(12, 0)); out(qm, C(12, 0, -.08));

  // ===== L12 At the back. With officers of his young son's rank =====
  const sv2 = pos(A('shivaji', 330), 400, 1290), son2 = pos(A('son', 235), 700, 1290);
  dropA(sv2, C(12, 0, -.05)); tl.set(ROWS[2], { background: '#FF3B30', color: '#fff' }, C(12, 0, .25));
  popA(son2, C(12, 2, -.1));
  const eq = TT(big('<span class="k">=</span>', 150), 1080); eq.style.left = '14px'; tl.fromTo(eq, { opacity: 0, scale: 2 }, { opacity: 1, scale: 1, duration: .25, ease: 'expo.out', ...IR }, C(12, 2, .15)); ev(C(12, 2, .15), 'thud');

  // ===== L13 "That's my son's rank!" =====
  const svP = pos(A('s_point', 345), 430, 1290); swap(sv2, svP, C(13, 0, -.05));
  const bb1 = bubble(D.b1, 250, 985, C(13, 0)); PUN(C(13, 0, .1), 1.14, C(14, 0));
  out(bb1, C(14, 0, -.05)); out(eq, C(14, 0, -.05));

  // ===== L14 The story goes, he turned his back on the emperor and walked out =====
  const svB = pos(A('s_back', 345), 420, 1290); swap(svP, svB, C(14, 1, -.05)); ev(C(14, 1, -.05), 'whoosh');
  tl.to(svB, { x: -360, duration: 1.3, ease: 'power1.in' }, C(14, 2, -.1)); tl.to(son2, { x: -520, duration: 1.4, ease: 'power1.in' }, C(14, 2, .05));
  const gasp = [[130, 420], [830, 460], [860, 1000]].map(([x, y], i) => { const g = emo('😱', 130); place(g, x, y); pop(g, C(14, 2, i * .12)); return g; }); ev(C(14, 2), 'boom');
  for (const g of gasp) out(g, C(15, 0, -.05));

  // ===== L15 Nobody does that. =====
  PUN(C(15, 0), 1.22, C(16, 0, -.1)); const ex = emo('❗', 200); place(ex, 760, 330); pop(ex, C(15, 0, .05)); ev(C(15, 0, .05), 'thud');
  tl.to(thr, { keyframes: [{ rotation: -3, duration: .1 }, { rotation: 3, duration: .1 }, { rotation: 0, duration: .1 }] }, C(15, 0, .1));
  out(ex, C(16, 0, -.05)); out(thr, C(16, 0, -.05)); for (const r of ROWS) out(r, C(16, 0, -.05));

  // ===== L16 So the emperor locks him in a house. Guards on every side. =====
  const house = pos(A('house', 640), 540, 1180); dropA(house, C(16, 1, -.1));
  const lock = emo('🔒', 190); place(lock, 445, 880); tl.fromTo(lock, { opacity: 0, scale: 2.4 }, { opacity: 1, scale: 1, duration: .25, ease: 'power4.in', ...IR }, C(16, 1, .45)); ev(C(16, 1, .7), 'stamp');
  const GD = [[130, 1260, 1], [950, 1260, -1], [90, 900, 1], [990, 900, -1]].map(([x, b, sx], i) => { const g = pos(A('guard', 300), x, b); tl.set(g, { scaleX: -sx }, 0);
    tl.fromTo(g, { opacity: 0, y: g.Y + 80 }, { opacity: 1, y: g.Y, duration: .25, ease: 'back.out(2)', ...IR }, C(16, 2, i * .12)); return g; }); ev(C(16, 2), 'thud');

  // ===== L17 No army. No forts. No way out. =====
  const X3 = ['NO ARMY ❌', 'NO FORTS ❌', 'NO WAY OUT ❌'].map((t, i) => stampAt(t, [150, 330, 180][i], [300, 450, 610][i], C(17, i), [-7, 5, -4][i]));
  PUN(C(17, 2, .1), 1.14, C(18, 0)); for (const s of X3) out(s, C(18, 0, -.08)); out(lock, C(18, 0, -.08));

  // ===== L18 So Shivaji Maharaj gets sick. Or at least... he says he does. =====
  tl.to(house, { opacity: .22, duration: .3 }, C(18, 0, -.05)); for (const g of GD) tl.to(g, { opacity: 0, duration: .25 }, C(18, 0, -.05));
  const bed = pos(A('s_bed', 400), 540, 1100); popA(bed, C(18, 0, .05));
  const sick = emo('🤒', 170); place(sick, 760, 500); pop(sick, C(18, 1, -.05)); ev(C(18, 1, -.05), 'card');
  const wink = emo('😉', 200); place(wink, 740, 480); tl.to(sick, { opacity: 0, duration: .1 }, C(18, 2, .35)); pop(wink, C(18, 2, .35)); ev(C(18, 2, .35), 'chime'); PUN(C(18, 2, .4), 1.12, C(19, 0));
  out(bed, C(19, 0, -.08)); out(wink, C(19, 0, -.08));

  // ===== L19 every day he sends out huge baskets of sweets =====
  tl.to(house, { opacity: 1, duration: .3 }, C(19, 0, -.05)); for (const g of GD.slice(0, 2)) tl.to(g, { opacity: 1, duration: .25 }, C(19, 0));
  const P1 = pos(A('porters', 300), 540, 1250), P2 = pos(A('porters', 300), 540, 1250);
  [[P1, C(19, 1, -.1)], [P2, C(19, 1, 1.0)]].forEach(([p, t]) => { tl.fromTo(p, { opacity: 0, x: p.X - 60, scale: .7 }, { opacity: 1, x: p.X + 120, scale: 1, duration: .5, ease: 'power2.out', ...IR }, t);
    tl.to(p, { x: p.X + 900, duration: 1.5, ease: 'power1.in' }, t + .5); ev(t, 'whoosh'); });
  const dy = mk('div', { class: 'card' }, hud); dy.innerHTML = '<div class="lbl">SWEETS SENT OUT</div><div class="big">DAY <span class="n">1</span></div>'; place(dy, 330, 290); pop(dy, C(19, 0)); ev(C(19, 0), 'card');
  MO.countUp(dy.querySelector('.n'), 9, C(19, 1), { dur: 2.4, noScale: true });
  const ld = emo('🍬', 110); place(ld, 150, 420); pop(ld, C(19, 1, .3));
  out(dy, C(20, 0, -.08)); out(ld, C(20, 0, -.08));

  // ===== L20 At first, the guards check every single basket =====
  tl.to(house, { opacity: .22, duration: .3 }, C(20, 0, -.05)); for (const g of GD.slice(0, 2)) tl.to(g, { opacity: 0, duration: .2 }, C(20, 0, -.05));
  const gc = pos(A('g_check', 600), 540, 1250); popA(gc, C(20, 1, -.1));
  const chk = stampAt('CHECKED ✅', 560, 330, C(20, 2), 7);

  // ===== L21 "Sweets. Again." =====
  const bb2 = bubble(D.b2, 480, 500, C(21, 0)); out(chk, C(21, 0, -.05)); out(bb2, C(22, 0, -.05));

  // ===== L22 Weeks pass. And the guards stop checking. =====
  const wk = mk('div', { class: 'card' }, hud); wk.innerHTML = '<div class="lbl">LOCKED IN AGRA</div><div class="big">WEEK <span class="n">1</span></div>'; place(wk, 300, 290); pop(wk, C(22, 0, -.05)); ev(C(22, 0, -.05), 'card');
  MO.countUp(wk.querySelector('.n'), 13, C(22, 0), { dur: 1.3, noScale: true });
  const gs = pos(A('g_sleep', 620), 540, 1250); swap(gc, gs, C(22, 2, -.1)); ev(C(22, 2, -.1), 'thud');
  const zz = emo('💤', 170); place(zz, 700, 560); pop(zz, C(22, 2, .15));
  out(wk, C(23, 0, -.08));

  // ===== L23 But that's still not the clever part (open loop 2) =====
  PUN(C(23, 1), 1.2, C(24, 0, -.1)); const eye = emo('👀', 200); place(eye, 150, 420); pop(eye, C(23, 0, .1)); ev(C(23, 1), 'boom');
  out(eye, C(24, 0, -.08)); out(gs, C(24, 0, -.08)); out(zz, C(24, 0, -.08));

  // ===== L24 One August evening, two baskets leave the house =====
  tl.to($('sepia'), { opacity: .2, duration: .5 }, C(24, 0, -.05)); tl.to(house, { opacity: 1, duration: .3 }, C(24, 0, -.05));
  const aug = TT(big('AUGUST <span class="k">1666</span>', 120), 190); MO.textIn(aug, C(24, 0)); ev(C(24, 0), 'slam');
  const gs2 = pos(A('g_sleep', 300), 130, 1260); popA(gs2, C(24, 0, .1), false);
  const Q1 = pos(A('porters', 300), 540, 1250), Q2 = pos(A('porters', 300), 540, 1250);
  [[Q1, C(24, 1, -.1)], [Q2, C(24, 1, .55)]].forEach(([p, t]) => { tl.fromTo(p, { opacity: 0, x: p.X - 60, scale: .7 }, { opacity: 1, x: p.X + 60, scale: 1, duration: .45, ease: 'power2.out', ...IR }, t);
    tl.to(p, { x: p.X + 900, duration: 1.9, ease: 'power1.in' }, t + .45); ev(t, 'whoosh'); });
  const two = stampAt('2 BASKETS', 560, 420, C(24, 1, .2), 7);
  out(aug, C(25, 0, -.08)); out(two, C(25, 0, -.08)); out(gs2, C(25, 0, -.08));

  // ===== L25 Inside one: Shivaji Maharaj. Inside the other: his son. =====
  tl.to(house, { opacity: .18, duration: .3 }, C(25, 0, -.05));
  const b1 = pos(A('s_basket', 500), 290, 1180), b2 = pos(A('son_basket', 420), 800, 1180);
  popA(b1, C(25, 1, -.1), 'boom'); PUN(C(25, 1), 1.14, C(25, 2)); popA(b2, C(25, 2, .25), 'thud');
  const sh1 = emo('🤫', 130); place(sh1, 470, 470); pop(sh1, C(25, 1, .2));
  out(b1, C(26, 0, -.08)); out(b2, C(26, 0, -.08)); out(sh1, C(26, 0, -.08));

  // ===== L26 Back in his bed lies a lookalike, wearing his gold bracelet =====
  const dec = pos(A('decoy', 400), 540, 1080); popA(dec, C(26, 0, .05));
  const spk = emo('✨', 170); place(spk, 250, 900); pop(spk, C(26, 2, .1)); ev(C(26, 2, .1), 'sparkle');
  const ringB = mk('div', { class: 'ring' }, hud); place(ringB, 360, 1000); tl.fromTo(ringB, { opacity: 0, scale: 2 }, { opacity: 1, scale: 1, duration: .3, ease: 'power3.out', ...IR }, C(26, 2, .1));
  const fk = stampAt('LOOKALIKE', 520, 420, C(26, 1, .1), 6);

  // ===== L27 So the guards think he's still asleep =====
  out(fk, C(27, 0, -.05)); out(spk, C(27, 0, -.05)); out(ringB, C(27, 0, -.05));
  const gp = pos(A('guard', 420), 900, 1270); popA(gp, C(27, 0));
  const th = emo('💭', 220); place(th, 640, 430); pop(th, C(27, 1, -.1)); const th2 = emo('😴', 100); place(th2, 700, 470); pop(th2, C(27, 1, .05)); ev(C(27, 1, -.1), 'card');
  for (const e of [gp, th, th2, dec]) out(e, C(28, 0, -.08));

  // ===== L28 By the time they find out, he's gone... dressed as a holy man =====
  const gk = pos(A('g_shock', 540), 300, 1250); popA(gk, C(28, 0, .05), 'boom'); tl.to($('flash'), { keyframes: [{ opacity: .5, duration: .06 }, { opacity: 0, duration: .4 }] }, C(28, 0, .05));
  const gone = stampAt('GONE!', 560, 330, C(28, 1), 8);
  const sad = pos(A('s_sadhu', 560), 800, 1250); popA(sad, C(28, 2, -.05)); PUN(C(28, 2), 1.12, C(29, 0));
  for (const e of [gk, gone, sad, house]) out(e, C(29, 0, -.08));
  tl.to($('sepia'), { opacity: 0, duration: .5 }, C(29, 0));

  // ===== L29 he didn't run south. He went east, the long way around India =====
  fill('MUG', F0.MUG, C(29, 0), .6);
  const agP3 = pin('agra', 'AGRA'); ride(agP3, 'agra'); pop(agP3, C(29, 0, .2));
  draw(RT.southx, C(29, 1, -.1), .8);
  const SR = [.45, .75, 1].map((u, i) => { const e = emo('🔍', 110); ride(e, null, -55, -55); ANCH[ANCH.length - 1].xy = along(M.rpts.southx, u); pop(e, C(29, 1, .1 + i * .15)); return e; });
  const xS = emo('❌', 150); ride(xS, null, -75, -75); ANCH[ANCH.length - 1].xy = along(M.rpts.southx, .6); pop(xS, C(29, 1, .7)); ev(C(29, 1, .7), 'stamp');
  for (const e of SR) out(e, C(29, 2, .2)); out(xS, C(29, 2, .4)); hide(RT.southx, C(29, 2, .3));
  const tH0 = C(29, 2, -.05), tH1 = C(30, 0, -.2);
  draw(RT.home, tH0, tH1 - tH0);
  const walker = A('s_sadhu', 190); ANCH.push({ el: walker, dx: -walker.W / 2, dy: -walker.H + 10, fn: t => along(M.rpts.home, (t - tH0) / (tH1 - tH0)) }); popA(walker, tH0, false);
  [['benares', 'BENARES', .33], ['gaya', 'GAYA', .45], ['golconda', 'GOLCONDA', .8]].forEach(([k, l, u]) => { const p = pin(k, l); ride(p, k); p.querySelector('.tag').style.fontSize = '40px'; pop(p, tH0 + u * (tH1 - tH0)); out(p, C(30, 0, .1)); });
  const lw = TT(big('THE <span class="k">LONG</span> WAY', 110), 200); MO.textIn(lw, C(29, 3)); ev(C(29, 3), 'slam'); out(lw, C(30, 0, -.08));
  out(walker, C(30, 0, .1)); out(agP3, C(30, 0, .1)); hide(RT.home, C(30, 1));

  // ===== L30 Back home, he takes his forts back. One by one. =====
  const pn2 = panel(96, 500, 888, 680); pop(pn2, C(30, 0, .1), .8, 'power3.out');
  const G2 = []; for (let i = 0; i < 35; i++) { const f = A('fort', 104); pos(f, 174 + (i % 7) * 122, 640 + Math.floor(i / 7) * 122); if (LOST.includes(i)) tl.set(f, { filter: 'grayscale(1) brightness(.5)' }, 0); G2.push(f); }
  G2.forEach((f, i) => tl.fromTo(f, { opacity: 0, scale: .3 }, { opacity: 1, scale: 1, duration: .25, ease: 'back.out(2)', ...IR }, C(30, 0, .15 + i * .01))); ev(C(30, 0, .15), 'card');
  { const t0 = C(30, 1, -.05), t1 = C(31, 0, -.45); LOST.forEach((gi, j) => { const t = t0 + (t1 - t0) * j / LOST.length; tl.set(G2[gi], { filter: 'none' }, t); tl.fromTo(G2[gi], { scale: 1.3 }, { scale: 1, duration: .22, ease: 'power2.out', ...IR }, t); });
    for (let j = 0; j < 5; j++) ev(t0 + (t1 - t0) * j / 5, j % 2 ? 'thud' : 'chime'); }
  const fb = TT(big('FORTS <span class="k">BACK</span>', 130), 300); MO.textIn(fb, C(30, 1));
  fill('MAR', 1, C(30, 1), .4);
  out(pn2, C(31, 0, -.1)); for (const f of G2) out(f, C(31, 0, -.1), .2); out(fb, C(31, 0, -.1));

  // ===== L31 eight years later, the man in the basket is crowned king =====
  const y8 = TT(big('<span class="k">8 YEARS</span> LATER', 124), 180); MO.textIn(y8, C(31, 0)); ev(C(31, 0), 'slam');
  const rays = mk('div', { class: 'rays' }, fx); place(rays, -160, 60);
  const king = pos(A('s_king', 700), 540, 1260);
  const tK = C(31, 2, -.1);
  tl.to($('flash'), { keyframes: [{ opacity: .85, duration: .07 }, { opacity: 0, duration: .6 }] }, tK); ev(tK, 'flash');
  tl.fromTo(rays, { opacity: 0 }, { opacity: 1, duration: .4, ...IR }, tK); tl.fromTo(rays, { scale: .4, rotation: 0 }, { scale: 1, rotation: 30, duration: C(32, 0, -.1) - tK, ease: 'power2.out', ...IR }, tK);
  tl.fromTo(king, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .5, ease: 'back.out(1.5)', ...IR }, tK); PUN(tK + .1, 1.16, tK + 1.2);
  const cr = stampAt('1674 👑', 650, 380, tK + .45, 8); cr.style.color = '#B8860B'; cr.style.borderColor = '#FFC23A';
  const CF = []; for (let i = 0; i < 14; i++) { const c = emo(i % 2 ? '✨' : '🎉', 80 + (i * 17) % 50); const x = 60 + (i * 211) % 940, y1 = 300 + (i * 97) % 760;
    tl.fromTo(c, { opacity: 0, x, y: y1 + 200, scale: .3 }, { opacity: 1, y: y1, scale: 1, duration: .5, ease: 'back.out(1.8)', ...IR }, tK + .15 + i * .04); CF.push(c); }
  ev(tK + .2, 'sparkle');

  // ===== L32 Which makes you wonder... (loop back to frame 0) =====
  const tE = C(32, 0, -.1);
  for (const e of [king, rays, cr, y8, ...CF]) out(e, tE, .3);
  fill('MAR', F0.MAR, tE); fill('MUG', F0.MUG, tE);
  const hero2 = pos(A('s_basket', 560), 540, 1230); tl.fromTo(hero2, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .45, ease: 'power3.out', ...IR }, tE + .35);
  const agE = pin('agra', 'AGRA'); ride(agE, 'agra'); tl.fromTo(agE, { opacity: 0 }, { opacity: 1, duration: .3, ...IR }, tE + .35);
  const wq = emo('🤔', 170); place(wq, 800, 420); pop(wq, tE + .1); out(wq, D.dur - .45, .25);
