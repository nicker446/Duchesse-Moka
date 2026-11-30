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

def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:70], src.count(old))
    src = src.replace(old, new)

# ---------- page ----------
sub('<title>Duchesse Moka</title>', '<title>Duchesse Moka · 卡牌出场四方案</title>')
sub('background: var(--wall) url("base.jpg") center / cover no-repeat;', 'background: var(--wall) url("base_plain.jpg") center / cover no-repeat;')
sub('</style>', '''
.crest-hot { cursor: pointer !important; }
.chooser { position: fixed; left: 16px; bottom: 16px; z-index: 10; display: flex; flex-direction: column; gap: 2px; align-items: stretch;
  padding: 6px; border-radius: 14px; background: rgba(36, 30, 24, 0.82); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  font: 13px/1 -apple-system, "PingFang SC", system-ui, sans-serif; color: #efe6d8; box-shadow: 0 6px 24px rgba(0,0,0,0.18); }
.chooser span { padding: 6px 10px 4px; opacity: 0.7; white-space: nowrap; font-size: 12px; }
.chooser button { all: unset; cursor: pointer; padding: 7px 10px; border-radius: 9px; white-space: nowrap; }
.chooser button:hover { background: rgba(255, 255, 255, 0.08); }
.chooser button[aria-pressed="true"] { background: #e9d6ae; color: #2a2018; }
.chooser .sep { height: 1px; background: rgba(255,255,255,0.18); margin: 3px 4px; }
@media (max-width: 820px) { .chooser { display: none; } }
</style>''')
sub('</main>', '''</main>
<nav class="chooser" aria-label="卡牌出场方案">
  <span>点金色字 · 卡牌出场</span>
  <button data-m="0">A 光扫显形</button><button data-m="1">B 描框浮起</button><button data-m="2">C 墨晕</button><button data-m="3">D 翻牌</button>
  <i class="sep"></i><button data-r>重播</button>
</nav>''')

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
    uniform float uMode, uInkOn;
    uniform vec2 uInkLight, uTexB, uWH;''')

PANEL = r'''      vec3 base = texture2D(uBase, vUv).rgb;
      vec3 panelAdd = vec3(0.0);
      vec2 pxy = vec2(vUv.x, 1.0 - vUv.y) * uWH;                         // relief pixels, y down
      for (int i = 0; i < 4; i++) {
        vec4 Rc = uRect[i];
        if (vUv.x < Rc.x || vUv.x > Rc.z || vUv.y < Rc.y || vUv.y > Rc.w) continue;
        float p = uProg[i];
        if (uMode > 2.5) { base = texture2D(uPlain, vUv).rgb; continue; }   // D: the cards are drawn on top
        if (p >= 1.0) continue;
        vec3 plain = texture2D(uPlain, vUv).rgb;
        if (p <= 0.0) { base = plain; continue; }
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
          float lvF = 1.1 - 1.4 * smoothstep(0.0, 0.55, p);              // the plaster's surface over the frame, sinking
          float wf = smoothstep(lvF - 0.04, lvF + 0.4, hn);
          float lv = 1.08 - 1.3 * smoothstep(0.26, 0.95, p);             // and over the figure, a little later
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

sub('''      float reveal = max(trail, rip) * maskV;''', '''      float reveal = max(trail, rip) * maskV;
      // the crest was clicked: gold soaks through the pile from the middle outwards (the ink field's red channel)
      float inkGold = 0.0, inkFront = 0.0;
      if (uInkOn > 0.0) {
        float ib = texture2D(uInk, vUv).r + 0.05 * fbm(vUv * ar * 80.0);
        inkGold = smoothstep(0.3, 0.85, ib);
        inkFront = smoothstep(0.04, 0.32, ib) * (1.0 - smoothstep(0.4, 0.85, ib));
        reveal = max(reveal, max(inkGold, inkFront * 0.35) * bean);
      }''')
sub('''      vec2 toLight = (uCursor - vUv) * ar;''', '''      vec2 lightAt = mix(uCursor, uInkLight, max(inkGold, inkFront) * bean * (1.0 - trail));   // gold beans keep their own light
      vec2 toLight = (lightAt - vUv) * ar;''')
sub('''                 + cHigh * front * 0.22 * maskV;                 // the wave front catches a bright edge''', '''                 + cHigh * front * 0.22 * maskV                  // the wave front catches a bright edge
                 - ramp * inkFront * bean * 0.45;                 // the soaking edge: deeper and wetter, before it turns gold''')
sub('''      vec3 col = mix(base, lit, reveal);''', '''      vec3 col = mix(base, lit, reveal) + panelAdd;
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
  const tPlain = MOBILE ? tBase : tex('base_plain.jpg'), tFrames = MOBILE ? tBase : tex('base_frames.jpg'), tFx = MOBILE ? tBase : tex('cardfx.jpg');''')
sub('''    if (loaded < 3) return;''', '''    if (loaded < (MOBILE ? 3 : 6)) return;''')
sub('''  let rtB = new THREE.WebGLRenderTarget(TW, TH, rtOpts);''', '''  let rtB = new THREE.WebGLRenderTarget(TW, TH, rtOpts);
  // the ink field: half-float where the GPU can draw into it (smooth washes), bytes otherwise (the growth never stalls)
  const gl2 = renderer.capabilities.isWebGL2;
  const halfOK = gl2 ? !!(renderer.extensions.get('EXT_color_buffer_float') || renderer.extensions.get('EXT_color_buffer_half_float'))
                     : !!(renderer.extensions.get('OES_texture_half_float') && renderer.extensions.get('EXT_color_buffer_half_float'));
  const IW = 360, IH = Math.round(360 / ASPECT);
  const inkOpts = { ...rtOpts, type: halfOK ? THREE.HalfFloatType : THREE.UnsignedByteType };
  let inkA = new THREE.WebGLRenderTarget(IW, IH, inkOpts), inkB = new THREE.WebGLRenderTarget(IW, IH, inkOpts);''')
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
  function clearInk() {
    const cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
    renderer.setClearColor(0x000000, 1);
    [inkA, inkB].forEach(rt => { renderer.setRenderTarget(rt); renderer.clear(); });
    renderer.setRenderTarget(null); renderer.setClearColor(cc, ca);
  }''')
sub('''      uBeanDeep: { value: new THREE.Color() }, uBeanMid: { value: new THREE.Color() }, uBeanHigh: { value: new THREE.Color() }, uBeanMetal: { value: 0.85 }, uBeanGold: { value: 0.62 },
    },''', f'''      uBeanDeep: {{ value: new THREE.Color() }}, uBeanMid: {{ value: new THREE.Color() }}, uBeanHigh: {{ value: new THREE.Color() }}, uBeanMetal: {{ value: 0.85 }}, uBeanGold: {{ value: 0.62 }},
      uPlain: {{ value: tPlain }}, uFrames: {{ value: tFrames }}, uFx: {{ value: tFx }}, uInk: {{ value: inkB.texture }},
      uRect: {{ value: {json.dumps(rects_uv)}.map(r => new THREE.Vector4(...r)) }},
      uProg: {{ value: MOBILE ? [1, 1, 1, 1] : [0, 0, 0, 0] }},
      uCard: {{ value: [0, 1, 2, 3].map(() => new THREE.Vector4(180, 0, 0, 0)) }},
      uCardPx: {{ value: {json.dumps([P[n]['px'] for n in ORDER])}.map(r => new THREE.Vector4(...r)) }},
      uMode: {{ value: 0 }}, uInkOn: {{ value: 0 }},
      uInkLight: {{ value: new THREE.Vector2({560 / W:.4f}, {1 - 520 / H:.4f}) }},
      uTexB: {{ value: new THREE.Vector2(1 / {W}, 1 / {H}) }}, uWH: {{ value: new THREE.Vector2({W}, {H}) }},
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
  const SEQ = { mode: +(new URLSearchParams(location.search).get('m') || 0) % 4, t0: -1, start: [-1, -1, -1, -1], prog: [0, 0, 0, 0], inkUntil: -1 };
  const DUR = [2.9, 3.6, 4.4, 2.1];                                  // seconds per panel, per scheme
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
    SEQ.t0 = -1; SEQ.start = [-1, -1, -1, -1]; SEQ.prog = [0, 0, 0, 0]; SEQ.inkUntil = -1;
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
    mainMat.uniforms.uInkOn.value = 1;
    inkMat.uniforms.uSrcB.value.set(@INKO@, 1);
    SEQ.inkUntil = clockT + 9;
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
      if (t - SEQ.t0 > 0.8) inkMat.uniforms.uSrcB.value.z = 0;      // the drop is in; the field carries on by itself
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
      if (top < innerHeight * 0.72 && (SEQ.t0 < 0 || t - SEQ.t0 > 2.5)) SEQ.start[i] = t;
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
  window.DM_SEQ = { begin, reset, setMode, get mode() { return SEQ.mode; }, get t() { return SEQ.t0 < 0 ? -1 : clockT - SEQ.t0; } };
