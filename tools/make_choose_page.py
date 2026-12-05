# Builds site/choose.html: the homepage plus the crest-click sequence, with four ways for the panels ("cards") to appear,
# switchable from a small panel at the bottom left (落合 2026-11-30: design four, let me choose; second round: "too cheap,
# dead, it just pops up — more technical craft, same four effects"). The homepage itself is untouched.
#
# What runs (desktop only; phones keep the homepage):
#   ink     a reaction-diffusion field on the GPU (Fisher-KPP: diffusion + logistic growth), advected by a slowly turning
#           curl-noise flow. It grows fast through what it can soak into (the beans; for scheme C the carving) and slowly over
#           bare paper, so the front fingers out like ink in wet paper. R = beans, G = panels (scheme C).
#   relief  each panel's height (site/cardfx.jpg G) gives normals, so light can move over the carving: shadows swing and
#           edges catch it, then everything settles exactly on the finished picture.
#   cards   scheme D draws each panel as a real card in WebGL: perspective, a flex as it turns, its own light and gloss,
#           and a soft shadow on the wall that follows its height and angle.
# Sequence: click the letters -> the crest gives under the click, the ink starts in the pile -> 0.9 s later the page glides
# down (2.9 s, eased at both ends) until the Apollo panel sits at the top -> the panels arrive one after another.
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
src = (S / 'index.html').read_text()
R = json.loads((S / 'cards/rects.json').read_text())
W, H, P = R['W'], R['H'], R['panels']
ORDER = ['apollo', 'dionysus', 'urn_goddess', 'athena']

# 落合 2026-12-01: phones get their own layout (tools/make_phone_assets.py): the same main relief and Apollo, then the two
# side-by-side panels stacked one per row, larger; every map has a phone copy (<name>_p). The page picks one layout as it
# loads (window.DM_L) and runs the desktop code on either.
def layout_of(rects_file, gold_file):
    RR = json.loads((S / 'cards' / rects_file).read_text()); HH, PP = RR['H'], RR['panels']
    px = lambda n: PP[n]['px']
    return {
        'RH': HH,
        'ath': px('athena')[1],                                                     # where the last station starts
        'rects': [[round(px(n)[0] / W, 6), round(1 - (px(n)[1] + px(n)[3]) / HH, 6), round((px(n)[0] + px(n)[2]) / W, 6), round(1 - px(n)[1] / HH, 6)] for n in ORDER],
        'srcs': [[round((PP[n]['fig'][0] + PP[n]['fig'][2] * 0.5) / W, 5), round(1 - (PP[n]['fig'][1] + PP[n]['fig'][3] * 0.42) / HH, 5)] for n in ORDER],
        'apolloTop': round(px('apollo')[1] / HH, 6),
        'mids': [0, 700, px('apollo')[1] + px('apollo')[3] / 2, px('dionysus')[1] + px('dionysus')[3] / 2, px('athena')[1] + px('athena')[3] / 2],
        'gold': json.loads((S / 'cards' / gold_file).read_text()),
    }
LAYOUTS = {'desk': layout_of('rects.json', 'gold.json'), 'phone': layout_of('rects_p.json', 'gold_p.json')}

def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:70], src.count(old))
    src = src.replace(old, new)

# ---------- page ----------
sub('<title>Duchesse Moka</title>', '''<title>Duchesse Moka · 卡牌出场四方案</title>
<script>if (!matchMedia('(prefers-reduced-motion: reduce)').matches) document.documentElement.classList.add('dm-opening');</script>''')
sub('background: var(--wall) url("base.jpg") center / cover no-repeat;', 'background: var(--wall) url("base_plain.jpg") center / cover no-repeat;')
# 落合 2026-12-05 (opening on a slow connection): the canvas stays hidden until its pictures are in, instead of showing
# black until the first of them arrives; if WebGL cannot start, the relief's picture is the page again, not the bare paper
sub("""  if (!window.THREE) return; // static background image stays as the fallback""",
    """  if (!window.THREE) { document.documentElement.classList.remove('dm-opening'); return; } // static background image stays as the fallback""")
sub("""  } catch (e) { return; }
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));""", """  } catch (e) { document.documentElement.classList.remove('dm-opening'); return; }
  canvas.style.visibility = 'hidden';   // shown once the pictures are in (see frame())
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));""")
sub('</style>', '''
.crest-hot { cursor: pointer !important; }
.chooser[hidden] { display: none; }
.replay { all: unset; position: fixed; left: 16px; bottom: 16px; z-index: 10; cursor: pointer; padding: 8px 14px; border-radius: 999px;
  background: rgba(36, 30, 24, 0.72); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); color: #efe6d8;
  font: 13px/1 -apple-system, "PingFang SC", system-ui, sans-serif; box-shadow: 0 4px 16px rgba(0,0,0,0.15); }
.replay:hover { background: rgba(36, 30, 24, 0.86); }
body.has-painter .replay { bottom: 64px; }
@media (max-width: 820px) { .replay { display: none; } }
.chooser { position: fixed; left: 16px; bottom: 16px; z-index: 10; display: flex; flex-direction: column; gap: 2px; align-items: stretch;
  padding: 6px; border-radius: 14px; background: rgba(36, 30, 24, 0.82); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  font: 13px/1 -apple-system, "PingFang SC", system-ui, sans-serif; color: #efe6d8; box-shadow: 0 6px 24px rgba(0,0,0,0.18); }
.chooser span { padding: 6px 10px 4px; opacity: 0.7; white-space: nowrap; font-size: 12px; }
.chooser button { all: unset; cursor: pointer; padding: 7px 10px; border-radius: 9px; white-space: nowrap; }
.chooser button:hover { background: rgba(255, 255, 255, 0.08); }
.chooser button[aria-pressed="true"] { background: #e9d6ae; color: #2a2018; }
.chooser .sep { height: 1px; background: rgba(255,255,255,0.18); margin: 3px 4px; }
.painter { position: fixed; right: 16px; bottom: 16px; z-index: 11; width: 236px; padding: 12px; border-radius: 14px;
  background: rgba(36, 30, 24, 0.86); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); color: #efe6d8;
  font: 13px/1.4 -apple-system, "PingFang SC", system-ui, sans-serif; box-shadow: 0 6px 24px rgba(0,0,0,0.2); display: grid; gap: 8px; }
.painter[hidden] { display: none; }
.painter b { font-weight: 600; }
.painter p { margin: 0; opacity: 0.7; font-size: 12px; }
.painter .row { display: flex; gap: 6px; }
.painter button { all: unset; cursor: pointer; flex: 1; text-align: center; padding: 6px 8px; border-radius: 8px; background: rgba(255,255,255,0.08); }
.painter button:hover { background: rgba(255,255,255,0.14); }
.painter button[aria-pressed="true"], .painter .primary { background: #e9d6ae; color: #2a2018; }
.painter button:disabled { opacity: 0.5; cursor: default; }
.painter label { display: flex; align-items: center; gap: 8px; }
.painter input[type=range] { flex: 1; accent-color: #e9d6ae; }
.painter #pStatus { font-size: 12px; opacity: 0.8; min-height: 1em; }
.pring { position: fixed; z-index: 12; pointer-events: none; border-radius: 50%; border: 1px solid rgba(201, 150, 60, 0.95); box-shadow: 0 0 0 1px rgba(255,255,255,0.6); }
.pring::before, .pring::after { content: ""; position: absolute; left: 50%; top: 50%; background: rgba(60, 40, 20, 0.85); }
.pring::before { width: 9px; height: 1px; transform: translate(-50%, -50%); }
.pring::after { width: 1px; height: 9px; transform: translate(-50%, -50%); }
.pring.erase { border-style: dashed; border-color: rgba(80, 60, 40, 0.9); }
body.painting .relief { cursor: none !important; }
.zoomer { position: fixed; inset: 0; z-index: 9; background: #ddd7d0; }
.zoomer[hidden] { display: none; }
.zoomer canvas { position: absolute; inset: 0; width: 100%; height: 100%; cursor: none; touch-action: none; }
.zoomer.pan canvas { cursor: grab; }
.painter .zrow[hidden] { display: none; }
@media (max-width: 820px) { .chooser, .painter { display: none; } }
</style>''')
sub('</main>', '''</main>
<button class="replay" id="replay" type="button">↺ 重新演示</button>
<nav class="chooser" aria-label="涂金色" hidden>
  <button id="pOpen" aria-pressed="false">涂金色</button>
</nav>
<div class="painter" id="painter" hidden>
  <b>涂金色</b>
  <p>在卡片上按住拖动。四张卡全部显示，涂到的地方直接变金。</p>
  <div class="row"><button data-tool="paint" aria-pressed="true">画</button><button data-tool="erase" aria-pressed="false">擦</button></div>
  <label>笔刷 <input type="range" id="pSize" min="0" max="100" value="55"> <span id="pSizeV"></span></label>
  <p>笔刷最小到 1 个像素；键盘 [ 和 ] 可以快速变小、变大。</p>
  <div class="row"><button id="pUndo">撤销</button><button id="pReset">恢复最初</button><button id="pClear">全部清空</button></div>
  <div class="row"><button id="zOpen" aria-pressed="false">放大编辑</button></div>
  <div class="row zrow" hidden><button id="zOut">缩小 −</button><button id="zIn">放大 +</button><button id="zFit">整页</button></div>
  <p class="zrow" hidden>双指捏合或按住 ⌘/Ctrl 滚轮缩放；滚轮或双指滑动移动画面；也可以按住空格拖动。</p>
  <div class="row"><button id="pSave" class="primary">保存</button><button id="pDone">收起</button></div>
  <span id="pStatus"></span>
</div>
<div class="pring" id="pRing" hidden></div>
<div class="zoomer" id="zoomer" hidden><canvas id="zCv"></canvas></div>''')

# ---------- phones: the same page on the phone layout ----------
sub("""    window.DM_MOBILE = mq.matches;""", """    window.DM_PHONE = mq.matches; window.DM_MOBILE = false;      // 落合 2026-12-01: phones run everything too, on their own layout
    window.DM_L = window.DM_PHONE ? @L_PHONE@ : @L_DESK@;
    window.DM_RH = window.DM_L.RH;
    window.DM_PF = n => window.DM_PHONE ? n.replace(/\\.(jpg|png)$/, '_p.$1') : n;""")
sub("""      t = setTimeout(() => { if (mq.matches !== window.DM_MOBILE) location.reload(); }, 400);""",
    """      t = setTimeout(() => { if (mq.matches !== window.DM_PHONE) location.reload(); }, 400);""")
sub("""  const ASPECT = MOBILE ? 1086 / 2353 : 1166 / 3050;""", """  const ASPECT = 1166 / window.DM_RH;""")
sub("""  const SFX = MOBILE ? '_m' : '';""", """  const SFX = window.DM_PHONE ? '_p' : '';""")
sub("""  const BOX = window.DM_MOBILE ? { cx: 50, cy: 29.749, w: 58.932, h: 19.040 } : { cx: 50, cy: 8.197, w: 36.021, h: 9.639 };""",
    """  const BOX = { cx: 50, cy: 250 / window.DM_RH * 100, w: 36.021, h: 294 / window.DM_RH * 100 };   // the crest, 420 x 294 at row 250 on either layout""")
sub("""@media (max-width: 820px) { .chooser, .painter { display: none; } }""", """@media (max-width: 820px) { .chooser, .painter { display: none; } }
/* phones: the whole page scrolls, at the full width, on the phone layout's pictures */
@media (max-width: 820px) {
  main { height: auto; min-height: 100svh; display: block; overflow: hidden; overflow: clip; }
  .relief { aspect-ratio: 1166 / @PHONE_H@; width: 100%; cursor: default; background-image: url("base_plain_p.jpg"); }
}
/* 落合 2026-12-05: until the opening has drawn its first frame, the bare paper (not the relief) is behind the crest. At
   first only the paper's own colour: its picture waits until the crest's pictures are in (dm-paper), so that the crest,
   which shows the page loading, comes first */
html.dm-opening .relief { background-image: none; background-color: #f3efeb; }
html.dm-opening.dm-paper .relief { background-image: url("base_blank.jpg"); }
@media (max-width: 820px) { html.dm-opening.dm-paper .relief { background-image: url("base_blank_p.jpg"); } }""")

# ---------- shared GLSL ----------
# ink simulation (one step); R = beans, G = panels.  cardfx: r = carving (figure or frame), g = height, b = figure
INK_FRAG = r'''
    precision highp float;
    varying vec2 vUv;
    uniform sampler2D uPrev, uMask, uFx;
    uniform vec2 uTexel;
    uniform float uAspect, uTime;
    uniform vec3 uSrcB;          // beans source: uv, on
    uniform vec3 uSrcC[4];       // panel sources: uv, on
    ${noise}
    vec2 curl(vec2 p) {
      float e = 0.02;
      float a = fbm(p + vec2(0.0, e)), b = fbm(p - vec2(0.0, e)), c = fbm(p + vec2(e, 0.0)), d = fbm(p - vec2(e, 0.0));
      return vec2(a - b, -(c - d)) / (2.0 * e);
    }
    void main() {
      vec2 ar = vec2(uAspect, 1.0);
      // a slow swirling flow carries the ink a little as it spreads
      vec2 v = curl(vUv * ar * 6.0 + vec2(uTime * 0.03, -uTime * 0.02));
      v = v / (1.0 + length(v)) * 0.45;                                   // texels per step
      vec2 p = vUv - v * uTexel;
      vec2 c = texture2D(uPrev, p).rg;
      vec2 n4 = texture2D(uPrev, p + vec2(uTexel.x, 0.0)).rg + texture2D(uPrev, p - vec2(uTexel.x, 0.0)).rg
              + texture2D(uPrev, p + vec2(0.0, uTexel.y)).rg + texture2D(uPrev, p - vec2(0.0, uTexel.y)).rg;
      vec2 d4 = texture2D(uPrev, p + uTexel).rg + texture2D(uPrev, p - uTexel).rg
              + texture2D(uPrev, p + vec2(uTexel.x, -uTexel.y)).rg + texture2D(uPrev, p - vec2(uTexel.x, -uTexel.y)).rg;
      vec2 lap = (4.0 * n4 + d4 - 20.0 * c) / 6.0;
      // the medium: how readily each spot takes the ink (fine grain, like paper fibres)
      float grain = 0.5 + 0.5 * fbm(vUv * ar * 70.0);
      float grain2 = 0.5 + 0.5 * fbm(vUv * ar * 18.0 + 3.0);
      float bean = smoothstep(0.2, 0.6, texture2D(uMask, vUv).g);
      vec3 fx = texture2D(uFx, vUv).rgb;
      float take = 0.2 + 1.6 * pow(grain * grain2, 1.6);                // uneven take-up: the front fingers out
      float rB = mix(0.035, 0.46, bean) * take;
      float rC = (0.04 + 0.2 * fx.r + 0.12 * fx.b) * take * 0.42;      // the panels' ink keeps its slower pace
      vec2 r = vec2(rB, rC);
      vec2 grow = r * (1.0 - c) * max(c, vec2(0.02) * step(vec2(0.006), c));   // logistic growth; never stalls in 8-bit
      vec2 cn = c + 0.12 * lap + grow;
      if (uSrcB.z > 0.0) cn.x = max(cn.x, smoothstep(0.022, 0.008, length((vUv - uSrcB.xy) * ar)));
      for (int i = 0; i < 4; i++) {
        vec3 s = uSrcC[i];
        if (s.z > 0.0) cn.y = max(cn.y, smoothstep(0.014, 0.005, length((vUv - s.xy) * ar)));
      }
      gl_FragColor = vec4(clamp(cn, 0.0, 1.0), 0.0, 1.0);
    }
'''

