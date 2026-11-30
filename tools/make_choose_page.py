# Builds site/choose.html: the homepage plus the crest-click sequence, with four ways for the panels ("cards") to appear,
# switchable from a small bar at the bottom (落合 2026-11-30: design four, let me choose). The homepage itself is untouched.
# Sequence: click the gold letters -> the beans turn gold, spreading like ink in water from the middle of the pile ->
# the page glides down until the Apollo panel sits at the top of the screen -> the panels appear (scheme A/B/C/D).
# Panels not yet shown also appear when scrolled to by hand. Desktop only; phones keep the homepage behaviour.
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
S = root / 'site'
src = (S / 'index.html').read_text()
R = json.loads((S / 'cards/rects.json').read_text())
W, H, P = R['W'], R['H'], R['panels']
ORDER = ['apollo', 'dionysus', 'urn_goddess', 'athena']

def sub(old, new, count=1):
    global src
    assert src.count(old) == count, (old[:60], src.count(old))
    src = src.replace(old, new)

# ---------- page: blank paper below the frame until the panels appear; the cards layer; the chooser ----------
sub('<title>Duchesse Moka</title>', '<title>Duchesse Moka · 卡牌出场四方案</title>')
sub('background: var(--wall) url("base.jpg") center / cover no-repeat;', 'background: var(--wall) url("base_plain.jpg") center / cover no-repeat;')
sub('</style>', '''
/* scheme D: each panel is a card that turns over */
.cards { position: absolute; inset: 0; pointer-events: none; display: none; }
.cards.on { display: block; }
.card { position: absolute; perspective: 1600px; }
.card .shade { position: absolute; inset: 4%; border-radius: 6px; background: rgb(92, 72, 50); opacity: 0; will-change: transform, opacity, filter; }
.card .flip { position: absolute; inset: 0; transform-style: preserve-3d; will-change: transform; }
.card img { position: absolute; inset: 0; width: 100%; height: 100%; display: block; backface-visibility: hidden; -webkit-backface-visibility: hidden; }
.card img.back { transform: rotateY(180deg); }
.crest-hot { cursor: pointer !important; }
/* the chooser */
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
cards_html = '\n'.join(
    f'      <div class="card" data-i="{i}" style="left:{P[n]["pct"][0]}%;top:{P[n]["pct"][1]}%;width:{P[n]["pct"][2]}%;height:{P[n]["pct"][3]}%">'
    f'<div class="shade"></div><div class="flip"><img class="front" src="cards/{n}_front.jpg" alt=""><img class="back" src="cards/{n}_back.jpg" alt=""></div></div>'
    for i, n in enumerate(ORDER))
sub('''    <canvas id="gl"></canvas>''', f'''    <canvas id="gl"></canvas>
    <div class="cards" id="cards" aria-hidden="true">
{cards_html}
    </div>''')
sub('</main>', '''</main>
<nav class="chooser" aria-label="卡牌出场方案">
  <span>点金色字 · 卡牌出场</span>
  <button data-m="0">A 光扫显形</button><button data-m="1">B 描框浮起</button><button data-m="2">C 墨晕</button><button data-m="3">D 翻牌</button>
  <i class="sep"></i><button data-r>重播</button>
</nav>''')

# ---------- relief shader: blank / frames / full panels, ink-gold beans ----------
sub('''    uniform sampler2D uBase, uNormal, uMask, uTrail;''', '''    uniform sampler2D uBase, uNormal, uMask, uTrail, uPlain, uFrames;
    uniform vec4 uRect[4];       // panels in uv: x0, y0, x1, y1 (y up)
    uniform vec3 uOrig[4];       // scheme C: where the ink starts in each panel, and the radius that covers it
    uniform float uProg[4];      // 0 = not there yet, 1 = shown
    uniform float uMode, uInk;   // scheme 0..3; ink radius on the beans (< 0: not started)
    uniform vec2 uInkO, uInkLight, uTexB;''')
sub('''      vec3 base = texture2D(uBase, vUv).rgb;
      // trail softened''', '''      vec3 base = texture2D(uBase, vUv).rgb;
      vec3 cardLight = vec3(0.0);
      for (int i = 0; i < 4; i++) {
        vec4 Rc = uRect[i];
        if (vUv.x < Rc.x || vUv.x > Rc.z || vUv.y < Rc.y || vUv.y > Rc.w) continue;
        float p = uProg[i];
        vec3 plain = texture2D(uPlain, vUv).rgb;
        if (p <= 0.0) { base = plain; continue; }
        if (p >= 1.0) continue;
        vec2 q = (vUv - Rc.xy) / (Rc.zw - Rc.xy);                     // 0..1 across the panel, y up
        vec2 size = (Rc.zw - Rc.xy) * vec2(uAspect, 1.0);
        if (uMode < 0.5) {
          // A: a raking band of warm light crosses the panel; the carving is there behind it
          float diag = (q.x * size.x + (1.0 - q.y) * size.y * 0.6) / (size.x + size.y * 0.6);
          diag += 0.012 * fbm(vUv * 30.0);
          float b = mix(-0.2, 1.25, p);
          float shown = smoothstep(b + 0.015, b - 0.16, diag);
          base = mix(plain, base, shown);
          float band = exp(-pow((diag - b + 0.05) / 0.085, 2.0));
          // the carving's own relief from its light and shade: edges facing the band catch it
          float l0 = dot(texture2D(uBase, vUv).rgb, vec3(0.333));
          float lx = dot(texture2D(uBase, vUv + vec2(uTexB.x * 2.0, 0.0)).rgb, vec3(0.333)) - l0;
          float ly = dot(texture2D(uBase, vUv + vec2(0.0, uTexB.y * 2.0)).rgb, vec3(0.333)) - l0;
          float edge = clamp((lx - ly) * 9.0, 0.0, 1.0);
          float carved = clamp((dot(plain, vec3(0.333)) - l0) * 8.0 + 0.3, 0.0, 1.0);
          cardLight += vec3(1.0, 0.9, 0.72) * band * (0.07 + 0.35 * edge * carved) * shown;
        } else if (uMode < 1.5) {
          // B: the frame draws itself from the top middle round to the bottom, then the figure rises out of the paper
          vec2 ps = q * size;
          float top = abs(ps.x - size.x * 0.5), side = min(ps.x, size.x - ps.x), bot = min(ps.y, size.y - ps.y);
          float s;
          float dT = size.y - ps.y, dB = ps.y, dS = side;
          if (dT <= dS && dT <= dB) s = top;
          else if (dS <= dB) s = size.x * 0.5 + (size.y - ps.y);
          else s = size.x * 0.5 + size.y + (size.x * 0.5 - top);
          s /= (size.x + size.y);
          float pf = smoothstep(0.0, 0.5, p);
          float fr = smoothstep(s - 0.005, s + 0.025, pf * 1.03);       // drawn once the stroke has passed this point
          vec3 frames = texture2D(uFrames, vUv).rgb;
          vec3 b0 = mix(plain, frames, fr);
          float c = smoothstep(0.38, 1.0, p); c = c * c * (3.0 - 2.0 * c);
          vec2 ctr = (Rc.xy + Rc.zw) * 0.5;
          vec2 uvS = ctr + (vUv - ctr) / (1.0 + 0.05 * (1.0 - c));
          float r = (1.0 - c) * 3.5;
          vec3 fig = vec3(0.0);
          for (int k = 0; k < 5; k++) {
            vec2 o = k == 0 ? vec2(0.0) : vec2(k == 1 ? 1.0 : k == 2 ? -1.0 : 0.0, k == 3 ? 1.0 : k == 4 ? -1.0 : 0.0);
            vec2 u2 = uvS + o * uTexB * r;
            fig += texture2D(uBase, u2).rgb - texture2D(uFrames, u2).rgb;
          }
          base = b0 + fig / 5.0 * c;
        } else if (uMode < 2.5) {
          // C: the carving spreads out of one point like ink in water, a gold wash running at its edge
          vec3 o = uOrig[i];
          float d = length((vUv - o.xy) * vec2(uAspect, 1.0)) / o.z;
          d += 0.07 * fbm(vUv * 11.0 + vec2(2.0, 7.0)) + 0.025 * fbm(vUv * 34.0);
          float Rr = p * 1.12;
          float shown = smoothstep(Rr, Rr - 0.12, d);
          base = mix(plain, base, shown);
          float fig = clamp((dot(plain - base, vec3(0.333))) * 7.0, 0.0, 1.0);
          float wash = exp(-pow((d - Rr + 0.06) / 0.06, 2.0)) * (1.0 - smoothstep(0.75, 1.0, p));
          vec3 wet = base * vec3(0.87, 0.81, 0.72);                       // damp, warm ink tone on the carving, barely on the paper
          base = mix(base, wet, wash * (0.1 + 0.75 * fig));
        } else {
          base = plain;                                                 // D: the cards are their own layer
        }
      }
      if (uMode > 2.5) {
        for (int i = 0; i < 4; i++) {
          vec4 Rc = uRect[i];
          if (vUv.x >= Rc.x && vUv.x <= Rc.z && vUv.y >= Rc.y && vUv.y <= Rc.w) base = texture2D(uPlain, vUv).rgb;
        }
      }
      // trail softened''')
sub('''      float reveal = max(trail, rip) * maskV;''', '''      float reveal = max(trail, rip) * maskV;
      // the crest was clicked: the beans turn gold from the middle of the pile outwards, like ink spreading in water
      float inkGold = 0.0, inkFront = 0.0;
      if (uInk > 0.0) {
        vec2 w = vec2(fbm(vUv * 7.0 + vec2(1.3, 4.1)), fbm(vUv * 7.0 + vec2(8.2, 2.6)));      // ink does not spread in circles
        float d = length((vUv + w * 0.018 - uInkO) * ar);
        d += 0.035 * fbm(vUv * 10.0 + w * 2.0) + 0.012 * fbm(vUv * 38.0 + 5.0);
        float core = smoothstep(uInk, uInk - 0.05, d);
        float halo = smoothstep(uInk + 0.05, uInk - 0.01, d);
        inkGold = max(core, 0.4 * halo);
        inkFront = halo - core;
        reveal = max(reveal, inkGold * bean);
      }''')
sub('''      vec2 toLight = (uCursor - vUv) * ar;''', '''      vec2 lightAt = mix(uCursor, uInkLight, inkGold * bean * (1.0 - trail));   // gold beans keep their own light
      vec2 toLight = (lightAt - vUv) * ar;''')
sub('''                 + cHigh * front * 0.22 * maskV;                 // the wave front catches a bright edge''', '''                 + cHigh * front * 0.22 * maskV                  // the wave front catches a bright edge
                 - ramp * inkFront * bean * 0.35;                 // ink: the spreading edge is a deeper, wetter tone''')
sub('''      vec3 col = mix(base, lit, reveal);''', '''      vec3 col = mix(base, lit, reveal) + cardLight;''')

# ---------- relief script: textures, uniforms, the sequence ----------
rects_uv = [[P[n]['px'][0] / W, 1 - (P[n]['px'][1] + P[n]['px'][3]) / H, (P[n]['px'][0] + P[n]['px'][2]) / W, 1 - P[n]['px'][1] / H] for n in ORDER]
def orig(n):
    fx, fy, fw, fh = P[n]['fig']; x0, y0, bw, bh = P[n]['px']
    ox, oy = fx + fw * 0.5, fy + fh * 0.45                                # ink starts in the middle of the figure
    far = max(((cx - ox) ** 2 + (cy - oy) ** 2) ** 0.5 for cx in (x0, x0 + bw) for cy in (y0, y0 + bh))
    return [ox / W, 1 - oy / H, far / H]
sub('''  const tBase = tex('base' + SFX + '.jpg'), tNormal = tex('normal' + SFX + '.jpg'), tMask = tex('mask' + SFX + '.jpg');''',
    '''  const tBase = tex('base' + SFX + '.jpg'), tNormal = tex('normal' + SFX + '.jpg'), tMask = tex('mask' + SFX + '.jpg');
  const tPlain = MOBILE ? tBase : tex('base_plain.jpg'), tFrames = MOBILE ? tBase : tex('base_frames.jpg');''')
sub('''    if (loaded < 3) return;''', '''    if (loaded < (MOBILE ? 3 : 5)) return;''')
sub('''      uBeanDeep: { value: new THREE.Color() }, uBeanMid: { value: new THREE.Color() }, uBeanHigh: { value: new THREE.Color() }, uBeanMetal: { value: 0.85 }, uBeanGold: { value: 0.62 },
    },''', f'''      uBeanDeep: {{ value: new THREE.Color() }}, uBeanMid: {{ value: new THREE.Color() }}, uBeanHigh: {{ value: new THREE.Color() }}, uBeanMetal: {{ value: 0.85 }}, uBeanGold: {{ value: 0.62 }},
      uPlain: {{ value: tPlain }}, uFrames: {{ value: tFrames }},
      uRect: {{ value: {json.dumps(rects_uv)}.map(r => new THREE.Vector4(...r)) }},
      uOrig: {{ value: {json.dumps([orig(n) for n in ORDER])}.map(o => new THREE.Vector3(...o)) }},
      uProg: {{ value: MOBILE ? [1, 1, 1, 1] : [0, 0, 0, 0] }}, uMode: {{ value: 0 }}, uInk: {{ value: -1 }},
      uInkO: {{ value: new THREE.Vector2({578 / W:.4f}, {1 - 760 / H:.4f}) }}, uInkLight: {{ value: new THREE.Vector2({560 / W:.4f}, {1 - 520 / H:.4f}) }},
      uTexB: {{ value: new THREE.Vector2(1 / {W}, 1 / {H}) }},
    }},''')

seq = '''
  // ---------- the crest-click sequence (desktop) ----------
  const SEQ = { mode: +(new URLSearchParams(location.search).get('m') || 0) % 4, t0: -1, start: [-1, -1, -1, -1], prog: [0, 0, 0, 0] };
  const DUR = [1.7, 2.3, 2.1, 1.25];                                  // seconds per panel, per scheme
  const cardsEl = document.getElementById('cards');
  const cardEls = [...document.querySelectorAll('.card')];
  const PANEL_TOP = @APOLLO_TOP@;                                  // the Apollo panel's top, as a share of the relief's height
  let scrollAnim = null;
  const easeIO = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const easeOut = t => 1 - Math.pow(1 - t, 3);
  function setMode(m) {
    SEQ.mode = m; mainMat.uniforms.uMode.value = m;
    cardsEl.classList.toggle('on', m === 3);
    reset();
  }
  function reset() {
    SEQ.t0 = -1; SEQ.start = [-1, -1, -1, -1]; SEQ.prog = [0, 0, 0, 0];
    mainMat.uniforms.uInk.value = -1;
    scrollAnim = null;
    window.scrollTo(0, 0);
    drawCards(); dirty = true;
  }
  function begin() {
    if (MOBILE || SEQ.t0 >= 0) return;
    SEQ.t0 = clockT;
    const r = host.getBoundingClientRect();
    const target = scrollY + r.top + r.height * PANEL_TOP - 14;
    scrollAnim = { from: scrollY, to: Math.min(target, document.documentElement.scrollHeight - innerHeight), at: clockT + 0.75, dur: reduceMotion ? 0.01 : 2.6 };
    dirty = true;
  }
  addEventListener('wheel', () => { scrollAnim = null; }, { passive: true });
  addEventListener('touchstart', () => { scrollAnim = null; }, { passive: true });
  function drawCards() {
    if (SEQ.mode !== 3) return;
    cardEls.forEach((el, i) => {
      const p = SEQ.prog[i], e = easeIO(p), up = Math.sin(Math.PI * Math.min(p, 1)), ang = 180 * (1 - e);
      el.querySelector('.flip').style.transform = `translateZ(${(up * 60).toFixed(1)}px) rotateY(${ang.toFixed(2)}deg)`;
      // the card's shadow on the wall: as wide as the card looks from the front, softer the higher it is
      const sh = el.querySelector('.shade'), w = Math.abs(Math.cos(ang * Math.PI / 180));
      sh.style.opacity = (up * 0.16).toFixed(3);
      sh.style.filter = `blur(${(10 + up * 18).toFixed(1)}px)`;
      sh.style.transform = `translate(${(up * 6).toFixed(1)}px, ${(up * 16).toFixed(1)}px) scaleX(${Math.max(w, 0.04).toFixed(3)})`;
    });
  }
  function stepSeq() {
    let busy = false;
    const t = clockT;
    if (SEQ.t0 >= 0) {
      const k = Math.min(Math.max((t - SEQ.t0 - 0.1) / 3.0, 0), 1);
      mainMat.uniforms.uInk.value = reduceMotion ? 0.3 : 0.001 + Math.pow(k, 0.75) * 0.27;   // quick at first, then slowing, like a drop of ink
      busy = busy || k < 1;
      // the first three panels come in as the page settles; the Athena panel waits until it is on screen
      [2.35, 2.8, 3.05].forEach((d, i) => { if (SEQ.start[i] < 0 && t - SEQ.t0 >= d) SEQ.start[i] = t; });
    }
    if (scrollAnim) {
      const a = scrollAnim, k = Math.min(Math.max((t - a.at) / a.dur, 0), 1);
      if (t >= a.at) window.scrollTo(0, a.from + (a.to - a.from) * easeIO(k));
      if (k >= 1) scrollAnim = null;
      busy = true;
    }
    // panels scrolled to by hand appear too
    const r = host.getBoundingClientRect();
    for (let i = 0; i < 4; i++) {
      if (SEQ.start[i] >= 0) continue;
      const top = r.top + r.height * (1 - mainMat.uniforms.uRect.value[i].w);
      if (top < innerHeight * 0.78 && (SEQ.t0 < 0 || t - SEQ.t0 > 3.0)) SEQ.start[i] = t;
    }
    for (let i = 0; i < 4; i++) {
      const s = SEQ.start[i];
      const p = s < 0 ? 0 : reduceMotion ? 1 : Math.min((t - s) / DUR[SEQ.mode], 1);
      if (p !== SEQ.prog[i]) busy = true;
      SEQ.prog[i] = p;
      mainMat.uniforms.uProg.value[i] = p;
    }
    if (busy) { dirty = true; drawCards(); }
    return busy;
  }
  window.DM_SEQ = { begin, reset, setMode, get mode() { return SEQ.mode; }, get t() { return SEQ.t0 < 0 ? -1 : clockT - SEQ.t0; } };
'''
apollo_top = P['apollo']['px'][1] / H
sub('''  // ---------- loop ----------''', seq.replace('@APOLLO_TOP@', f'{apollo_top:.6f}') + '''
  // ---------- loop ----------''')
sub('''    prev.copy(cur);
    cur.lerp(target, 1 - Math.exp(-18 * dt));''', '''    const seqBusy = !MOBILE && stepSeq();
    prev.copy(cur);
    cur.lerp(target, 1 - Math.exp(-18 * dt));''')
sub('''    const settled = idle && !introRunning && !dirty;''', '''    const settled = idle && !introRunning && !dirty && !seqBusy;''')
sub('''  window.DM_RELIEF = { params, DEFAULTS, apply: applyParams };''', '''  window.DM_RELIEF = { params, DEFAULTS, apply: applyParams };
  if (!MOBILE) {
    mainMat.uniforms.uMode.value = SEQ.mode; cardsEl.classList.toggle('on', SEQ.mode === 3); drawCards();
    // the chooser
    const btns = [...document.querySelectorAll('.chooser [data-m]')];
    const mark = () => btns.forEach(b => b.setAttribute('aria-pressed', +b.dataset.m === SEQ.mode ? 'true' : 'false'));
    btns.forEach(b => b.addEventListener('click', () => { setMode(+b.dataset.m); mark(); }));
    document.querySelector('.chooser [data-r]').addEventListener('click', () => { reset(); setTimeout(begin, 700); });
    mark();
  }''')

# ---------- crest: a click on the letters starts it ----------
sub('''    host.addEventListener('pointerleave', () => { inHost = false; nearT = 0; hoverT = 0; });''', '''    host.addEventListener('pointerleave', () => { inHost = false; nearT = 0; hoverT = 0; host.classList.remove('crest-hot'); });
    host.addEventListener('pointermove', () => host.classList.toggle('crest-hot', onLetters(px, py)));
    host.addEventListener('click', e => { track(e); if (onLetters(px, py) && window.DM_SEQ) window.DM_SEQ.begin(); });''')

(S / 'choose.html').write_text(src)
head = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
(S / 'choose_preview.html').write_text(head + src + '</body></html>')
print('site/choose.html written')