'''
SEQ = (SEQ.replace('@NAMES@', json.dumps(ORDER)).replace('@CARD_VERT@', CARD_VERT).replace('@CARD_FRAG@', CARD_FRAG)
       .replace('@W@', str(W)).replace('@H@', str(H)).replace('@APOLLO_TOP@', f"{P['apollo']['px'][1] / H:.6f}")
       .replace('@SRCS@', json.dumps([[round(a, 5), round(b, 5)] for a, b in srcs]))
       .replace('@INKO@', f'{578 / W:.4f}, {1 - 760 / H:.4f}'))
sub('''  // ---------- loop ----------''', SEQ + '''
  // ---------- loop ----------''')
sub('''    prev.copy(cur);
    cur.lerp(target, 1 - Math.exp(-18 * dt));''', '''    const seqBusy = !MOBILE && stepSeq(dt);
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
    const btns = [...document.querySelectorAll('.chooser [data-m]')];
    const mark = () => btns.forEach(b => b.setAttribute('aria-pressed', +b.dataset.m === SEQ.mode ? 'true' : 'false'));
    btns.forEach(b => b.addEventListener('click', () => { setMode(+b.dataset.m); mark(); }));
    document.querySelector('.chooser [data-r]').addEventListener('click', () => { reset(); setTimeout(begin, 800); });
    mark();
  }''')

