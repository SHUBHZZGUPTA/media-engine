# template_base.html (Iberia one-take engine) + this video's world layers + scenes.js -> template.html
B = open('/home/claude/media-engine/bhugol-v2/example-iberia-25d/template_base.html').read()
a = B.index('// flags: pre-rendered'); b = B.index('/* ================= camera')
WORLD = r'''// 1666 territories (approximate, schematic) + routes
const TER = {};
TER.MUG = mk('path', { d: M.paths.MUG, fill: '#19A35B', 'fill-opacity': .26, stroke: 'none' }, svg, true);
TER.MUGo = mk('path', { d: M.paths.MUG, fill: 'none', stroke: '#EAFBEF', 'stroke-width': 3, 'vector-effect': 'non-scaling-stroke', 'stroke-linejoin': 'round', opacity: .9 }, svg, true);
TER.MAR = mk('path', { d: M.paths.MAR, fill: '#FF8A1F', 'fill-opacity': .8, stroke: '#FFF3DC', 'stroke-width': 3.5, 'vector-effect': 'non-scaling-stroke', 'stroke-linejoin': 'round' }, svg, true);
const RT = {};
const route = (k, col, w) => { const u = mk('path', { d: M.routes[k], fill: 'none', stroke: '#03101A', 'stroke-width': w + 7, 'vector-effect': 'non-scaling-stroke', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', pathLength: 1, 'stroke-dasharray': 1, 'stroke-dashoffset': 1, opacity: 0 }, svg, true);
  const p = mk('path', { d: M.routes[k], fill: 'none', stroke: col, 'stroke-width': w, 'vector-effect': 'non-scaling-stroke', 'stroke-linecap': 'round', 'stroke-linejoin': 'round', pathLength: 1, 'stroke-dasharray': 1, 'stroke-dashoffset': 1, opacity: 0 }, svg, true);
  u.OP = .85; p.OP = 1; RT[k] = [u, p]; };
route('army', '#FF3B30', 8); route('north', '#FFFFFF', 8); route('southx', '#FF3B30', 8); route('home', '#FFD23A', 13);
const P = PT;
'''
B = B[:a] + WORLD + B[b:]
B = B.replace("  extr.setAttribute('transform', `translate(0,${(9 / s.z).toFixed(2)})`); }", " }")
a = B.index('  // ===== cover at frame 0'); b = B.index('__SCENES__')
B = B[:a] + '__SCENES__' + B[b + len('__SCENES__'):]
CSS = '''.panel { position: absolute; left: 0; top: 0; opacity: 0; border-radius: 34px; background: rgba(246,240,225,.93); border: 5px solid #03101A; box-sizing: border-box; transform-origin: 50% 50%; }
.act { position: absolute; left: 0; top: 0; opacity: 0; transform-origin: 50% 100%; filter: drop-shadow(0 10px 7px rgba(0,0,0,.42)); }
.row { position: absolute; left: 0; top: 0; height: 64px; line-height: 64px; opacity: 0; border-radius: 16px; background: #FFC23A; border: 5px solid #03101A; box-sizing: border-box; text-align: center;
  font-family: 'BSD', sans-serif; font-weight: 900; font-size: 44px; letter-spacing: .1em; color: #03101A; transform-origin: 50% 50%; }
.rays { position: absolute; left: 0; top: 0; width: 1400px; height: 1400px; opacity: 0; border-radius: 50%; transform-origin: 50% 50%;
  background: repeating-conic-gradient(rgba(255,214,90,.75) 0deg 9deg, rgba(255,214,90,0) 9deg 18deg); -webkit-mask-image: radial-gradient(circle, #000 20%, transparent 68%); mask-image: radial-gradient(circle, #000 20%, transparent 68%); }
</style>'''
B = B.replace('</style>', CSS, 1).replace('<title>BHUGOL Nordic what-if</title>', '<title>BHUGOL Escape from Agra</title>')
B = B.replace('__SCENES__', open('scenes.js').read())
open('template.html', 'w').write(B); print('template', len(B))