# the gold's motion (only its motion: how it looks is v9's): r = liquid, g = set, b = haze, a = heat.
# was: molten gold on the wall: r = liquid, g = set gold, b = haze, a = heat. Half the relief's resolution.
#   it is poured where the order map says the gold is arriving (mostly along the parts' upper edges), runs down the wall
#   inside the gilded parts only, pools at their lower edges, cools and sets (keeping its shape); leaving, it melts from where
#   the order map says, runs down and drips off the parts' lower edges. Hot, moving gold breathes a warm haze that drifts off
#   on a slow turbulent flow and fades, like smoke or ink in water.
GOLD_SIM = r"""
    precision highp float;
    varying vec2 vUv;
    uniform sampler2D uPrev, uMask, uPaint, uGold;
    uniform vec2 uLvl[5];
    uniform vec4 uRect[4];
    uniform float uProg[4];
    uniform float uGP[4];        // each panel's gold, spreading over a few seconds from when its figure starts to rise
    uniform vec2 uTexel;
    uniform float uTime, uAspect, uPaintH, uH, uAth;
    ${noise}
    float partAt(vec2 uv) {
      float row = (1.0 - uv.y) * uH;
      if (row < 1276.0) return smoothstep(0.3, 0.7, texture2D(uMask, uv).g);
      float p = texture2D(uPaint, vec2(uv.x, 1.0 - (row - 1276.0) / uPaintH)).a;
      for (int i = 0; i < 4; i++) {
        vec4 Rc = uRect[i];
        if (uv.x >= Rc.x && uv.x <= Rc.z && uv.y >= Rc.y && uv.y <= Rc.w) p *= smoothstep(0.12, 0.7, uProg[i]);
      }
      return p;
    }
    vec2 curl(vec2 p) {
      float e = 0.03;
      return vec2(fbm(p + vec2(0.0, e)) - fbm(p - vec2(0.0, e)), -(fbm(p + vec2(e, 0.0)) - fbm(p - vec2(e, 0.0)))) / (2.0 * e);
    }
    void main() {
      vec2 dx = vec2(uTexel.x, 0.0), dy = vec2(0.0, uTexel.y);
      vec4 c = texture2D(uPrev, vUv);
      vec4 cL = texture2D(uPrev, vUv - dx), cR = texture2D(uPrev, vUv + dx), cU = texture2D(uPrev, vUv + dy), cD = texture2D(uPrev, vUv - dy);
      float m = step(0.5, partAt(vUv));
      float mL = step(0.5, partAt(vUv - dx)), mR = step(0.5, partAt(vUv + dx)), mU = step(0.5, partAt(vUv + dy)), mD = step(0.5, partAt(vUv - dy));
      // liquid runs to lower ground: its own level on the set gold, and the wall's slope downwards
      const float G = 0.06;
      float ph = c.r + c.g;
      float pL = cL.r + cL.g, pR = cR.r + cR.g, pU = cU.r + cU.g + G, pD = cD.r + cD.g - G;
      const float k = 0.18;
      float oL = k * c.r * clamp((ph - pL) * 2.0, 0.0, 1.0) * mL, iL = k * cL.r * clamp((pL - ph) * 2.0, 0.0, 1.0) * mL;
      float oR = k * c.r * clamp((ph - pR) * 2.0, 0.0, 1.0) * mR, iR = k * cR.r * clamp((pR - ph) * 2.0, 0.0, 1.0) * mR;
      float oU = k * c.r * clamp((ph - pU) * 2.0, 0.0, 1.0) * mU, iU = k * cU.r * clamp((pU - ph) * 2.0, 0.0, 1.0) * mU;
      float oD = k * c.r * clamp((ph - pD) * 2.0, 0.0, 1.0) * mD, iD = k * cD.r * clamp((pD - ph) * 2.0, 0.0, 1.0) * mD;
      float stay = c.r - (oL + oR + oU + oD);
      float inflow = iL + iR + iU + iD;
      float h = (stay + inflow) * m;
      float heat = h > 1e-5 ? (c.a * stay + cL.a * iL + cR.a * iR + cU.a * iU + cD.a * iD) / max(stay + inflow, 1e-5) : 0.0;
      float sg = c.g * m;
      // a touch of surface tension: neighbours even out, so no checkerboard ripples
      float nn = 1.0 + mL + mR + mU + mD;
      h = mix(h, (h + cL.r * mL + cR.r * mR + cU.r * mU + cD.r * mD) / nn, 0.18 * m);
      sg = mix(sg, (sg + cL.g * mL + cR.g * mR + cU.g * mU + cD.g * mD) / nn, 0.06 * m);
      // which station, and is it filling or emptying
      float row = (1.0 - vUv.y) * uH;
      vec2 lv = row < 1276.0 ? uLvl[1] : row < 1796.0 ? uLvl[2] : row < uAth ? uLvl[3] : uLvl[4];
      vec3 gd = texture2D(uGold, vUv).rgb;
      float melt = 0.0;
      float gpx = 1.0;                                                 // on a panel: its own spread, over a few seconds
      for (int i = 0; i < 4; i++) {
        vec4 Rc = uRect[i];
        if (vUv.x >= Rc.x && vUv.x <= Rc.z && vUv.y >= Rc.y && vUv.y <= Rc.w) gpx = uGP[i];
      }
      // where the gold should be now (from the station's level and its order: arriving or leaving), whichever way the
      // reader scrolls: short of it, gold is poured (mostly along the upper edges, so it runs down); beyond it, the set gold
      // melts, runs down and drips off the lower edges
      float wob = 0.06 * fbm(vUv * vec2(uAspect, 1.0) * 34.0 + vec2(uTime * 0.05, -uTime * 0.04));   // never a straight front
      float want = lv.y > 0.5 ? smoothstep(0.0, 0.06, lv.x * 1.1 - 0.04 - gd.b - wob) : smoothstep(0.0, 0.06, lv.x * 1.1 - 0.04 - gd.g - wob);
      // a panel's gold never runs ahead of its own spread (from where it lands, out, over ~4.2 s), whichever stretch we are in
      if (row >= 1276.0) want = min(want, smoothstep(0.0, 0.06, gpx * 1.1 - 0.04 - gd.g - wob));
      float topEdge = m * (1.0 - mU);
      float room = max(0.34 - (h + sg), 0.0) / 0.34;
      float inj = want * m * (0.02 + 0.08 * topEdge) * room;
      heat = max(heat, min(inj * 60.0, 1.0) * step(1e-4, inj));
      h += inj;
      melt = (1.0 - want) * min(sg, 0.06);
      sg -= melt; h += melt * 0.85;
      heat = max(heat, (1.0 - want) * 0.8 * step(1e-4, h + sg));
      h -= h * (1.0 - want) * (0.3 * m * (1.0 - mD) + 0.04);
      heat *= 0.9935;                                                  // cooling
      float setting = h * 0.006 * (1.0 - heat);                        // cooled liquid sets where it is
      h -= setting; sg += setting;
      // the haze: carried on a slow turbulent flow, rising a little, spreading and fading
      vec2 v = curl(vUv * vec2(uAspect, 1.0) * 5.0 + vec2(uTime * 0.04, -uTime * 0.03));
      v = v / (1.0 + length(v)) * 0.7 + vec2(0.0, -0.25);
      vec2 q = vUv - v * uTexel;
      float hz = texture2D(uPrev, q).b * 0.5 + 0.125 * (texture2D(uPrev, q + dx).b + texture2D(uPrev, q - dx).b + texture2D(uPrev, q + dy).b + texture2D(uPrev, q - dy).b);
      hz = hz * 0.993 + heat * smoothstep(0.01, 0.15, h) * 0.05 + melt * 2.0;
      gl_FragColor = vec4(max(h, 0.0), max(sg, 0.0), clamp(hz, 0.0, 1.0), clamp(heat, 0.0, 1.0));
    }
"""

# the opening: where the pointer's light has passed (r, kept, a little more each pass, with the hover trail's breathing edge)
# and how far the carving there has risen (g: follows r over a second or two, like the panels' rise)
RUB_FRAG = r"""
    precision highp float;
    varying vec2 vUv;
    uniform sampler2D uPrev;
    uniform vec2 uCursor, uPrevCursor;
    uniform float uAspect, uBrush, uOn, uTime, uDt, uAll;
    ${noise}
    void main() {
      vec4 c = texture2D(uPrev, vUv);
      vec2 ar = vec2(uAspect, 1.0);
      vec2 flow = vec2(fbm(vUv * 6.0 + vec2(0.0, uTime * 0.15)), fbm(vUv * 6.0 + vec2(5.2, -uTime * 0.13)));
      vec2 p = (vUv + flow * uBrush * 0.35) * ar;
      vec2 a = uPrevCursor * ar, b = uCursor * ar, ab = b - a;
      float h = clamp(dot(p - a, ab) / max(dot(ab, ab), 1e-6), 0.0, 1.0);
      float d = length(p - (a + ab * h));
      float stamp = (1.0 - smoothstep(uBrush * 0.1, uBrush, d)) * uOn;
      float touched = clamp(c.r + stamp * 0.07, 0.0, 1.0);
      float goal = max(touched, uAll);
      float step0 = (goal - c.g) * (1.0 - exp(-uDt * 1.2));
      float risen = c.g + (goal > c.g ? max(step0, min(goal - c.g, 0.006)) : step0);
      gl_FragColor = vec4(touched, clamp(risen, 0.0, 1.0), 0.0, 1.0);
    }
"""

# the card for scheme D
CARD_VERT = r'''
    attribute vec3 position;
    attribute vec2 uv;
    uniform vec4 uRectPx;        // x0, y0 (from the top), w, h in relief pixels
    uniform vec2 uWH;            // relief size in pixels
    uniform float uAng, uLift, uBend, uF;
    varying vec2 vUv2;
    varying vec3 vN;
    void main() {
      vec2 sz = uRectPx.zw;
      vec3 P = vec3(position.x * sz.x, position.y * sz.y, 0.0);         // y up, centred on the card
      float x = position.x * 2.0;                                        // -1..1 across the turning axis
      P.z = uBend * sz.x * 0.05 * (1.0 - x * x);                         // the card flexes as it turns
      float dzdx = uBend * 0.05 * (-2.0 * x) * 2.0;
      vec3 N = normalize(vec3(-dzdx, 0.0, 1.0));
      float a = radians(uAng), ca = cos(a), sa = sin(a);
      P = vec3(P.x * ca + P.z * sa, P.y, -P.x * sa + P.z * ca);
      N = vec3(N.x * ca + N.z * sa, N.y, -N.x * sa + N.z * ca);
      P.z += uLift;
      float s = uF / (uF - P.z);
      vec2 c = uRectPx.xy + sz * 0.5;
      vec2 scr = vec2(c.x + P.x * s, c.y - P.y * s);                     // relief pixels, y down
      gl_Position = vec4(scr.x / uWH.x * 2.0 - 1.0, 1.0 - scr.y / uWH.y * 2.0, 0.0, 1.0);
      vUv2 = uv; vN = N;
    }
'''
CARD_FRAG = r'''
    precision highp float;
    varying vec2 vUv2;
    varying vec3 vN;
    uniform sampler2D uFront, uBack;
    uniform float uGloss;
    void main() {
      bool front = gl_FrontFacing;
      vec3 n = normalize(front ? vN : -vN);
      vec3 col = front ? texture2D(uFront, vUv2).rgb : texture2D(uBack, vec2(1.0 - vUv2.x, vUv2.y)).rgb;
      vec3 L = normalize(vec3(-0.45, 0.55, 0.7));
      float k0 = 0.8 + 0.28 * L.z;
      float diff = (0.8 + 0.28 * max(dot(n, L), 0.0)) / k0;
      vec3 Hh = normalize(L + vec3(0.0, 0.0, 1.0));
      float spec = pow(max(dot(n, Hh), 0.0), 70.0) * uGloss;            // a soft satin catch as it turns
      float face = abs(n.z);
      col = col * diff * mix(0.86, 1.0, face) + vec3(1.0, 0.96, 0.88) * spec * 0.22;
      gl_FragColor = vec4(col, 1.0);
    }
'''

# ---------- relief shader ----------
sub('''    uniform sampler2D uBase, uNormal, uMask, uTrail;''', '''    uniform sampler2D uBase, uNormal, uMask, uTrail, uPlain, uFrames, uFx, uInk;
    uniform vec4 uRect[4];       // panels in uv: x0, y0, x1, y1 (y up)
    uniform float uProg[4];      // 0 = not there yet, 1 = finished (the baked picture)
    uniform vec4 uCard[4];       // scheme D: angle, lift (px), on, -
    uniform vec4 uCardPx[4];     // scheme D: x0, y0 (from the top), w, h in relief pixels
    uniform float uMode, uInkOn, uGoldOn;
    uniform vec2 uInkLight, uTexB, uWH;
    uniform sampler2D uGold;     // r = gilded parts, g = the order they fill, b = the order they empty
    uniform vec2 uLvl[5];        // per station: how full (0..1), and whether it is filling (0) or emptying (1)
    uniform vec2 uExt[5];        // per station: the top and bottom row its gold spans
    uniform vec2 uGLv[5];        // per station: the gold as shown (eased in time, so it grows in like ink), and its direction
    uniform vec4 uGC1, uGC2;     // the gold's look, adjustable (spread from where it lands, height first, ragged edge, wash; edge light)
    uniform float uGPm[4];       // each panel's own spread, over a few seconds from when it reaches the middle of the screen
    uniform sampler2D uPaint;    // where 落合 has painted gold, below the main frame (alpha)
    uniform float uPaintH, uPaintMode, uPointerOn, uAth;
    uniform sampler2D uGoldSim;  // the gold's motion: r liquid, g set, b haze, a heat
    uniform float uSimOn;
    uniform vec2 uSimTexel;
    uniform sampler2D uBlank, uRub, uHeight;   // the opening: the blank sheet, where it has been rubbed, the relief's height
    uniform float uIntroOn, uIntroAll;
    uniform sampler2D uObjMap;   // the opening's objects: r knight, g chest, b goddess (soft); the rest is the frame and the arch
    uniform vec3 uObj[4];        // each object: where it was woken (uv) and seconds since (< 0: still asleep)''')

