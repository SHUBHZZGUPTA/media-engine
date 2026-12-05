// BHUGOL "drain the sea" 3D engine (Dec 2026). Shared by drain.html (previews, with HUD) and station.html (GPU render
// on Shubham's laptop through the Claude desktop browser pane). Pure terrain + water; HUD and labels are composited later.
// makeClip(T3, gsap, canvas, spec, base) -> { draw(t), state, project(lon,lat) -> [x,y,visible], dur }
export async function makeClip(T3, gsap, canvas, D, base) {
  const M = D.meta;
  const R = new T3.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  R.setPixelRatio(D.pr || 1); R.setSize(1920, 1080, false); R.outputColorSpace = T3.SRGBColorSpace;
  const scene = new T3.Scene();
  const cam = new T3.PerspectiveCamera(D.fov || 34, 1920 / 1080, D.near || 0.05, 4000);
  const [L0, L1, B0, B1] = M.bbox, latm = (B0 + B1) / 2;
  const Wt = 100, Ht = Wt * (B1 - B0) / ((L1 - L0) * Math.cos(latm * Math.PI / 180));
  const UPM = Wt / ((L1 - L0) * 111320 * Math.cos(latm * Math.PI / 180));
  const geo = (lon, lat) => [((lon - L0) / (L1 - L0) - .5) * Wt, ((lat - B0) / (B1 - B0) - .5) * Ht];
  const load = (u, srgb) => new Promise((ok, bad) => new T3.TextureLoader().load(u, t => { t.flipY = false; if (srgb) t.colorSpace = T3.SRGBColorSpace;
    t.anisotropy = 8; t.generateMipmaps = !!srgb; t.minFilter = srgb ? T3.LinearMipmapLinearFilter : T3.NearestFilter; t.magFilter = srgb ? T3.LinearFilter : T3.NearestFilter; ok(t); }, undefined, bad));
  const [elevT, satT] = await Promise.all([load(base + M.elev, false), load(base + M.sat, true)]);
  const U = { elev: { value: elevT }, sat: { value: satT }, gw: { value: new T3.Vector2(M.size[0], M.size[1]) },
    K: { value: UPM * (D.exag || 30) }, C: { value: D.comp || 0 }, wl: { value: 0 }, satMix: { value: 0 },
    camP: { value: new T3.Vector3() }, fogC: { value: new T3.Color(D.fog || '#cfe3ef') }, fogN: { value: D.fogN || 60 }, fogF: { value: D.fogF || 400 },
    sun: { value: new T3.Vector3(-0.55, 0.62, 0.56).normalize() }, foam: { value: D.foam || 0.6 }, emph: { value: 1 },
    LK: { value: D.land_k ?? 0.35 }, satB: { value: D.sat_gain || 1.35 } };
  const COMMON = `
uniform highp sampler2D elev; uniform vec2 gw; uniform float K, C, wl, LK;
float dec(ivec2 p){ p = clamp(p, ivec2(0), ivec2(gw) - 1); vec3 c = texelFetch(elev, p, 0).rgb * 255.0;
  return (c.r * 65536.0 + c.g * 256.0 + c.b) / 16777215.0 * 22000.0 - 11000.0; }
float elAt(vec2 uv){ vec2 f = vec2(uv.x, 1.0 - uv.y) * (gw - 1.0); ivec2 i = ivec2(floor(f)); vec2 t = fract(f);
  return mix(mix(dec(i), dec(i + ivec2(1, 0)), t.x), mix(dec(i + ivec2(0, 1)), dec(i + ivec2(1, 1)), t.x), t.y); }
float zOf(float e){ float a = abs(e); float m = C > 0.0 ? C * log(1.0 + a / C) : a; return sign(e) * m * K * (e > 0.0 ? LK : 1.0); }
`;
  const seg = D.seg || 1400;
  const terr = new T3.Mesh(new T3.PlaneGeometry(Wt, Ht, seg, Math.round(seg * Ht / Wt)), new T3.ShaderMaterial({ uniforms: U, glslVersion: T3.GLSL3,
    vertexShader: COMMON + `out vec2 vUv; out float vEl; out vec3 vW;
      void main(){ vUv = uv; vEl = elAt(uv); vec3 p = position; p.z = zOf(vEl); vec4 w = modelMatrix * vec4(p, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: COMMON + `uniform sampler2D sat; uniform vec3 camP, fogC, sun; uniform float fogN, fogF, satMix, emph, satB; in vec2 vUv; in float vEl; in vec3 vW; out vec4 o;
      vec3 floorCol(float e){ float d = -e;${D.floor ? `
        return mix(vec3(${D.floor[0].join(',')}), vec3(${D.floor[1].join(',')}), smoothstep(0.0, 4000.0, d)); }
      vec3 floorColX(float e){ float d = -e;` : ''}
        vec3 c = mix(vec3(.90,.84,.69), vec3(.83,.78,.66), smoothstep(0.0, 120.0, d));
        c = mix(c, vec3(.66,.64,.62), smoothstep(150.0, 1500.0, d));
        return mix(c, vec3(.56,.55,.56), smoothstep(1500.0, 5000.0, d)); }
      void main(){
        vec2 px = 1.0 / gw; float dx = (elAt(vUv + vec2(px.x, 0.0)) - elAt(vUv - vec2(px.x, 0.0)));
        float dy = (elAt(vUv + vec2(0.0, px.y)) - elAt(vUv - vec2(0.0, px.y)));
        float sx = 2.0 * px.x * ${Wt.toFixed(3)}, sy = 2.0 * px.y * ${Ht.toFixed(3)};
        vec3 n = normalize(vec3(-(zOf(vEl + dx * .5) - zOf(vEl - dx * .5)) / sx, -(zOf(vEl + dy * .5) - zOf(vEl - dy * .5)) / sy, 1.0));
        float lam = clamp(dot(n, sun), 0.0, 1.0); float sh = .52 + .62 * lam;
        vec3 raw = texture(sat, vec2(vUv.x, 1.0 - vUv.y)).rgb;
        vec3 s = pow(raw, vec3(.72)) * satB; float g = dot(s, vec3(.3,.59,.11)); s = clamp(mix(vec3(g), s, 1.18), 0.0, 1.0); s = mix(vec3(.13,.16,.10), s, smoothstep(.02, .09, dot(s, vec3(.3,.59,.11))));
        float rl = dot(raw, vec3(.3,.59,.11));
        float wet = max(smoothstep(.0, .06, raw.b - raw.r) * (1.0 - smoothstep(.22, .38, rl)), (1.0 - smoothstep(.02, .035, rl)) * (1.0 - smoothstep(4.0, 8.0, vEl)));
        vec3 col;
        if (vEl > 0.0) col = mix(s * mix(1.0, sh * 1.05, .45) * emph, floorCol(-0.5) * sh, wet);
        else col = floorCol(vEl) * sh;
        float f = smoothstep(fogN, fogF, length(vW - camP)); o = vec4(mix(col, fogC, f), 1.0); }` }));
  scene.add(terr);
  const wat = new T3.Mesh(new T3.PlaneGeometry(Wt, Ht, 4, 4), new T3.ShaderMaterial({ uniforms: U, glslVersion: T3.GLSL3, transparent: true, depthWrite: false,
    vertexShader: `uniform float K, C, wl, LK; out vec2 vUv; out vec3 vW;
      float zOf(float e){ float a = abs(e); float m = C > 0.0 ? C * log(1.0 + a / C) : a; return sign(e) * m * K * (e > 0.0 ? LK : 1.0); }
      void main(){ vUv = uv; vec3 p = position; p.z = zOf(wl); vec4 w = modelMatrix * vec4(p, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: COMMON + `uniform sampler2D sat; uniform vec3 camP, fogC, sun; uniform float fogN, fogF, satMix, foam, satB; in vec2 vUv; in vec3 vW; out vec4 o;
      void main(){ float e = elAt(vUv); float d = wl - e; if (d <= 0.0) discard;
        vec3 c = mix(vec3(.62,.88,.82), vec3(.30,.75,.78), smoothstep(0.0, 4.0, d));
        c = mix(c, vec3(.14,.57,.72), smoothstep(4.0, 50.0, d));
        c = mix(c, vec3(.08,.39,.64), smoothstep(50.0, 700.0, d));
        c = mix(c, vec3(.05,.25,.50), smoothstep(700.0, 4500.0, d));
        float a = mix(.55, .97, smoothstep(0.0, 8.0, d));
        vec3 s = pow(texture(sat, vec2(vUv.x, 1.0 - vUv.y)).rgb, vec3(.85)) * satB;
        c = mix(c, s, satMix);
        float edge = 1.0 - smoothstep(0.0, foam, d); c = mix(c, vec3(.92,.98,.97), edge * .5);
        vec3 v = normalize(camP - vW); vec3 h = normalize(v + sun); float spec = pow(max(h.z, 0.0), 900.0) * .18;
        float fr = pow(1.0 - max(v.z, 0.0), 4.0) * .35; c = c + spec + fr * vec3(.75,.85,.92) * (1.0 - satMix * .6);
        float f = smoothstep(fogN, fogF, length(vW - camP)); o = vec4(mix(c, fogC, f), mix(a, 1.0, f)); }` }));
  wat.renderOrder = 2; scene.add(wat);
  scene.background = new T3.Color(D.bg || D.fog || '#cfe3ef');
  let disc = null;
  if (D.disc) { const [dx, dy] = geo(D.disc.lon, D.disc.lat); const r = D.disc.r_km * 1000 * UPM;
    disc = new T3.Mesh(new T3.CircleGeometry(r, 128), new T3.MeshBasicMaterial({ color: 0x8cc4ee, transparent: true, opacity: 0, depthWrite: false, side: T3.DoubleSide }));
    disc.position.set(dx, dy, 0.001); disc.renderOrder = 3; scene.add(disc); }
  const S = { lon: 0, lat: 0, dist: 60, az: 0, tilt: 0, wl: 0, satMix: 0 };
  const c0 = D.cam[0]; Object.assign(S, { lon: c0[1], lat: c0[2], dist: c0[3], az: c0[4], tilt: c0[5] });
  const W0 = D.water[0]; S.wl = W0[1]; S.satMix = W0[2] ?? 0;
  const tl = gsap.timeline({ paused: true });
  for (let i = 1; i < D.cam.length; i++) { const [t, lon, lat, dist, az, tilt, e] = D.cam[i], tp = D.cam[i - 1][0];
    tl.to(S, { lon, lat, dist, az, tilt, duration: t - tp, ease: e || 'sine.inOut' }, tp); }
  for (let i = 1; i < D.water.length; i++) { const [t, wl, sm, e] = D.water[i], tp = D.water[i - 1][0];
    tl.to(S, { wl, satMix: sm ?? 0, duration: t - tp, ease: e || 'power1.inOut' }, tp); }
  tl.set({}, {}, D.dur);
  function place() {
    const [x, y] = geo(S.lon, S.lat); const az = S.az * Math.PI / 180, tt = S.tilt * Math.PI / 180;
    cam.position.set(x - Math.sin(az) * Math.sin(tt) * S.dist, y - Math.cos(az) * Math.sin(tt) * S.dist, Math.cos(tt) * S.dist);
    cam.up.set(Math.sin(az), Math.cos(az), 0); cam.lookAt(x, y, 0); cam.updateMatrixWorld();
  }
  function draw(t) {
    tl.seek(t, false); place();
    U.camP.value.copy(cam.position); U.wl.value = S.wl; U.satMix.value = S.satMix;
    U.fogN.value = S.dist * (D.fogN || 1.6); U.fogF.value = S.dist * (D.fogF || 5.5);
    if (disc) { const [a, b] = D.disc.t; const k = t < a || t > b ? 0 : Math.min(1, (t - a) / .6, (b - t) / .6); disc.material.opacity = .42 * k; disc.visible = k > 0; }
    R.render(scene, cam);
  }
  const v3 = new T3.Vector3();
  function project(lon, lat) { const [lx, ly] = geo(lon, lat); v3.set(lx, ly, 0).project(cam);
    return [(v3.x * .5 + .5) * 1920, (-v3.y * .5 + .5) * 1080, v3.z < 1 && Math.abs(v3.x) < 1.4 && Math.abs(v3.y) < 1.4]; }
  function glName() { const g = R.getContext(); const e = g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER); }
  function dispose() { terr.geometry.dispose(); terr.material.dispose(); wat.geometry.dispose(); wat.material.dispose(); elevT.dispose(); satT.dispose(); R.dispose(); }
  return { draw, project, state: S, dur: D.dur, glName, dispose };
}