# ---------- crest: a click on the letters starts it, and the crest gives a little under it ----------
sub('''    host.addEventListener('pointerleave', () => { inHost = false; nearT = 0; hoverT = 0; });''', '''    host.addEventListener('pointerleave', () => { inHost = false; nearT = 0; hoverT = 0; host.classList.remove('crest-hot'); });
    host.addEventListener('pointermove', () => host.classList.toggle('crest-hot', onLetters(px, py)));
    host.addEventListener('click', e => { track(e); if (onLetters(px, py) && window.DM_SEQ) { pressAt = performance.now(); window.DM_SEQ.begin(); } });''')
sub('''  let inHost = false, px = 0.5, py = 0.5, nearT = 0, hoverT = 0;''', '''  let inHost = false, px = 0.5, py = 0.5, nearT = 0, hoverT = 0, pressAt = -1e9;''')
sub('''    crest.style.transform = `translateY(${(-CP.lift * lift).toFixed(2)}%) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) scale(${(1 + CP.grow * lift).toFixed(4)})`;''',
    '''    const pk = Math.min((now - pressAt) / 520, 1), press = pk < 1 ? Math.sin(Math.PI * pk) * Math.exp(-pk * 2.2) : 0;   // pressed in, springs back
    crest.style.transform = `translateY(${(-CP.lift * lift * (1 - press)).toFixed(2)}%) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) scale(${(1 + CP.grow * lift - 0.05 * press).toFixed(4)})`;''')

(S / 'choose.html').write_text(src)
head = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
(S / 'choose_preview.html').write_text(head + src + '</body></html>')
print('site/choose.html written')