PANEL = r'''      vec3 base = texture2D(uBase, vUv).rgb;
      float introP = 1.0;
      vec3 introAdd = vec3(0.0);
      if (uIntroOn > 0.5) {
        // the opening: where the pointer's light has passed, the carving rises out of the blank sheet as the panels do
        // (highest parts first, a faint rim at the plaster line), lit by the pointer as it rises, then settles to its own light
        float row0 = (1.0 - vUv.y) * uWH.y;
        if (row0 < 1320.0) {
          // each object (the knight, the chest, the goddess, then the frame and the arch) rises exactly as the panels do:
          // the plaster's surface sinks and the carving comes up through it, highest parts first, a faint rim at the plaster
          // line, a slow light turning over it; starting where the pointer woke it and spreading over the whole object
          vec3 blank = texture2D(uBlank, vUv).rgb;
          if (row0 >= 1276.0) base = texture2D(uPlain, vUv).rgb;         // the Apollo panel's frame is not part of the opening
          vec3 om = texture2D(uObjMap, vUv).rgb;
          float bgw = clamp(1.0 - om.r - om.g - om.b, 0.0, 1.0);
          vec2 arI = vec2(uAspect, 1.0);
          float pk[4];
          for (int i = 0; i < 4; i++) {
            vec3 ob = uObj[i];
            pk[i] = ob.z < 0.0 ? 0.0 : clamp((ob.z - length((vUv - ob.xy) * arI) * 2.0) / 2.2, 0.0, 1.0);   // 落合 2026-12-01: quicker again
          }
          float pl = om.r * pk[0] + om.g * pk[1] + om.b * pk[2] + bgw * pk[3];
          introP = pl;
          float hI = texture2D(uHeight, vUv).r;
          float lvI = 1.0 - 1.22 * smoothstep(0.1, 0.85, pl);
          float wI = smoothstep(lvI - 0.04, lvI + 0.3, hI);
          float rimI = exp(-pow((hI - lvI - 0.02) / 0.03, 2.0)) * wI * (1.0 - smoothstep(0.85, 1.0, pl));
          vec3 litI = blank * pow(base / max(blank, vec3(0.04)), vec3(wI));
          vec3 nI = normalize(texture2D(uNormal, vUv).rgb * 2.0 - 1.0);
          vec3 LnI = normalize(vec3(0.55 - 1.0 * smoothstep(0.0, 1.0, pl), 0.6, 0.55));
          vec3 LfI = normalize(vec3(-0.5, 0.6, 0.65));
          litI *= 1.0 + 0.28 * (dot(nI, LnI) - dot(nI, LfI)) * (1.0 - smoothstep(0.55, 1.0, pl)) * wI;
          base = litI;
          introAdd = vec3(1.0, 0.92, 0.76) * rimI * 0.035;
        }
      }
      vec3 panelAdd = vec3(0.0);
      vec2 pxy = vec2(vUv.x, 1.0 - vUv.y) * uWH;                         // relief pixels, y down
      for (int i = 0; i < 4; i++) {
        vec4 Rc = uRect[i];
        if (vUv.x < Rc.x || vUv.x > Rc.z || vUv.y < Rc.y || vUv.y > Rc.w) continue;
        float p = uProg[i];
        if (uMode > 2.5) { base = texture2D(uPlain, vUv).rgb; continue; }   // D: the cards are drawn on top
        if (p >= 1.0) continue;
        vec3 plain = texture2D(uPlain, vUv).rgb;
        if (p <= 0.0) { if (uIntroOn < 0.5 || pxy.y >= 1320.0) base = plain; continue; }   // (the opening draws its own rows)
        vec3 S = base / max(plain, vec3(0.04));                          // the carving's light and shade, as a ratio to paper
        vec4 fx = texture2D(uFx, vUv);
        float carve = fx.r, figure = fx.b;
        float hx = texture2D(uFx, vUv + vec2(uTexB.x * 2.0, 0.0)).g - texture2D(uFx, vUv - vec2(uTexB.x * 2.0, 0.0)).g;
        float hy = texture2D(uFx, vUv + vec2(0.0, uTexB.y * 2.0)).g - texture2D(uFx, vUv - vec2(0.0, uTexB.y * 2.0)).g;
        vec3 nC = normalize(vec3(-hx * 7.0, -hy * 7.0, 1.0));
        vec3 Lfin = normalize(vec3(-0.5, 0.6, 0.65));                     // where the picture's own light comes from
        vec2 q = (vUv - Rc.xy) / (Rc.zw - Rc.xy);
        vec2 size = (Rc.zw - Rc.xy) * vec2(uAspect, 1.0);
        if (uMode < 0.5) {
          // A: a lamp travels low across the panel; the carving is found by its light, shadows swinging as it passes
          vec2 dir = normalize(vec2(size.x, -size.y * 0.5));
          float f = dot(q * size - vec2(0.0, size.y), dir) / dot(size, abs(dir));
          float b = mix(-0.45, 1.45, p);
          float rev = smoothstep(b + 0.16, b - 0.34, f + 0.03 * fbm(vUv * 24.0));
          float pool = exp(-pow((f - b) / 0.26, 2.0)) * (1.0 - smoothstep(0.82, 1.0, p));
          vec3 Lnow = normalize(vec3(dir * clamp((b + 0.2 - f) * 2.2, -1.5, 1.5), 0.32));
          float delta = dot(nC, Lnow) - dot(nC, Lfin);
          vec3 lit = plain * pow(S, vec3(rev));
          lit *= 1.0 + 0.45 * delta * pool * carve * rev;
          vec3 Hh = normalize(Lnow + vec3(0.0, 0.0, 1.0));
          float spec = pow(max(dot(nC, Hh), 0.0), 36.0) * pool * carve * rev;
          base = lit;
          vec2 inR = min(q, 1.0 - q) * size;                               // the lamp's spill fades out before the panel's edge
          float feather = smoothstep(0.0, 0.05, min(inR.x, inR.y));
          panelAdd += vec3(1.0, 0.9, 0.74) * (pool * (0.012 + 0.03 * carve) * feather + spec * 0.2);
        } else if (uMode < 1.5) {
          // B: the frame rises out of the paper first, its ridges before its hollows; then the figure follows,
          //    highest parts first, like a cast coming up out of plaster. A slow light turns over both as they rise.
          float frameOnly = clamp(carve - figure, 0.0, 1.0);
          float onFrame = clamp(frameOnly * 3.0, 0.0, 1.0);
          float hn = clamp(fx.g / 0.45, 0.0, 1.0);                        // the moulding's height, 0..1
          float lvF = 1.1 - 1.4 * smoothstep(0.0, 0.5, p);               // the plaster's surface over the frame, sinking
          float wf = smoothstep(lvF - 0.04, lvF + 0.4, hn);
          float lv = 1.0 - 1.22 * smoothstep(0.1, 0.85, p);              // and over the figure, close behind
          float wg = smoothstep(lv - 0.04, lv + 0.3, fx.g);
          float w = mix(wg, wf, onFrame);
          float fade = 1.0 - smoothstep(0.85, 1.0, p);
          float rim = (exp(-pow((fx.g - lv - 0.02) / 0.03, 2.0)) * figure * wg
                     + exp(-pow((hn - lvF - 0.03) / 0.06, 2.0)) * onFrame * wf) * fade;
          vec3 lit = plain * pow(S, vec3(w));
          float sway = 1.0 - smoothstep(0.55, 1.0, p);
          vec3 Lnow = normalize(vec3(0.55 - 1.0 * smoothstep(0.0, 1.0, p), 0.6, 0.55));
          lit *= 1.0 + 0.28 * (dot(nC, Lnow) - dot(nC, Lfin)) * sway * carve * w;
          base = lit;
          panelAdd += vec3(1.0, 0.92, 0.76) * rim * 0.035;
        } else {
          // C: ink soaks through the carving from the middle of the figure, out along the folds, across to the frame
          float ink = texture2D(uInk, vUv).g + 0.06 * fbm(vUv * vec2(uAspect, 1.0) * 90.0);
          float rev = max(smoothstep(0.32, 0.82, ink), smoothstep(0.9, 1.0, p));
          float wet = smoothstep(0.03, 0.3, ink) * (1.0 - smoothstep(0.45, 0.9, ink)) * (1.0 - smoothstep(0.85, 1.0, p));
          float edge = smoothstep(0.22, 0.36, ink) * (1.0 - smoothstep(0.36, 0.55, ink));
          vec3 lit = plain * pow(S, vec3(rev));
          lit *= mix(vec3(1.0), vec3(0.84, 0.78, 0.7), wet * 0.6 * carve);    // damp only where the carving is
          lit *= 1.0 - edge * 0.07 * carve;                               // pigment gathers at the edge, as ink does
          base = lit;
        }
      }
'''
sub('''      vec3 base = texture2D(uBase, vUv).rgb;
''', PANEL)

sub('''      float reveal = max(trail, rip) * maskV;''', '''      float reveal = max(trail, rip) * maskV * (1.0 - bean) * introP;   // the pointer no longer gilds the beans; in the opening, the hover light on what has risen
      // the gold that follows the reader down the page; below the main frame it goes where 落合 paints it
      float goldOn = 0.0, goldFront = 0.0, lowerG = 0.0, wetLiq = 0.0;
      vec2 wetTilt = vec2(0.0);
      if (uGoldOn > 0.0) {
        float row = (1.0 - vUv.y) * uWH.y;
        vec2 lv = row < 1276.0 ? uGLv[1] : row < 1796.0 ? uGLv[2] : row < uAth ? uGLv[3] : uGLv[4];
        vec2 ext = row < 1276.0 ? uExt[1] : row < 1796.0 ? uExt[2] : row < uAth ? uExt[3] : uExt[4];   // top and bottom row of its gold
        lowerG = step(1276.0, row);
        float part = bean;
        if (lowerG > 0.5) part = texture2D(uPaint, vec2(vUv.x, 1.0 - (row - 1276.0) / uPaintH)).a;
        vec3 gd = texture2D(uGold, vUv).rgb;                               // g: the order it spreads in from where it lands; b: out
        float yn = clamp((row - ext.x) / max(ext.y - ext.x, 1.0), 0.0, 1.0);
        float o = lv.y > 0.5 ? gd.b : gd.g;
        float e = lv.x * 1.1 - 0.04 - o;
        float risen = 1.0;                                                  // a panel's gold only once its figure is there
        for (int i = 0; i < 4; i++) {
          vec4 Rc = uRect[i];
          if (vUv.x >= Rc.x && vUv.x <= Rc.z && vUv.y >= Rc.y && vUv.y <= Rc.w) risen = smoothstep(0.12, 0.7, uProg[i]);
        }
        part *= mix(risen, 1.0, uPaintMode);
        // 落合 2026-12-01: the gold grows in the way the relief rises, like ink: it spreads out from where it lands, and at
        // each place the raised parts take it first, faint at first and deepening, then the lower ground, its growing edge
        // catching the light; it leaves the same way back
        float P = lv.x;
        if (lowerG > 0.5 && lv.y < 0.5) {
          for (int i = 0; i < 4; i++) {
            vec4 Rc = uRect[i];
            if (vUv.x >= Rc.x && vUv.x <= Rc.z && vUv.y >= Rc.y && vUv.y <= Rc.w) P = min(P, uGPm[i]);
          }
        }
        float nz = fbm(vUv * ar * 38.0 + vec2(uTime * 0.025, -uTime * 0.02)) - 0.5;   // ink never spreads in a straight line
        float oi = clamp(o + uGC1.z * nz, 0.0, 1.0);
        float pl = clamp((P - uGC1.x * oi) / max(1.0 - uGC1.x, 0.05), 0.0, 1.0);
        float hg = lowerG > 0.5 ? (texture2D(uFx, vUv).g - 0.1) / 0.66 : texture2D(uHeight, vUv).r / 0.55;
        hg = clamp(hg * uGC1.y + (1.0 - uGC1.y) * (0.5 + nz * 1.4), 0.0, 1.0);
        float lvG = 1.0 - 1.22 * smoothstep(0.1, 0.85, pl);
        float wG = max(smoothstep(lvG - 0.04, lvG + 0.3, hg), smoothstep(0.9, 1.0, pl));
        float bleed = smoothstep(0.0, 0.4, pl + 0.06 * nz) * (1.0 - smoothstep(0.55, 1.0, pl));   // ahead of it, a faint wash
        goldOn = max(wG, bleed * uGC1.w * (0.6 + 0.4 * hg)) * part;
        goldFront = wG * (1.0 - wG) * uGC2.x * part;
        float painting = uPaintMode * lowerG;                               // while painting: everything painted shows
        goldOn = mix(goldOn, part, painting); goldFront *= 1.0 - painting;
        if (lowerG > 0.5) bean = part;                                      // the figures' gold takes the beans' palette
        reveal = max(reveal, max(goldOn, goldFront * (lowerG > 0.5 ? 0.45 : 0.75)));
      }''')
sub('''      n = normalize(vec3(n.xy * uBump, n.z));''', '''      n = normalize(vec3(n.xy * uBump, n.z));
      if (lowerG > 0.5) {                                                  // the panels' carving: normals from its height
        float hx = texture2D(uFx, vUv + vec2(uTexB.x * 2.0, 0.0)).g - texture2D(uFx, vUv - vec2(uTexB.x * 2.0, 0.0)).g;
        float hy = texture2D(uFx, vUv + vec2(0.0, uTexB.y * 2.0)).g - texture2D(uFx, vUv - vec2(0.0, uTexB.y * 2.0)).g;
        n = normalize(vec3(-hx * 9.0, -hy * 9.0, 1.0));
      }
      n = normalize(n - vec3(wetTilt, 0.0) * wetLiq);                     // a running film swells over the carving''')
sub('''      vec2 toLight = (uCursor - vUv) * ar;''', '''      // gold keeps its own light, from above left, drifting a little so it never looks printed
      vec2 own = vUv + vec2(-0.09, 0.12) + 0.025 * vec2(sin(uTime * 0.5), cos(uTime * 0.37));
      // ... and near the pointer the pointer is the lamp, as over the carving above
      float nearP = uPointerOn * (1.0 - smoothstep(0.1, 0.5, length((uCursor - vUv) * ar)));
      vec2 lightAt = mix(uCursor, mix(own, uCursor, nearP), max(goldOn, goldFront) * (1.0 - trail * maskV * (1.0 - bean)));
      vec2 toLight = (lightAt - vUv) * ar;''')
sub('''                 + cHigh * front * 0.22 * maskV;                 // the wave front catches a bright edge''', '''                 + cHigh * front * 0.22 * maskV                  // the wave front catches a bright edge
                 - ramp * 0.4 * goldFront;                        // running gold: a shade deeper, wet''')
sub('''      vec3 col = mix(base, lit, reveal);''', '''      vec3 col = mix(base, lit, reveal) + panelAdd + introAdd;
      if (uGoldOn > 0.0 && uSimOn > 0.5) {                                // a faint warm haze off running gold, drifting like smoke
        float hz = texture2D(uGoldSim, vUv).b * (0.5 + 0.9 * (0.5 + 0.5 * fbm(vUv * ar * 24.0 + vec2(uTime * 0.03, -uTime * 0.06))));
        col = mix(col, col * vec3(1.02, 0.94, 0.8) + vec3(0.02, 0.01, 0.0), clamp(hz, 0.0, 1.0) * 0.4 * (1.0 - reveal));
      }
      // scheme D: each lifted card's soft shadow on the wall
      for (int i = 0; i < 4; i++) {
        vec4 cd = uCard[i];
        if (cd.z < 0.5 || cd.y < 0.5) continue;
        vec4 r = uCardPx[i];
        float wq = max(abs(cos(radians(cd.x))), 0.05);
        vec2 hsz = r.zw * 0.5 * vec2(wq, 1.0) - 6.0;
        vec2 cc = r.xy + r.zw * 0.5 + vec2(cd.y * 0.16, cd.y * 0.32);
        float blur = 6.0 + cd.y * 0.42;
        vec2 dq = abs(pxy - cc) - hsz;
        float sd = length(max(dq, 0.0)) + min(max(dq.x, dq.y), 0.0);
        float sh = 1.0 - smoothstep(-blur, blur, sd);
        col *= 1.0 - sh * 0.2 * clamp(cd.y / 70.0, 0.0, 1.0);
      }''')

# ---------- relief script ----------
rects_uv = [[P[n]['px'][0] / W, 1 - (P[n]['px'][1] + P[n]['px'][3]) / H, (P[n]['px'][0] + P[n]['px'][2]) / W, 1 - P[n]['px'][1] / H] for n in ORDER]
srcs = []
for n in ORDER:
    fx_, fy_, fw, fh = P[n]['fig']
    srcs.append([(fx_ + fw * 0.5) / W, 1 - (fy_ + fh * 0.42) / H])
sub('''  const tBase = tex('base' + SFX + '.jpg'), tNormal = tex('normal' + SFX + '.jpg'), tMask = tex('mask' + SFX + '.jpg');''',
    '''  const tBase = tex('base' + SFX + '.jpg'), tNormal = tex('normal' + SFX + '.jpg'), tMask = tex('mask' + SFX + '.jpg');
  const PF = window.DM_PF;
  const tPlain = MOBILE ? tBase : tex(PF('base_plain.jpg')), tFrames = MOBILE ? tBase : tex(PF('base_frames.jpg')), tFx = MOBILE ? tBase : tex(PF('cardfx.jpg')), tGold = MOBILE ? tBase : tex(PF('gold.png')), tBlank = MOBILE ? tBase : tex(PF('base_blank.jpg')), tHeight = MOBILE ? tBase : tex(PF('height.jpg')), tObj = MOBILE ? tBase : tex(PF('opening_objects.png'));
  // the gold painting below the main frame: a canvas the page paints into, shown through a texture
  const PAINT_Y0 = 1276, PAINT_W = @W@, PAINT_H = @H@ - 1276;
  const paintCv = document.createElement('canvas'); paintCv.width = PAINT_W; paintCv.height = PAINT_H;
  const pctx = paintCv.getContext('2d', { willReadFrequently: true });
  const tPaint = new THREE.CanvasTexture(paintCv); tPaint.minFilter = THREE.LinearFilter; tPaint.generateMipmaps = false;
  // the opening: a quarter-size grid of where the pointer's light has passed (the top 1320 rows), to know when it is done
  const RUB_W = Math.round(@W@ / 4), RUB_H = 330;
  const rubGrid = new Uint8Array(RUB_W * RUB_H);''')
sub('''    if (loaded < 3) return;''', '''    if (loaded < (MOBILE ? 3 : 10)) return;''')
sub('''  let rtB = new THREE.WebGLRenderTarget(TW, TH, rtOpts);''', '''  let rtB = new THREE.WebGLRenderTarget(TW, TH, rtOpts);
  // the ink field: half-float where the GPU can draw into it (smooth washes), bytes otherwise (the growth never stalls)
  const gl2 = renderer.capabilities.isWebGL2;
  const halfOK = gl2 ? !!(renderer.extensions.get('EXT_color_buffer_float') || renderer.extensions.get('EXT_color_buffer_half_float'))
                     : !!(renderer.extensions.get('OES_texture_half_float') && renderer.extensions.get('EXT_color_buffer_half_float'));
  const IW = 360, IH = Math.round(360 / ASPECT);
  const inkOpts = { ...rtOpts, type: halfOK ? THREE.HalfFloatType : THREE.UnsignedByteType };
  let inkA = new THREE.WebGLRenderTarget(IW, IH, inkOpts), inkB = new THREE.WebGLRenderTarget(IW, IH, inkOpts);
  // the molten gold needs fine values (thin films, slow cooling): half-float only; without it the old gold stays
  const SW = Math.round(@W@ / 2), SH = Math.round(@H@ / 2);
  const simOpts = { ...rtOpts, type: THREE.HalfFloatType, format: THREE.RGBAFormat };
  let simA = halfOK && !MOBILE ? new THREE.WebGLRenderTarget(SW, SH, simOpts) : null, simB = simA ? new THREE.WebGLRenderTarget(SW, SH, simOpts) : null;
  const rubOpts = { ...rtOpts, type: halfOK ? THREE.HalfFloatType : THREE.UnsignedByteType };
  let rubA = new THREE.WebGLRenderTarget(TW, TH, rubOpts), rubB = new THREE.WebGLRenderTarget(TW, TH, rubOpts);''')
sub('''  const trailScene = new THREE.Scene(); trailScene.add(new THREE.Mesh(quad, trailMat));''', '''  const trailScene = new THREE.Scene(); trailScene.add(new THREE.Mesh(quad, trailMat));
  const inkMat = new THREE.ShaderMaterial({
    vertexShader: vert, fragmentShader: `''' + INK_FRAG + '''`,
    uniforms: {
      uPrev: { value: inkB.texture }, uMask: { value: tMask }, uFx: { value: tFx },
      uTexel: { value: new THREE.Vector2(1 / IW, 1 / IH) }, uAspect: { value: ASPECT }, uTime: { value: 0 },
      uSrcB: { value: new THREE.Vector3(0, 0, 0) }, uSrcC: { value: [0, 1, 2, 3].map(() => new THREE.Vector3(0, 0, 0)) },
    },
  });
  const inkScene = new THREE.Scene(); inkScene.add(new THREE.Mesh(quad, inkMat));
  const simMat = new THREE.ShaderMaterial({
    vertexShader: vert, fragmentShader: `''' + GOLD_SIM + '''`,
    uniforms: {
      uPrev: { value: simB ? simB.texture : null }, uMask: { value: tMask }, uPaint: { value: tPaint }, uGold: { value: tGold },
      uLvl: { value: [] }, uRect: { value: [] }, uProg: { value: [0, 0, 0, 0] }, uGP: { value: [0, 0, 0, 0] },
      uTexel: { value: new THREE.Vector2(1 / SW, 1 / SH) }, uTime: { value: 0 }, uAspect: { value: ASPECT }, uPaintH: { value: @H@ - 1276 }, uH: { value: @H@ }, uAth: { value: window.DM_L.ath },
    },
  });
  const simScene = new THREE.Scene(); simScene.add(new THREE.Mesh(quad, simMat));
  const rubMat = new THREE.ShaderMaterial({
    vertexShader: vert, fragmentShader: `''' + RUB_FRAG + '''`,
    uniforms: {
      uPrev: { value: rubB.texture }, uCursor: { value: new THREE.Vector2(-1, -1) }, uPrevCursor: { value: new THREE.Vector2(-1, -1) },
      uAspect: { value: ASPECT }, uBrush: { value: 0.055 }, uOn: { value: 0 }, uTime: { value: 0 }, uDt: { value: 0.016 }, uAll: { value: 0 },
    },
  });
  const rubScene = new THREE.Scene(); rubScene.add(new THREE.Mesh(quad, rubMat));
  function clearInk() {
    const cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
    renderer.setClearColor(0x000000, 1);
    [inkA, inkB].forEach(rt => { renderer.setRenderTarget(rt); renderer.clear(); });
    renderer.setRenderTarget(null); renderer.setClearColor(cc, ca);
  }''')
sub('''      uBeanDeep: { value: new THREE.Color() }, uBeanMid: { value: new THREE.Color() }, uBeanHigh: { value: new THREE.Color() }, uBeanMetal: { value: 0.85 }, uBeanGold: { value: 0.62 },
    },''', f'''      uBeanDeep: {{ value: new THREE.Color() }}, uBeanMid: {{ value: new THREE.Color() }}, uBeanHigh: {{ value: new THREE.Color() }}, uBeanMetal: {{ value: 0.85 }}, uBeanGold: {{ value: 0.62 }},
      uPlain: {{ value: tPlain }}, uFrames: {{ value: tFrames }}, uFx: {{ value: tFx }}, uInk: {{ value: inkB.texture }},
      uRect: {{ value: window.DM_L.rects.map(r => new THREE.Vector4(...r)) }}, uAth: {{ value: window.DM_L.ath }},
      uProg: {{ value: MOBILE ? [1, 1, 1, 1] : [0, 0, 0, 0] }},
      uCard: {{ value: [0, 1, 2, 3].map(() => new THREE.Vector4(180, 0, 0, 0)) }},
      uCardPx: {{ value: {json.dumps([P[n]['px'] for n in ORDER])}.map(r => new THREE.Vector4(...r)) }},
      uMode: {{ value: 0 }}, uInkOn: {{ value: 0 }}, uGoldOn: {{ value: MOBILE ? 0 : 1 }}, uGold: {{ value: tGold }},
      uLvl: {{ value: [0, 1, 2, 3, 4].map(() => new THREE.Vector2(0, 0)) }},
      uGLv: {{ value: [0, 1, 2, 3, 4].map(() => new THREE.Vector2(0, 0)) }}, uGPm: {{ value: [0, 0, 0, 0] }},
      uGC1: {{ value: new THREE.Vector4(0.5, 0.8, 0.36, 0.28) }}, uGC2: {{ value: new THREE.Vector4(2.2, 0, 0, 0) }},
      uExt: {{ value: [[0, 1], [699, 1185], [1276, 1796], [1796, window.DM_L.ath], [window.DM_L.ath, window.DM_RH]].map(e => new THREE.Vector2(...e)) }},
      uPaint: {{ value: tPaint }}, uPaintH: {{ value: window.DM_RH - 1276 }}, uPaintMode: {{ value: 0 }}, uPointerOn: {{ value: 0 }},
      uBlank: {{ value: tBlank }}, uRub: {{ value: rubB.texture }}, uHeight: {{ value: tHeight }}, uIntroOn: {{ value: 0 }}, uIntroAll: {{ value: 0 }},
      uObjMap: {{ value: tObj }}, uObj: {{ value: [0, 1, 2, 3].map(() => new THREE.Vector3(0, 0, -1)) }},
      uGoldSim: {{ value: null }}, uSimOn: {{ value: 0 }}, uSimTexel: {{ value: new THREE.Vector2(1 / Math.round({W} / 2), 1 / Math.round(window.DM_RH / 2)) }},
      uInkLight: {{ value: new THREE.Vector2({560 / W:.4f}, 1 - 520 / window.DM_RH) }},
      uTexB: {{ value: new THREE.Vector2(1 / {W}, 1 / window.DM_RH) }}, uWH: {{ value: new THREE.Vector2({W}, window.DM_RH) }},
    }},''')

SEQ = r'''
  // ---------- the cards of scheme D: real cards, drawn after the relief ----------
  const cardScene = new THREE.Scene();
  const cardGeo = new THREE.PlaneGeometry(1, 1, 40, 4);
  let cardsLoaded = 0;
  const cards = @NAMES@.map((n, i) => {
    const t = name => { const x = loader.load('cards/' + n + '_' + name + '.jpg', () => { cardsLoaded++; dirty = true; }); x.minFilter = THREE.LinearFilter; x.generateMipmaps = false; return x; };
    const m = new THREE.RawShaderMaterial({
      vertexShader: 'precision highp float;\n' + `@CARD_VERT@`, fragmentShader: `@CARD_FRAG@`,
      side: THREE.DoubleSide, depthTest: false, depthWrite: false,
      uniforms: {
        uFront: { value: t('front') }, uBack: { value: t('back') },
        uRectPx: { value: mainMat.uniforms.uCardPx.value[i] }, uWH: { value: new THREE.Vector2(@W@, @H@) },
        uAng: { value: 180 }, uLift: { value: 0 }, uBend: { value: 0 }, uF: { value: 2600 }, uGloss: { value: 0 },
      },
    });
    const mesh = new THREE.Mesh(cardGeo, m); mesh.frustumCulled = false; mesh.visible = false; cardScene.add(mesh);
    return mesh;
  });
  const cardCam = new THREE.Camera();

  // ---------- the crest-click sequence (desktop) ----------
  const SEQ = { goldStart: [-1, -1, -1, -1], mode: 1, t0: -1, start: [-1, -1, -1, -1], prog: [0, 0, 0, 0], inkUntil: -1 };
  const GLD = [0, 1, 2, 3, 4].map(() => [0, 0]);                     // the gold as shown per station: level, direction
  const DUR = [2.9, 3.2, 4.4, 2.1];                                  // seconds per panel, per scheme
  const PANEL_TOP = @APOLLO_TOP@;                                    // the Apollo panel's top, as a share of the relief's height
  const SRC = @SRCS@;                                                // scheme C: where the ink starts in each panel
  let scrollAnim = null, inkAcc = 0;
  // the glide: moving at once (a 0.1 s pick-up, no wait), then an even pace, slowing only over the last stretch
  const GLIDE = (() => {
    const N = 400, v = [], c = [0];
    for (let i = 0; i <= N; i++) { const x = i / N, up = Math.min(x / 0.04, 1), dn = x < 0.55 ? 1 : Math.pow(Math.cos((x - 0.55) / 0.45 * Math.PI / 2), 1.6); v.push(up * up * (3 - 2 * up) * dn); }
    for (let i = 1; i <= N; i++) c.push(c[i - 1] + (v[i - 1] + v[i]) / 2);
    return c.map(x => x / c[N]);
  })();
  const glide = k => { const f = k * (GLIDE.length - 1), i = Math.floor(f); return i >= GLIDE.length - 1 ? 1 : GLIDE[i] + (GLIDE[i + 1] - GLIDE[i]) * (f - i); };
  const easeIO = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const clamp01 = x => Math.min(Math.max(x, 0), 1);
  function setMode(m) { SEQ.mode = m; mainMat.uniforms.uMode.value = m; reset(); }
  function reset() {
    SEQ.t0 = -1; SEQ.start = [-1, -1, -1, -1]; SEQ.prog = [0, 0, 0, 0]; SEQ.inkUntil = -1; SEQ.goldStart = [-1, -1, -1, -1];
    GLD.forEach(g => { g[0] = 0; g[1] = 0; });
    mainMat.uniforms.uInkOn.value = 0; inkMat.uniforms.uSrcB.value.z = 0; inkMat.uniforms.uSrcC.value.forEach(v => v.z = 0);
    clearInk();
    scrollAnim = null;
    window.scrollTo(0, 0);
    dirty = true;
  }
  function begin() {
    if (MOBILE || SEQ.t0 >= 0) return;
    SEQ.t0 = clockT;
    const r = host.getBoundingClientRect();
    const target = scrollY + r.top + r.height * PANEL_TOP - 14;
    scrollAnim = { from: scrollY, to: Math.min(target, document.documentElement.scrollHeight - innerHeight), at: clockT, dur: reduceMotion ? 0.01 : 2.5 };
    dirty = true;
  }
  addEventListener('wheel', () => { scrollAnim = null; }, { passive: true });
  addEventListener('touchstart', () => { scrollAnim = null; }, { passive: true });
  function cardPose(p) {
    // lift off the wall, turn over with a flex, settle back with a breath of overshoot
    const f = easeIO(clamp01((p - 0.12) / 0.7));
    const up = Math.sin(Math.PI * clamp01(p / 0.92));
    const settle = p > 0.92 ? Math.sin(Math.PI * (p - 0.92) / 0.08) * -3 : 0;
    return { ang: 180 * (1 - f), lift: 85 * Math.pow(up, 0.8) + settle, bend: Math.sin(Math.PI * f) * 0.85, gloss: Math.sin(Math.PI * f) };
  }
  function stepSeq(dt) {
    let busy = false;
    const t = clockT, U = mainMat.uniforms;
    if (SEQ.t0 >= 0) {
      [1.75, 2.15, 2.4].forEach((d, i) => { if (SEQ.start[i] < 0 && t - SEQ.t0 >= d) SEQ.start[i] = t; });
    }
    if (scrollAnim) {
      const a = scrollAnim, k = clamp01((t - a.at) / a.dur);
      if (t >= a.at) window.scrollTo(0, a.from + (a.to - a.from) * glide(k));
      if (k >= 1) scrollAnim = null;
      busy = true;
    }
    // panels scrolled to by hand arrive too
    const r = host.getBoundingClientRect();
    for (let i = 0; i < 4; i++) {
      if (SEQ.start[i] >= 0) continue;
      const top = r.top + r.height * (1 - U.uRect.value[i].w);
      const atEnd = scrollY >= document.documentElement.scrollHeight - innerHeight - 40;
      const opened = !window.DM_PHONE || INTRO.stage === 'done' || (INTRO.stage !== 'waiting' && scrollY > 40);   // phones: they are on the first screen
      if (opened && (top < innerHeight * 0.72 || (window.DM_PHONE && atEnd)) && (SEQ.t0 < 0 || t - SEQ.t0 > 2.5)) SEQ.start[i] = t;
    }
    for (let i = 0; i < 4; i++) {
      const s = SEQ.start[i];
      const p = s < 0 ? 0 : reduceMotion ? 1 : Math.min((t - s) / DUR[SEQ.mode], 1);
      if (p !== SEQ.prog[i]) busy = true;
      SEQ.prog[i] = p;
      U.uProg.value[i] = p;
      // scheme C: ink drops into the figure as the panel starts
      inkMat.uniforms.uSrcC.value[i].set(SRC[i][0], SRC[i][1], SEQ.mode === 2 && s >= 0 && t - s < 0.6 ? 1 : 0);
      if (SEQ.mode === 2 && s >= 0 && p < 1) SEQ.inkUntil = Math.max(SEQ.inkUntil, t + 0.5);
      // scheme D: the card's pose
      const c = cards[i], pose = cardPose(p);
      c.visible = SEQ.mode === 3 && cardsLoaded >= 8;
      const cu = c.material.uniforms;
      cu.uAng.value = pose.ang; cu.uLift.value = pose.lift; cu.uBend.value = pose.bend; cu.uGloss.value = pose.gloss;
      U.uCard.value[i].set(pose.ang, Math.max(pose.lift, 0), SEQ.mode === 3 ? 1 : 0, 0);
    }
    // the ink field
    if (t < SEQ.inkUntil) {
      inkAcc += dt * 280;                                             // a fixed 280 steps a second, whatever the frame rate
      const n = Math.min(Math.floor(inkAcc), 10); inkAcc -= n; if (inkAcc > 2) inkAcc = 0;
      inkMat.uniforms.uTime.value = t;
      for (let k = 0; k < n; k++) {
        inkMat.uniforms.uPrev.value = inkB.texture;
        renderer.setRenderTarget(inkA); renderer.render(inkScene, camera);
        [inkA, inkB] = [inkB, inkA];
      }
      U.uInk.value = inkB.texture;
      busy = true;
    }
    if (busy) dirty = true;
    return busy;
  }
  // ---------- the opening (落合): only the crest, in the middle of the screen, plaster. A click gilds it and sends it home;
  // then the reader rubs the relief out of the blank sheet with the pointer; once the figures and the chest have all been
  // passed over, the rest comes up by itself and the page is as it always was ----------
  const INTRO = { stage: 'done', flyAtWall: 0, allAt: -1, last: null, checkAt: 0 };
  window.DM_INTRO = INTRO;
  let important = null;                                                 // grid cells over the figures and the chest
  if (!MOBILE) {
    const im = new Image();
    im.onload = () => {
      const c = document.createElement('canvas'); c.width = RUB_W; c.height = Math.round(@H@ / 4);
      const g = c.getContext('2d'); g.drawImage(im, 0, 0, c.width, c.height);
      const d = g.getImageData(0, 0, RUB_W, RUB_H).data, idx = [];
      for (let i = 0; i < RUB_W * RUB_H; i++) if (d[i * 4] > 140) idx.push(i);
      important = idx;
    };
    im.src = window.DM_PF('mask.jpg');
  }
  function lockScroll(on) { document.documentElement.style.overflow = on ? 'hidden' : ''; if (on) window.scrollTo(0, 0); }
  function clearRub() {
    const cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
    renderer.setClearColor(0x000000, 0);
    [rubA, rubB].forEach(rt => { renderer.setRenderTarget(rt); renderer.clear(); });
    renderer.setRenderTarget(null); renderer.setClearColor(cc, ca);
  }
  function enterIntro() {
    if (MOBILE || reduceMotion) return;
    INTRO.stage = 'waiting'; INTRO.allAt = -1; INTRO.last = null;
    rubGrid.fill(0);
    for (let i = 0; i < 4; i++) { objStart[i] = -1; mainMat.uniforms.uObj.value[i].set(0, 0, -1); }
    mainMat.uniforms.uIntroOn.value = 1;
    lockScroll(true); dirty = true;
  }
  // 落合 2026-12-01: the page can be scrolled as soon as the crest is clicked; the opening carries on as it rises
  INTRO.click = () => { if (INTRO.stage === 'waiting') { INTRO.stage = 'flying'; INTRO.flyAtWall = performance.now(); lockScroll(false); dirty = true; } };
  // which object is under a point: from the same map, read once at a quarter size
  let objMap = null;
  if (!MOBILE) {
    const im = new Image();
    im.onload = () => {
      const c = document.createElement('canvas'); c.width = RUB_W; c.height = Math.round(@H@ / 4);
      const g = c.getContext('2d'); g.drawImage(im, 0, 0, c.width, c.height);
      objMap = g.getImageData(0, 0, RUB_W, RUB_H).data;
    };
    im.src = window.DM_PF('opening_objects.png');
  }
  const objAt = (gx, gy) => {
    if (!objMap || gx < 0 || gy < 0 || gx >= RUB_W || gy >= RUB_H) return -1;
    const o = (Math.floor(gy) * RUB_W + Math.floor(gx)) * 4, v = [objMap[o], objMap[o + 1], objMap[o + 2]], m = Math.max(...v);
    return m > 70 ? v.indexOf(m) : -1;
  };
  const objStart = [-1, -1, -1, -1];
  function wake(i, u, v) {
    if (objStart[i] >= 0) return;
    objStart[i] = clockT; mainMat.uniforms.uObj.value[i].set(u, v, 0); dirty = true;
  }
  function nearPointer(cx, cy) {                                         // the pointer near an object wakes it, from there
    const r = host.getBoundingClientRect();
    const gx = (cx - r.left) / r.width * RUB_W, gy = (cy - r.top) / r.height * @H@ / 4;
    for (const [dx, dy] of [[0, 0], [12, 0], [-12, 0], [0, 12], [0, -12], [9, 9], [-9, 9], [9, -9], [-9, -9]]) {
      const k = objAt(gx + dx, gy + dy);
      if (k >= 0) wake(k, (cx - r.left) / r.width, 1 - (cy - r.top) / r.height);
    }
  }
  // (落合 2026-12-01: no more rubbing by hand; nearPointer is kept for reference but nothing calls it)
  function stepIntro(dt) {
    if (INTRO.stage === 'done') return false;
    const U = mainMat.uniforms;
    // 落合 2026-12-01: once the crest is clicked everything rises by itself, as the panels do: as the crest settles the
    // chest comes up from under it, then the knight and the goddess from where they touch the chest, then the frame and
    // the arch from the crest outwards
    const since = (performance.now() - INTRO.flyAtWall) / 1000;
    if (INTRO.stage === 'flying' || INTRO.stage === 'rubbing') {
      if (since > 0.9) wake(1, 583 / @W@, 1 - 470 / @H@);              // the chest, from the middle of its lid
      if (since > 1.15) { wake(0, 330 / @W@, 1 - 560 / @H@); wake(2, 830 / @W@, 1 - 470 / @H@); }   // knight, goddess
      if (since > 1.45) { wake(3, 0.5, 1 - 250 / @H@); INTRO.stage = 'finishing'; INTRO.allAt = clockT; }
    }
    for (let i = 0; i < 4; i++) U.uObj.value[i].z = objStart[i] < 0 ? -1 : clockT - objStart[i];
    if (INTRO.stage === 'finishing' && clockT - INTRO.allAt > 3.6 && objStart.every(t => t >= 0 && clockT - t > 3.3)) {
      INTRO.stage = 'done'; U.uIntroOn.value = 0; lockScroll(false); document.documentElement.classList.remove('dm-opening');
    }
    return true;
  }

  // ---------- the gold that follows the reader ----------
  // where the reader is (top of the screen, in relief rows) -> which station holds the gold (0 crest .. 4 Athena); the gold
  // follows a little behind, like a liquid, and runs back when the reader scrolls up
  const GOLD = @GOLD@;
  const ANCH = GOLD.stations.map(s => s.anchor);
  const sstep = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  let goldS = 0, pointerAmt = 0, simUntil = 0, simAcc = 0;
  const GOLD_SIM_ON = false;
  window.DM_GOLD = { crest: 1 };
  // the gold's timing and look, adjustable live (落合 2026-12-01: a panel to set them, in the phone view)
  const GOLD_DEFAULTS = { fill: 3, drain: 3.5, panel: 1.5, startAt: 0.65, spread: 0.5, height: 0.8, wander: 0.36, bleed: 0.28, glow: 2.2 };   // 落合's settings, 2026-12-01
  const GCFG = window.DM_GOLDCFG = Object.assign({}, GOLD_DEFAULTS, window.DM_GOLDCFG || {});
  window.DM_GOLD.defaults = GOLD_DEFAULTS;
  window.DM_GOLD.poke = () => { dirty = true; };
  window.DM_GOLD.replay = () => {                                     // the gold on screen comes in again from nothing
    GLD.forEach(g => { g[0] = 0; g[1] = 0; });
    SEQ.goldStart = SEQ.goldStart.map(t => t >= 0 ? -1 : t);
    dirty = true;
  };
  function stepGold(dt) {
    const U = mainMat.uniforms;
    const pa = pointerAmt;
    pointerAmt += ((hovering ? 1 : 0) - pointerAmt) * (1 - Math.exp(-6 * dt));
    U.uPointerOn.value = pointerAmt;
    const r = host.getBoundingClientRect();
    const rs = -r.top * @H@ / r.height;
    if (window.DM_PHONE) {                                               // a phone shows the top and Apollo at once: hand on as the reader scrolls
      const sr = innerHeight * @H@ / r.height, maxS = Math.max(@H@ - sr, 60), M = window.DM_L.mids;
      ANCH[1] = 60; for (let k = 2; k < 5; k++) ANCH[k] = Math.max(ANCH[k - 1] + 260, M[k] - GCFG.startAt * sr);
      for (let k = 4; k >= 1; k--) ANCH[k] = Math.min(ANCH[k], k === 4 ? maxS - 4 : ANCH[k + 1] - 4);
      for (let k = 1; k < 5; k++) ANCH[k] = Math.max(ANCH[k], ANCH[k - 1] + 1);
    }
    let target = 0;
    for (let k = 0; k < ANCH.length - 1; k++) if (rs >= ANCH[k]) target = k + clamp01((rs - ANCH[k]) / (ANCH[k + 1] - ANCH[k]));
    // the gold stays where it is until the next panel reaches the middle of the screen; then it hands over
    // (judged on where the panels are now, so going up and coming down look the same at the same place)
    const hrr = host.getBoundingClientRect(), atBot = scrollY >= document.documentElement.scrollHeight - innerHeight - 40;
    const centered = i => { const R4 = U.uRect.value[i]; return hrr.top + hrr.height * (1 - (R4.y + R4.w) / 2) <= innerHeight * GCFG.startAt || atBot; };
    const ready = [true, true, centered(0), centered(1) || centered(2), centered(3)];
    for (let k = 2; k < 5; k++) if (!ready[k]) { target = Math.min(target, k - 1 + 0.04); break; }
    const prev = goldS;
    const want = (target - goldS) * (1 - Math.exp(-2.2 * dt));
    goldS += Math.max(-0.9 * dt, Math.min(0.9 * dt, want));              // never faster than a liquid would run
    if (Math.abs(target - goldS) < 1e-4) goldS = target;
    const j = Math.min(Math.floor(goldS), 3), t = goldS - j;
    for (let k = 0; k < 5; k++) U.uLvl.value[k].set(0, 1);               // the rest: no gold (whatever is left melts away)
    U.uLvl.value[j].set(1 - (j === 0 ? sstep(0.3, 0.85, t) : sstep(0.0, 0.62, t)), 1);   // leaving: drains from the top
    U.uLvl.value[j + 1].set(j === 0 ? sstep(0.5, 1.0, t) : sstep(0.15, 0.9, t), 0);   // arriving (the beans: as they reach the middle of the screen)
    window.DM_GOLD.crest = U.uLvl.value[0].x;
    // the gold as shown eases toward that at the pace ink spreads (about 6.5 s to come in, 3 s to leave); it turns from
    // coming to going only when it is all there or all gone, so a change of mind halfway just runs it back
    U.uGC1.value.set(GCFG.spread, GCFG.height, GCFG.wander, GCFG.bleed); U.uGC2.value.x = GCFG.glow;
    let inking = false;
    for (let k = 1; k < 5; k++) {
      const T = U.uLvl.value[k], g = GLD[k];
      if (T.y !== g[1] && (g[0] <= 0.001 || g[0] >= 0.999)) g[1] = T.y;
      const d = T.x - g[0], step = (d > 0 ? 1 / Math.max(GCFG.fill, 0.1) : 1 / Math.max(GCFG.drain, 0.1)) * dt;
      const ng = Math.abs(d) <= step ? T.x : g[0] + Math.sign(d) * step;
      if (ng !== g[0]) inking = true;
      g[0] = reduceMotion ? T.x : ng;
      U.uGLv.value[k].set(g[0], g[1]);
    }
    // the molten gold: a fixed 240 steps a second while anything is moving, and a few seconds after, to cool and settle
    let simming = false;
    let spreading = false;
    const hr = host.getBoundingClientRect(), atBottom = scrollY >= document.documentElement.scrollHeight - innerHeight - 40;
    for (let i = 0; i < 4; i++) {
      // the gold comes down once the panel is in the middle of the screen (落合), not as soon as it shows
      const R4 = U.uRect.value[i], mid = hr.top + hr.height * (1 - (R4.y + R4.w) / 2);
      if (SEQ.goldStart[i] < 0 && SEQ.start[i] >= 0 && (mid <= innerHeight * GCFG.startAt || atBottom)) SEQ.goldStart[i] = clockT;
      const st = SEQ.goldStart[i], x = st < 0 ? 0 : clamp01((clockT - st) / Math.max(GCFG.panel, 0.1));
      const e = x * x * (3 - 2 * x);
      simMat.uniforms.uGP.value[i] = U.uGPm.value[i] = reduceMotion ? (st < 0 ? 0 : 1) : e;
      if (x > 0 && x < 1) spreading = true;
    }
    if (spreading) simUntil = Math.max(simUntil, clockT + 7);
    if (simA && GOLD_SIM_ON) {                                         // the poured-liquid motion, retired 2026-12-01 for the ink growth
      if (!U.uGoldSim.value) {
        simMat.uniforms.uLvl.value = U.uLvl.value; simMat.uniforms.uRect.value = U.uRect.value; simMat.uniforms.uProg.value = U.uProg.value;
        U.uSimOn.value = 1;
      }
      if (goldS !== prev || SEQ.prog.some(x => x > 0 && x < 1)) simUntil = clockT + 7;
      if (clockT < simUntil) {
        simAcc += dt * 240;
        const n = Math.min(Math.floor(simAcc), 8); simAcc -= n; if (simAcc > 2) simAcc = 0;
        simMat.uniforms.uTime.value = clockT;
        for (let k = 0; k < n; k++) {
          simMat.uniforms.uPrev.value = simB.texture;
          renderer.setRenderTarget(simA); renderer.render(simScene, camera);
          [simA, simB] = [simB, simA];
        }
        renderer.setRenderTarget(null);
        simming = true;
      }
      U.uGoldSim.value = simB.texture;
    }
    return goldS !== prev || Math.abs(pointerAmt - pa) > 1e-3 || simming || inking || spreading;
  }

  // ---------- painting the gold (落合 paints and erases where the figures below are gilded) ----------
  const STRIPS = [[0, 520], [520, window.DM_L.ath - 1276], [window.DM_L.ath - 1276, PAINT_H]];             // the paint canvas rows of stations 2, 3, 4
  let onPaint = null;                                                   // the zoomed view listens here
  function paintChanged(full) {
    tPaint.needsUpdate = true; dirty = true;
    if (onPaint) onPaint();
    if (!full) return;
    const d = pctx.getImageData(0, 0, PAINT_W, PAINT_H).data;
    STRIPS.forEach(([a, b], i) => {
      let top = -1, bot = -1;
      for (let y = a; y < b; y++) {
        let any = false;
        for (let x = 0, o = (y * PAINT_W) * 4 + 3; x < PAINT_W; x += 2, o += 8) if (d[o] > 24) { any = true; break; }
        if (any) { if (top < 0) top = y; bot = y; }
      }
      const e = mainMat.uniforms.uExt.value[i + 2];
      if (top < 0) e.set(PAINT_Y0 + a, PAINT_Y0 + b); else e.set(PAINT_Y0 + top, PAINT_Y0 + bot + 1);
    });
  }
  function paintFromGoldPng() {
    return new Promise(res => {
      const im = new Image();
      im.onload = () => {
        const c = document.createElement('canvas'); c.width = PAINT_W; c.height = PAINT_H;
        const g = c.getContext('2d'); g.drawImage(im, 0, -PAINT_Y0);
        const d = g.getImageData(0, 0, PAINT_W, PAINT_H);
        for (let i = 0; i < d.data.length; i += 4) { d.data[i + 3] = d.data[i]; d.data[i] = d.data[i + 1] = d.data[i + 2] = 255; }
        pctx.clearRect(0, 0, PAINT_W, PAINT_H); pctx.putImageData(d, 0, 0); paintChanged(true); res();
      };
      im.onerror = () => res();
      im.src = window.DM_PF('gold.png');
    });
  }
  window.DM_SEQ = { begin, reset, setMode, get mode() { return SEQ.mode; }, get t() { return SEQ.t0 < 0 ? -1 : clockT - SEQ.t0; } };
'''
SEQ = (SEQ.replace('@NAMES@', json.dumps(ORDER)).replace('@CARD_VERT@', CARD_VERT).replace('@CARD_FRAG@', CARD_FRAG)
       .replace('@W@', str(W)).replace('@H@', '(window.DM_RH)').replace('@APOLLO_TOP@', 'window.DM_L.apolloTop')
       .replace('@SRCS@', 'window.DM_L.srcs')
       .replace('@INKO@', f'{578 / W:.4f}, 1 - 760 / window.DM_RH')
       .replace('@GOLD@', 'window.DM_L.gold'))
sub('''  // ---------- loop ----------''', SEQ + '''
  // ---------- loop ----------''')
sub('''    prev.copy(cur);
    cur.lerp(target, 1 - Math.exp(-18 * dt));''', '''    const seqBusy = !MOBILE && (stepGold(dt) | stepSeq(dt) | stepIntro(dt));
    prev.copy(cur);
    cur.lerp(target, 1 - Math.exp(-18 * dt));''')
sub('''    const settled = idle && !introRunning && !dirty;''', '''    const settled = idle && !introRunning && !dirty && !seqBusy;''')
sub('''    renderer.render(mainScene, camera);
  }''', '''    renderer.render(mainScene, camera);
    if (!MOBILE && SEQ.mode === 3 && cardsLoaded >= 8) { renderer.autoClear = false; renderer.render(cardScene, cardCam); renderer.autoClear = true; }
  }''')
sub('''  window.DM_RELIEF = { params, DEFAULTS, apply: applyParams };''', '''  window.DM_RELIEF = { params, DEFAULTS, apply: applyParams };
  if (!MOBILE) {
    mainMat.uniforms.uMode.value = SEQ.mode;
    // the painter is only for 落合: the page shows its button with ?paint in the address
    if (new URLSearchParams(location.search).has('paint')) document.querySelector('.chooser').hidden = false;
    // back to the very beginning: the top of the page, the gold on the crest, every panel waiting again
    document.getElementById('replay').addEventListener('click', () => {
      reset();
      goldS = 0; window.DM_GOLD.crest = 1;
      if (simA) {
        const cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
        renderer.setClearColor(0x000000, 0);
        [simA, simB].forEach(rt => { renderer.setRenderTarget(rt); renderer.clear(); });
        renderer.setRenderTarget(null); renderer.setClearColor(cc, ca);
      }
      simUntil = clockT + 1; dirty = true;
      enterIntro();
    });
    enterIntro();                                                          // the page opens with the crest alone
    addEventListener('keydown', e => {                                     // or Shift+P shows / hides it
      if (e.shiftKey && !e.metaKey && !e.ctrlKey && e.code === 'KeyP' && !(e.target.closest && e.target.closest('input'))) {
        const c = document.querySelector('.chooser'); c.hidden = !c.hidden; document.body.classList.toggle('has-painter', !c.hidden);
      }
    });

    // ---------- the painter ----------
    const $ = id => document.getElementById(id);
    const pz = $('painter'), ring = $('pRing');
    let painting = false, tool = 'paint', size = 16, stroke = null, undo = [];
    const status = t => { $('pStatus').textContent = t; };
    function setPainting(on) {
      painting = on; pz.hidden = !on; document.body.classList.toggle('painting', on);
      $('pOpen').setAttribute('aria-pressed', on ? 'true' : 'false');
      mainMat.uniforms.uPaintMode.value = on ? 1 : 0;
      if (on) for (let i = 0; i < 4; i++) SEQ.start[i] = clockT - 100;      // every panel shown while painting
      ring.hidden = true; dirty = true;
    }
    $('pOpen').addEventListener('click', () => setPainting(!painting));
    $('pDone').addEventListener('click', () => { setZoom(false); setPainting(false); });
    pz.querySelectorAll('[data-tool]').forEach(b => b.addEventListener('click', () => {
      tool = b.dataset.tool; pz.querySelectorAll('[data-tool]').forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
    }));
    // the slider is proportional: half a pixel to 80 px radius, plenty of steps at the fine end
    const sizeOf = v => 0.5 * Math.pow(160, v / 100);
    const showSize = () => { $('pSizeV').textContent = (size * 2 < 10 ? (size * 2).toFixed(1) : Math.round(size * 2)) + ' px'; };
    const setSizeV = v => { v = Math.min(Math.max(v, 0), 100); $('pSize').value = v; size = sizeOf(v); showSize(); };
    $('pSize').addEventListener('input', e => setSizeV(+e.target.value));
    addEventListener('keydown', e => {
      if (!painting || e.metaKey || e.ctrlKey || (e.target.closest && e.target.closest('input'))) return;
      if (e.key === '[') setSizeV(+$('pSize').value - 4); else if (e.key === ']') setSizeV(+$('pSize').value + 4);
    });
    setSizeV(55);
    const toPaint = (cx, cy) => { const r = host.getBoundingClientRect(); return [(cx - r.left) / r.width * PAINT_W, (cy - r.top) / r.height * @H@ - PAINT_Y0, r]; };
    function dab(x, y) {
      // a hard brush: solid to within about a pixel of its rim, so small brushes are as exact as a pen
      const rr = size + 0.5, inner = Math.max(0, (size - 0.5) / rr);
      const g = pctx.createRadialGradient(x, y, 0, x, y, rr);
      g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(inner, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      pctx.globalCompositeOperation = tool === 'erase' ? 'destination-out' : 'source-over';
      pctx.fillStyle = g; pctx.beginPath(); pctx.arc(x, y, rr, 0, Math.PI * 2); pctx.fill();
      pctx.globalCompositeOperation = 'source-over';
    }
    function snapshot() {
      const c = document.createElement('canvas'); c.width = PAINT_W; c.height = PAINT_H; c.getContext('2d').drawImage(paintCv, 0, 0);
      undo.push(c); if (undo.length > 12) undo.shift();
    }
    host.addEventListener('pointerdown', e => {
      if (!painting || e.button !== 0) return;
      e.preventDefault(); e.stopPropagation(); host.setPointerCapture(e.pointerId);
      snapshot();
      const [x, y] = toPaint(e.clientX, e.clientY); stroke = [x, y]; dab(x, y); paintChanged(false);
    }, true);
    host.addEventListener('pointermove', e => {
      if (!painting) return;
      const [x, y, r] = toPaint(e.clientX, e.clientY);
      const d = Math.max(size * 2 * r.width / PAINT_W, 6);
      ring.hidden = y < 0; ring.style.width = ring.style.height = d + 'px'; ring.style.left = (e.clientX - d / 2) + 'px'; ring.style.top = (e.clientY - d / 2) + 'px';
      ring.classList.toggle('erase', tool === 'erase');
      if (!stroke) return;
      const [x0, y0] = stroke, n = Math.max(1, Math.ceil(Math.hypot(x - x0, y - y0) / Math.max(size * 0.25, 0.2)));
      for (let i = 1; i <= n; i++) dab(x0 + (x - x0) * i / n, y0 + (y - y0) * i / n);
      stroke = [x, y]; paintChanged(false);
    }, true);
    // ---- the zoomed view: the panels at full resolution, the painting laid over them in gold ----
    const zoomer = $('zoomer'), zCv = $('zCv'), zc = zCv.getContext('2d');
    const baseIm = new Image(); baseIm.src = 'base.jpg'; baseIm.onload = () => zDraw();
    const tintCv = document.createElement('canvas'); tintCv.width = PAINT_W; tintCv.height = PAINT_H;
    const tc = tintCv.getContext('2d');
    let zOpen = false, zs = 1, zx = 0, zy = 0, zQueued = false, panning = null, spaceDown = false;
    function retint() {
      tc.globalCompositeOperation = 'source-over'; tc.clearRect(0, 0, PAINT_W, PAINT_H); tc.drawImage(paintCv, 0, 0);
      tc.globalCompositeOperation = 'source-in'; tc.fillStyle = 'rgb(226, 160, 36)'; tc.fillRect(0, 0, PAINT_W, PAINT_H);
      tc.globalCompositeOperation = 'source-over';
    }
    function zDraw() {
      if (!zOpen || zQueued) return;
      zQueued = true;
      requestAnimationFrame(() => {
        zQueued = false;
        const dpr = Math.min(devicePixelRatio || 1, 2), w = innerWidth, h = innerHeight;
        if (zCv.width !== Math.round(w * dpr) || zCv.height !== Math.round(h * dpr)) { zCv.width = Math.round(w * dpr); zCv.height = Math.round(h * dpr); }
        zc.setTransform(1, 0, 0, 1, 0, 0); zc.fillStyle = '#ddd7d0'; zc.fillRect(0, 0, zCv.width, zCv.height);
        zc.setTransform(dpr * zs, 0, 0, dpr * zs, -zx * zs * dpr, -zy * zs * dpr);
        zc.imageSmoothingEnabled = zs < 6;                                   // very close: the picture's own pixels
        if (baseIm.complete) zc.drawImage(baseIm, 0, PAINT_Y0, PAINT_W, PAINT_H, 0, 0, PAINT_W, PAINT_H);
        zc.globalAlpha = 0.62; zc.drawImage(tintCv, 0, 0); zc.globalAlpha = 1;
      });
    }
    function zFit() { const w = innerWidth, h = innerHeight; zs = Math.min(w / PAINT_W, h / PAINT_H) * 0.94; zx = -(w / zs - PAINT_W) / 2; zy = -(h / zs - PAINT_H) / 2; zDraw(); }
    function zZoom(f, sx, sy) {
      const px = sx / zs + zx, py = sy / zs + zy;
      zs = Math.min(Math.max(zs * f, 0.2), 14); zx = px - sx / zs; zy = py - sy / zs; zDraw();
    }
    function setZoom(on) {
      zOpen = on; zoomer.hidden = !on; $('zOpen').setAttribute('aria-pressed', on ? 'true' : 'false');
      pz.querySelectorAll('.zrow').forEach(el => el.hidden = !on);
      if (on) { retint(); zFit(); } else ring.hidden = true;
    }
    onPaint = () => { if (zOpen) { retint(); zDraw(); } };
    $('zOpen').addEventListener('click', () => setZoom(!zOpen));
    $('zIn').addEventListener('click', () => zZoom(1.5, innerWidth / 2, innerHeight / 2));
    $('zOut').addEventListener('click', () => zZoom(1 / 1.5, innerWidth / 2, innerHeight / 2));
    $('zFit').addEventListener('click', zFit);
    addEventListener('resize', () => zDraw());
    const zPt = e => [e.clientX / zs + zx, e.clientY / zs + zy];
    zCv.addEventListener('wheel', e => {
      e.preventDefault();
      if (e.ctrlKey || e.metaKey) zZoom(Math.min(Math.max(Math.exp(-e.deltaY * 0.01), 0.8), 1.25), e.clientX, e.clientY);   // a mouse wheel's click ~1.25x, a pinch smoothly
      else { zx += e.deltaX / zs; zy += e.deltaY / zs; zDraw(); }
    }, { passive: false });
    addEventListener('keydown', e => { if (zOpen && e.code === 'Space') { spaceDown = true; zoomer.classList.add('pan'); e.preventDefault(); } });
    addEventListener('keyup', e => { if (e.code === 'Space') { spaceDown = false; zoomer.classList.remove('pan'); } });
    zCv.addEventListener('pointerdown', e => {
      zCv.setPointerCapture(e.pointerId);
      if (spaceDown || e.button === 1 || e.button === 2) { panning = [e.clientX, e.clientY, zx, zy]; return; }
      if (e.button !== 0) return;
      snapshot();
      const [x, y] = zPt(e); stroke = [x, y]; dab(x, y); paintChanged(false);
    });
    zCv.addEventListener('contextmenu', e => e.preventDefault());
    zCv.addEventListener('pointermove', e => {
      if (panning) { zx = panning[2] - (e.clientX - panning[0]) / zs; zy = panning[3] - (e.clientY - panning[1]) / zs; zDraw(); return; }
      const d = Math.max(size * 2 * zs, 6);
      ring.hidden = spaceDown; ring.style.width = ring.style.height = d + 'px'; ring.style.left = (e.clientX - d / 2) + 'px'; ring.style.top = (e.clientY - d / 2) + 'px';
      ring.classList.toggle('erase', tool === 'erase');
      if (!stroke) return;
      const [x, y] = zPt(e), [x0, y0] = stroke, n = Math.max(1, Math.ceil(Math.hypot(x - x0, y - y0) / Math.max(size * 0.25, 0.2)));
      for (let i = 1; i <= n; i++) dab(x0 + (x - x0) * i / n, y0 + (y - y0) * i / n);
      stroke = [x, y]; paintChanged(false);
    });
    zCv.addEventListener('pointerup', () => { panning = null; });
    zCv.addEventListener('pointerleave', () => { ring.hidden = true; });
    const end = () => { panning = null; if (stroke) { stroke = null; paintChanged(true); status('有改动，记得保存'); } };
    addEventListener('pointerup', end); host.addEventListener('pointercancel', end);
    host.addEventListener('pointerleave', () => { ring.hidden = true; });
    $('pUndo').addEventListener('click', () => { const c = undo.pop(); if (!c) return; pctx.clearRect(0, 0, PAINT_W, PAINT_H); pctx.drawImage(c, 0, 0); paintChanged(true); status('撤销了一步'); });
    $('pReset').addEventListener('click', async () => { snapshot(); await paintFromGoldPng(); status('已恢复成最初的范围（还没保存）'); });
    $('pClear').addEventListener('click', () => { snapshot(); pctx.clearRect(0, 0, PAINT_W, PAINT_H); paintChanged(true); status('已全部清空（还没保存）'); });
    addEventListener('keydown', e => { if (painting && (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); $('pUndo').click(); } });

    // saving: the painting goes to the artifact's own storage; the page loads it next time
    const use = name => (window.claude && window.claude.use) ? window.claude.use(name).catch(() => null) : Promise.resolve(null);
    $('pSave').addEventListener('click', async () => {
      const [assets, db] = await Promise.all([use('assets'), use('db')]);
      if (!assets || !db) { status('这里不能保存（需要在 claude.ai 里打开）'); return; }
      $('pSave').disabled = true; status('保存中…');
      try {
        const blob = await new Promise(res => paintCv.toBlob(res, 'image/png'));
        const up = await assets.upload(blob, { type: 'image/png' });
        const old = await db.doc('gold/paint').get();
        await db.doc('gold/paint').set({ asset: up.id, savedAt: new Date().toISOString(), w: PAINT_W, h: PAINT_H, top: PAINT_Y0, nudged: @NUDGE@ });
        const prev = old.exists ? old.data() : null;
        if (prev && prev.asset && prev.asset !== up.id) assets.delete(prev.asset).catch(() => {});
        status('已保存 ' + new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) + '，告诉 Claude 同步到主页');
      } catch (err) { status(err && err.code === 'rate_limited' ? '保存太频繁，稍等再试' : '保存失败，请再试一次'); }
      finally { $('pSave').disabled = false; }
    });
    (async () => {
      await paintFromGoldPng();
      if (window.DM_PHONE) return;                                     // 落合's saved painting is in the desktop's rows
      const db = await use('db');
      if (!db) return;
      try {
        const snap = await Promise.race([db.doc('gold/paint').get(), new Promise((_, r) => setTimeout(() => r('timeout'), 10000))]);
        const v = snap && snap.exists ? snap.data() : null;
        if (v && v.asset) {
          const im = new Image();
          im.onload = () => {
            pctx.clearRect(0, 0, PAINT_W, PAINT_H); pctx.drawImage(im, 0, 0);
            // 落合 2026-12-02: a painting saved before a figure was nudged (place_figures.NUDGE) moves with that figure's panel
            const was = v.nudged || {};
            for (const [x0, y0, bw, bh, dx0] of @NUDGE_PANELS@) {
              const dx = dx0 - (was[x0 + ',' + y0] || 0);
              if (!dx) continue;
              const r0 = y0 - PAINT_Y0, part = pctx.getImageData(x0, r0, bw, bh);
              pctx.clearRect(x0, r0, bw, bh);
              const tmp = document.createElement('canvas'); tmp.width = bw; tmp.height = bh; tmp.getContext('2d').putImageData(part, 0, 0);
              pctx.save(); pctx.beginPath(); pctx.rect(x0, r0, bw, bh); pctx.clip(); pctx.drawImage(tmp, x0 + dx, r0); pctx.restore();
            }
            paintChanged(true); status('已载入上次保存的涂色');
          };
          im.src = '/_blob/' + v.asset;
        }
      } catch (e) { /* nothing saved yet */ }
    })();
  }''')

# ---------- crest: a click on the letters starts it, and the crest gives a little under it ----------
sub('''    host.addEventListener('pointerleave', () => { inHost = false; nearT = 0; hoverT = 0; });''', '''    host.addEventListener('pointerleave', () => { inHost = false; nearT = 0; hoverT = 0; host.classList.remove('crest-hot'); });
    host.addEventListener('pointermove', () => host.classList.toggle('crest-hot', onLetters(px, py) && !(window.DM_INTRO && window.DM_INTRO.stage === 'waiting')));
    host.addEventListener('click', e => { track(e); const I = window.DM_INTRO; if (onLetters(px, py) && I && I.stage === 'waiting' && window.DM_READY) { pressAt = performance.now(); I.click(); } });''')
sub('''    uniform float uGold, uLift, uAspect, uTime, uRest, uTone, uGrain, uSatin, uSparkle;''', '''    uniform float uGold, uLift, uAspect, uTime, uRest, uTone, uGrain, uSatin, uSparkle, uInk;
    float iHash(vec2 p){ return fract(sin(dot(p, vec2(41.31, 289.17))) * 15731.743); }
    float iNoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
      return mix(mix(iHash(i), iHash(i + vec2(1, 0)), f.x), mix(iHash(i + vec2(0, 1)), iHash(i + vec2(1, 1)), f.x), f.y); }
    float iFbm(vec2 p){ float s = 0.0, a = 0.5; for (int k = 0; k < 5; k++) { s += a * iNoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }''')
sub('''      vec3 gold = body + mix(gMid, gHigh, 0.6) * (satin * (uSatin + 0.2 * uLift) + rim * 0.45) * uTone + vec3(1.0, 0.94, 0.78) * sparkle;''',
    '''      vec3 gold = body + mix(gMid, gHigh, 0.6) * (satin * (uSatin + 0.2 * max(uLift, uInk)) + rim * 0.45) * uTone + vec3(1.0, 0.94, 0.78) * sparkle;''')
sub('''    lx = ease(lx, inHost ? px : 0.2, 12, dt);
    ly = ease(ly, inHost ? py : -0.4, 12, dt);''', '''    // at the top of the page the gold crest is lit as if the pointer rested on it (落合: keep this light always)
    const fG = window.DM_GOLD ? window.DM_GOLD.crest : 0, tt = now / 1000;
    // the light stays on the letters, where a hovering pointer would be; it follows the pointer only while that is on them
    lx = ease(lx, hoverT ? px : 0.2 + fG * 0.3, 12, dt);
    ly = ease(ly, hoverT ? py : -0.4 + fG * 0.82, 12, dt);''')
sub('''      vec3 col = mix(plaster, gold, uGold);''', '''      // 落合 2026-12-05: the crest's gold moves like ink through wet paper. While the page loads it spreads out from the
      // crest's heart (the crest is the loading); scrolling on, it draws back the same way, and spreads again on the way up.
      // The front is a distance from the heart pushed about by warped noise, so it fingers out; just ahead of it the
      // plaster takes a faint warm bleed, and the newest gold at the front is a shade deeper, as wet ink is.
      float tI = uTime * 0.06;
      vec2 wI = vec2(iFbm(vUv * 2.6 + tI), iFbm(vUv * 2.6 + vec2(5.2, 1.3) - tI));
      float dI = length((vUv - vec2(0.5, 0.5)) * vec2(uAspect, 1.0)) + 0.34 * (iFbm(vUv * 3.6 + 2.2 * wI) - 0.5) + 0.05 * (iNoise(vUv * 30.0) - 0.5);
      float dMax = 0.5 * length(vec2(uAspect, 1.0)) + 0.25;
      float R = uInk * (dMax + 0.27) - 0.27;
      float inkIn = smoothstep(R + 0.012, R - 0.05, dI);
      float bleed = smoothstep(R + 0.11, R + 0.005, dI) * (1.0 - inkIn);
      float front = inkIn * smoothstep(R - 0.12, R - 0.01, dI);
      vec3 col = mix(plaster, gold, max(uGold, inkIn));
      col = mix(col, col * vec3(0.84, 0.8, 0.72), front * 0.55 * (1.0 - uGold));
      col = mix(col, plaster * vec3(0.985, 0.95, 0.87), bleed * 0.75 * (1.0 - uGold));''')
sub('''      uRest: { value: 0.76 }, uTone: { value: 1 }, uGrain: { value: 0.2 }, uSatin: { value: 0.38 }, uSparkle: { value: 0.55 },''',
    '''      uRest: { value: 0.76 }, uTone: { value: 1 }, uGrain: { value: 0.2 }, uSatin: { value: 0.38 }, uSparkle: { value: 0.55 }, uInk: { value: 0 },''')
sub('''    u.uGold.value = gold; u.uLift.value = lift;''', '''    u.uGold.value = gold; u.uLift.value = lift;
    // the opening (落合 2026-12-05: people took the waiting crest for a loading sign and waited outside it): the crest is
    // the loading. In the middle of the screen, gold spreads through it like ink as the pictures come in; once they are
    // all in and the crest is full, it presses in a little and glides home by itself, and the page opens
    const I = window.DM_INTRO, stg = I ? I.stage : 'done';
    let inkT = window.DM_GOLD ? window.DM_GOLD.crest : 0;
    if (stg === 'waiting' && lastStg !== 'waiting') { loadP = 0; fullAt = -1; }
    lastStg = stg;
    if (stg === 'waiting') {
      loadP = Math.min(0.08 + 0.92 * (window.DM_LOAD || 0), loadP + dt / 2.2);     // never ahead of the pictures; at least 2.2 s
      inkT = 1 - Math.pow(1 - loadP, 1.3);                                         // fast at first, slowing as it fills, as ink does
      if (loadP > 0.999 && window.DM_READY) {
        if (fullAt < 0) fullAt = now;
        else if (now - fullAt > 400) { pressAt = now; I.click(); }
      }
    }
    if (stg === 'waiting' || stg === 'flying') {
      const k = stg === 'waiting' ? 0 : Math.min((now - I.flyAtWall) / 1700, 1), e = k * k * k * (k * (k * 6 - 15) + 10);
      if (stg === 'flying') inkT = 1;
      const hr = host.getBoundingClientRect();
      const dx = innerWidth / 2 - (hr.left + wrap.offsetLeft + wrap.offsetWidth / 2), dy = innerHeight / 2 - (hr.top + wrap.offsetTop + wrap.offsetHeight / 2);
      wrap.style.transform = `translate(${(dx * (1 - e)).toFixed(1)}px, ${(dy * (1 - e)).toFixed(1)}px) scale(${(1.12 - 0.12 * e).toFixed(4)})`;
    } else if (wrap.style.transform) wrap.style.transform = '';
    // the shown ink follows at the pace ink spreads, not faster; while loading it is drawn as the loading goes
    ink = stg === 'waiting' ? inkT : ink + Math.max(-0.55 * dt, Math.min(0.55 * dt, (inkT - ink) * 2.5 * dt));
    u.uInk.value = ink;''')
sub('''    gold = ease(gold, hoverT, 6, dt);''', '''    gold = ease(gold, window.DM_INTRO && window.DM_INTRO.stage === 'waiting' ? 0 : hoverT, 6, dt);   // plaster until clicked''')
sub('''  let inHost = false, px = 0.5, py = 0.5, nearT = 0, hoverT = 0;''', '''  let inHost = false, px = 0.5, py = 0.5, nearT = 0, hoverT = 0, pressAt = -1e9;
  let loadP = 0, fullAt = -1, lastStg = '', ink = 0;''')
sub('''    crest.style.transform = `translateY(${(-CP.lift * lift).toFixed(2)}%) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) scale(${(1 + CP.grow * lift).toFixed(4)})`;''',
    '''    const pk = Math.min((now - pressAt) / 520, 1), press = pk < 1 ? Math.sin(Math.PI * pk) * Math.exp(-pk * 2.2) : 0;   // pressed in, springs back
    crest.style.transform = `translateY(${(-CP.lift * lift * (1 - press)).toFixed(2)}%) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) scale(${(1 + CP.grow * lift - 0.05 * press).toFixed(4)})`;''')

sub('''      introRunning = p < 1;
    }''', '''      introRunning = p < 1;
    }
    if (!MOBILE) { mainMat.uniforms.uIntro.value = 2; introRunning = false; }   // on desktop the opening is the crest's''')
src = (src.replace('@W@', str(W)).replace('@H@', '(window.DM_RH)').replace('@PHONE_H@', str(LAYOUTS['phone']['RH']))
       .replace('@L_PHONE@', json.dumps(LAYOUTS['phone'], separators=(',', ':'))).replace('@L_DESK@', json.dumps(LAYOUTS['desk'], separators=(',', ':'))))
# ---------- the chest on its own (落合 2026-12-01: "把箱子抠出来" ... "箱子就像石膏，稍微亮一点点，有一些光泽感，
# 鼠标过去的时候有一点光泽就行，不用金属感") ----------
# site/chest_mask.png says where the chest is (落合 cut it out herself with the chest editor), in the main relief's rows
# (0-1320, the same on both layouts). There the pointer no longer turns the plaster to metal: the chest stays plaster, a
# touch brighter, with a soft gloss that the pointer's light slides over.
sub('''uniform float uBeanMetal, uBeanGold;''', '''uniform float uBeanMetal, uBeanGold;
    uniform sampler2D uChestMap;   // the chest (alpha), rows 0-1320 of the relief
    uniform vec3 uChestSheenC;
    uniform float uChestBright, uChestShade, uChestSpec, uChestGloss, uChestIdle, uChestBump;''')
sub('''      // the gold that follows the reader down the page; below the main frame it goes where 落合 paints it''',
    '''      // the chest (not the beans in it, which keep their gold)
      float rowC = (1.0 - vUv.y) * uWH.y;
      float cw = rowC < 1320.0 ? texture2D(uChestMap, vec2(vUv.x, 1.0 - rowC / 1320.0)).a : 0.0;
      cw *= (1.0 - bean) * introP;   // and only once the chest has risen: in the opening the sheet is still blank
      // the gold that follows the reader down the page; below the main frame it goes where 落合 paints it''')
sub('''      n = normalize(vec3(n.xy * uBump, n.z));''', '''      n = normalize(vec3(n.xy * mix(uBump, uChestBump, cw), n.z));''')
sub('''      vec3 col = mix(base, lit, reveal) + panelAdd + introAdd;''', '''      vec3 col = mix(base, lit, reveal) + panelAdd + introAdd;
      if (cw > 0.002) {
        // the chest: plaster a touch brighter, a soft gloss where the pointer's light falls; more of it where it has passed
        // 落合 2026-12-01 (v31): straight under the pointer the flat front went white. The light now stands higher and to
        // the upper left of the pointer, so a flat face never meets it head-on; the gloss lives mostly on curved and
        // carved parts; and it only moves the plaster part of the way towards the sheen colour, never past it
        float hov = max(trail, rip) * introP;
        vec3 Lc = normalize(vec3(toLight + vec2(-0.18, 0.22), 0.9));
        float nhC = max(dot(n, normalize(Lc + V)), 0.0);
        float curved = smoothstep(0.04, 0.35, length(n.xy));            // flat faces keep only a trace of it
        float gl = pow(nhC, uChestGloss) * (0.3 + 0.7 * lamp) * mix(uChestIdle, 1.0, hov) * mix(0.25, 1.0, curved);
        vec3 pc = base * uChestBright * (1.0 + uChestShade * 0.12 * (wrap - 0.55) * lamp);
        pc = mix(pc, uChestSheenC, clamp(gl * uChestSpec, 0.0, 0.5));   // at most half way to the sheen colour
        col = mix(col, pc + panelAdd + introAdd, cw);
      }''')
sub('''  const PAINT_Y0 = 1276,''', '''  // the chest's outline: what is painted (chestCv), and the same softened by a pixel for the shader (chestTexCv)
  const CHEST_W = 1166, CHEST_H = 1320;
  const chestCv = document.createElement('canvas'); chestCv.width = CHEST_W; chestCv.height = CHEST_H;
  const chestTexCv = document.createElement('canvas'); chestTexCv.width = CHEST_W; chestTexCv.height = CHEST_H;
  const tChest = new THREE.CanvasTexture(chestTexCv); tChest.minFilter = THREE.LinearFilter; tChest.generateMipmaps = false;
  function chestChanged() {
    const g = chestTexCv.getContext('2d'); g.clearRect(0, 0, CHEST_W, CHEST_H);
    g.filter = 'blur(1px)'; g.drawImage(chestCv, 0, 0); g.filter = 'none';
    tChest.needsUpdate = true; dirty = true;
  }
  function chestDefault() {
    return new Promise(res => {
      const im = new Image();
      im.onload = () => { const g = chestCv.getContext('2d'); g.clearRect(0, 0, CHEST_W, CHEST_H); g.drawImage(im, 0, 0); chestChanged(); res(); };
      im.onerror = () => res();
      im.src = 'chest_mask.png';
    });
  }
  window.DM_CHEST = { cv: chestCv, W: CHEST_W, H: CHEST_H, changed: chestChanged, reset: chestDefault, ready: chestDefault() };
  const PAINT_Y0 = 1276,''')
sub('''uObjMap: { value: tObj },''', '''uObjMap: { value: tObj }, uChestMap: { value: tChest }, uChestSheenC: { value: new THREE.Color() },
      uChestBright: { value: 1 }, uChestShade: { value: 0.6 }, uChestSpec: { value: 0.3 }, uChestGloss: { value: 24 }, uChestIdle: { value: 0.3 }, uChestBump: { value: 1 },''')
sub('''    m.uBeanMetal.value = params.beanMetal; m.uBeanGold.value = params.beanGold;''', '''    m.uBeanMetal.value = params.beanMetal; m.uBeanGold.value = params.beanGold;
    m.uChestSheenC.value.set(params.chestSheen); m.uChestBright.value = params.chestBright; m.uChestShade.value = params.chestShade;
    m.uChestSpec.value = params.chestSpec; m.uChestGloss.value = params.chestGloss; m.uChestIdle.value = params.chestIdle;
    m.uChestBump.value = params.chestBump;''')

# 落合 2026-12-01: the silver metal saved in the tuner goes on this page only (the homepage keeps its own settings).
# Only the colours and finish; nothing else from the tuner's older page comes with it.
import re
TUNING = json.loads((root / 'assets/tuning/tuning_2026-12-01.json').read_text())
def put(block_name, values):
    global src
    m = re.search(r'const ' + block_name + r' = \{(.*?)\};', src, re.S); assert m, block_name
    body = m.group(1)
    for k, v in values.items():
        val = f"'{v}'" if isinstance(v, str) else repr(round(float(v), 3))
        if isinstance(v, str): assert re.fullmatch(r'#[0-9a-fA-F]{6}', v), (k, v)
        body, n = re.subn(r'(\b' + re.escape(k) + r':\s*)([^,\n}]+)', lambda mm: mm.group(1) + val, body, count=1)
        assert n == 1, k
    src = src[:m.start(1)] + body + src[m.end(1):]
rel = TUNING['relief']
sub("    beanDeep: '#220e02',", """    chestBright: 1.02, chestShade: 0.5, chestSheen: '#fdf6ea', chestSpec: 0.25, chestGloss: 18, chestIdle: 0.25, chestBump: 1.0,
    beanDeep: '#220e02',""")
put('DEFAULTS', rel); put('CP_DEFAULTS', TUNING['crest'])

# ---------- the tuning panel (H, as in the tuner) with the chest's own group, and the chest editor; desktop only ----------
panel = (root / 'tools/tuner_panel.html').read_text()
for a, b in [
    ("{ title: '浮雕金属（人物、宝箱）', target: 'relief', items: [", "{ title: '浮雕金属（人物）', target: 'relief', items: ["),
    ("""    { title: '咖啡豆', target: 'relief', items: [""", """    { title: '宝箱（有光泽的石膏）', target: 'relief', chest: true, items: [
      { k: 'chestBright', label: '石膏亮度', min: .9, max: 1.2, step: .01 },
      { k: 'chestSpec', label: '光泽强度', min: 0, max: 1, step: .01 },
      { k: 'chestGloss', label: '光泽集中', min: 4, max: 80, step: 1 },
      { k: 'chestSheen', label: '光泽颜色', type: 'color' },
      { k: 'chestIdle', label: '平时光泽', min: 0, max: 1, step: .01 },
      { k: 'chestShade', label: '明暗起伏', min: 0, max: 1.5, step: .01 },
      { k: 'chestBump', label: '凹凸强度', min: 0, max: 3, step: .01 },
    ]},
    { title: '咖啡豆', target: 'relief', items: ["""),
    ("""        row.append(lab, inp, val); box.appendChild(row);
      }""", """        row.append(lab, inp, val); box.appendChild(row);
      }
      if (g.chest) {
        const row = document.createElement('div'); row.className = 'tn-btns';
        const cut = document.createElement('button'); cut.textContent = '抠箱子（画 / 擦）';
        cut.title = '打开抠图编辑：画上的地方算宝箱，擦掉的不算';
        cut.onclick = () => window.DM_CHEST_EDIT && window.DM_CHEST_EDIT.open();
        row.append(cut); box.appendChild(row);
      }"""),
    ("改完用鼠标划过浮雕、碰一下品牌字就能看到效果。", "改完用鼠标划过浮雕、碰一下品牌字就能看到效果。「平时光泽」是鼠标没经过时箱子上留着的光泽。"),
    (".tn-status { width: 100%;", ".tn-btns { display: flex; gap: 6px; flex-wrap: wrap; margin: 10px 0 2px; }\n@media (max-width: 820px) { .tn, .tn-pill { display: none !important; } }\n.tn-status { width: 100%;"),
]:
    assert panel.count(a) == 1, a[:60]
    panel = panel.replace(a, b)
# ---------- the coffee on each card (落合 2026-12-02): raised paper letters beside each figure, the crest's gold under the pointer ----------
# pictures from tools/make_card_text.py; the letters come up with their panel, so the panels' progress is shared
a = "window.DM_SEQ = { begin, reset, setMode, "
assert src.count(a) == 1
src = src.replace(a, a + "get prog() { return SEQ.prog; }, ")
import sys; sys.path.insert(0, str(root / 'tools')); import place_figures as _pf
_RP = json.loads((S / 'cards/rects.json').read_text())['panels']
_NP = [[*_RP[n]['px'], dx] for n, dx in _pf.NUDGE.items()]           # [x0, y0, w, h, dx]: each nudged panel
src = src.replace('@NUDGE@', json.dumps({f'{x0},{y0}': dx for x0, y0, w, h, dx in _NP})).replace('@NUDGE_PANELS@', json.dumps(_NP))
cardtext = (root / 'tools/card_text.html').read_text().replace('@CARDTEXT@', (S / 'cardtext/text.json').read_text())
src += '\n' + panel + '\n' + (root / 'tools/chest_editor.html').read_text() + '\n' + cardtext
# 落合 2026-12-04: the header carved on the wall (tools/make_wall_head.py), drawn with the card text's renderer
src += '\n' + (root / 'tools/wall_head.html').read_text().replace('@WALLHEAD@', (S / 'wallhead/layout.json').read_text())
# 落合 2026-12-04: Japanese notes for the Vercel site (a hint under the waiting crest, a colophon below the relief)
src += '\n' + (root / 'tools/ja_notes.html').read_text()
# 落合 2026-12-04: the product sheet, opened by clicking a card's words (first: Apollo)
src += '\n' + (root / 'tools/product.html').read_text()
# 落合 2026-12-04, the layout desk: the figures and the chest scaled and moved (tools/layout_params.py, fixed into the maps by
# tools/apply_layout.py); the opening's three wake points move with them; the crest's size is hers
import layout_params as _lp
for (x, y) in [(583, 470), (330, 560), (830, 470)]:
    nx, ny = _lp.T(x, y)
    a = f'{x} / 1166, 1 - {y} / (window.DM_RH)'
    assert src.count(a) == 1, a
    src = src.replace(a, f'{nx:.0f} / 1166, 1 - {ny:.0f} / (window.DM_RH)')
a = 'const CP_DEFAULTS = { size: 0.89,'
assert src.count(a) == 1
src = src.replace(a, f'const CP_DEFAULTS = {{ size: {_lp.CREST_SIZE},')
a = 'const BOX = { cx: 50, cy: 250 / window.DM_RH * 100,'
assert src.count(a) == 1
src = src.replace(a, f'const BOX = {{ cx: 50, cy: {300 + _lp.P["crestY"]} / window.DM_RH * 100,')      # (the desk's crest centre, row 300 + crestY)
# the chest outline saved in the page's database (chest editor) was drawn before the move: it moves the same way on loading
a = "im.onload = () => { mctx.clearRect(0, 0, C.W, C.H); mctx.drawImage(im, 0, 0); C.changed();"
assert src.count(a) == 1
_m = _lp.affine()
src = src.replace(a, "im.onload = () => { mctx.clearRect(0, 0, C.W, C.H); mctx.save(); if (!v.layout) mctx.setTransform(%s, 0, 0, %s, %s, %s); mctx.drawImage(im, 0, 0); mctx.restore(); C.changed();" % (_m[0][0], _m[1][1], _m[0][2], _m[1][2]))
a = "await db.doc('chest/mask').set({ asset: up.id, savedAt: new Date().toISOString(), w: C.W, h: C.H });"
assert src.count(a) == 1
src = src.replace(a, "await db.doc('chest/mask').set({ asset: up.id, savedAt: new Date().toISOString(), w: C.W, h: C.H, layout: %s });" % json.dumps(_lp.P['savedAt']))
# 落合 2026-12-04 ("产品展示页面弹出非常卡"): while a product sheet covers the wall, the wall stops drawing (window.DM_PAUSE)
for a, b in [("    if (!visible) return;\n    if (loaded < (MOBILE ? 3 : 10)) return;", "    if (!visible || window.DM_PAUSE) return;\n    if (loaded < (MOBILE ? 3 : 10)) return;"),
             ("    if (!visible || loaded < 2) return;", "    if (!visible || loaded < 2 || window.DM_PAUSE) return;\n    window.DM_CREST_IN = true;   // the crest is drawn: its hint may show (tools/ja_notes.html)")]:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
# 落合 2026-12-04 ("边框收到红线这个位置，红线以下都不要了，宝箱下面直接衔接产品卡片"): the first panel is shorter
# (tools/compact.py, tools/make_compact.py cut the maps and moved the cards' layout). The page's own rows from the bottom
# moulding down move up with it; the layout data (window.DM_L) already comes from the moved layout.
if 'compact' in R:
    import re, sys
    sys.path.insert(0, str(root / 'tools')); import compact as CP
    keep = ('window.DM_L =', 'nudged:', 'for (const [x0, y0, bw, bh, dx0]')   # the saved painting's own record stays as it was
    lines, hits = src.split('\n'), 0
    for i, l in enumerate(lines):
        if any(k in l for k in keep): continue
        l2, n = re.subn(r'(?<![\w.])(1276|1796|2476|1320|1185)(\.0)?(?![\w])', lambda m: str(CP.f(int(m.group(1)))) + (m.group(2) or ''), l)
        lines[i] = l2; hits += n
    src = '\n'.join(lines)
    assert hits >= 25, hits
    RH0, RH1 = 3050, 3050 - CP.D
    for a, b in [('aspect-ratio: 1166 / 3050;', f'aspect-ratio: 1166 / {RH1};'),
                 ('RUB_H = 330', f'RUB_H = {round(CP.f(1320) / 4)}'),
                 # the chest lid's box, in the relief's 0-1 coordinates
                 ('vec2(0.514, 0.7769)) / vec2(0.1863, 0.0427)', f'vec2(0.514, {1 - (1 - 0.7769) * RH0 / RH1:.4f})) / vec2(0.1863, {0.0427 * RH0 / RH1:.4f})'),
                 # a painting saved before the cut recorded its nudge under the frame's row as it was then
                 ("const dx = dx0 - (was[x0 + ',' + y0] || 0);", f"const dx = dx0 - (was[x0 + ',' + y0] || was[x0 + ',' + (y0 + {CP.D})] || 0);"),
                 # 落合's chest outline (saved before the cut) has nothing below the new moulding
                 ('mctx.drawImage(im, 0, 0); mctx.restore(); C.changed();', f'mctx.drawImage(im, 0, 0); mctx.restore(); mctx.clearRect(0, {CP.C0}, C.W, C.H); C.changed();')]:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
# 落合 2026-12-04 (the same): the relief's maps go to the GPU one per frame as they arrive, not all ten in the first frame
# that draws the wall (that one frame took half a second)
a = "const tex = (url, srgb) => { const t = loader.load(url, () => { loaded++; });"
assert src.count(a) == 1
src = src.replace(a, "const upQ = []; let glShown = false;\n  const tex = (url, srgb) => { const t = loader.load(url, () => { upQ.push(t); });")
a = "    if (!visible || window.DM_PAUSE) return;\n    if (loaded < (MOBILE ? 3 : 10)) return;"
assert src.count(a) == 1
# (the canvas is kept out of sight while they go up: a canvas that has only been given pictures shows black, not the paper)
src = src.replace(a, "    if (upQ.length) { const t = upQ.shift(); if (!glShown) canvas.style.visibility = 'hidden'; try { renderer.initTexture(t); } catch (e) {} loaded++; window.DM_LOAD = Math.min(1, loaded / (MOBILE ? 3 : 10)); }   // (also while the wall is out of sight)\n    if (!visible || window.DM_PAUSE) return;\n    if (loaded < (MOBILE ? 3 : 10)) return;\n    if (!glShown) { glShown = true; canvas.style.visibility = ''; window.DM_READY = true; }")
# the gold map is drawn into the cards' paint layer at the relief's size, whatever size the picture is (the phone view
# of the desktop page sends a smaller one)
a = "g.drawImage(im, 0, -PAINT_Y0);"
assert src.count(a) == 1
src = src.replace(a, "g.drawImage(im, 0, -PAINT_Y0, 1166, window.DM_RH);")
# 落合 2026-12-04 (the desktop page stuttered as it loaded on a phone): every picture is decoded off the main thread before
# it is handed to the GPU (three.js would otherwise decode it in the middle of a frame, ~0.5 s for the big maps)
a = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
assert src.count(a) == 1
src = src.replace(a, a + """
<script>
(() => {
  if (!window.THREE || !THREE.ImageLoader) return;
  const load = THREE.ImageLoader.prototype.load;
  // 落合 2026-12-05: the crest is the loading, so its two pictures come first; every other picture the GPU takes waits
  // until they are in (or 6 s at most), instead of sharing a slow connection with them
  const CREST = /(^|\/)logo(_normal)?\.(png|jpg|webp)(\?|$)/, wait = [];
  let open = !document.documentElement.classList.contains('dm-opening'), crestIn = 0;
  const openGate = () => { if (open) return; open = true; document.documentElement.classList.add('dm-paper'); wait.splice(0).forEach(f => f()); };
  if (open) document.documentElement.classList.add('dm-paper'); else setTimeout(openGate, 6000);
  THREE.ImageLoader.prototype.load = function (url, onLoad, onProgress, onError) {
    const run = () => load.call(this, url, img => {
      const go = () => { if (CREST.test(url) && ++crestIn >= 2) openGate(); if (onLoad) onLoad(img); };
      if (img && img.decode) img.decode().then(go, go); else go();
    }, onProgress, onError);
    if (open || CREST.test(url)) return run();
    wait.push(run);
  };
})();
</script>""")
(S / 'choose.html').write_text(src)
head = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
(S / 'choose_preview.html').write_text(head + src + '</body></html>')
print('site/choose.html written')
