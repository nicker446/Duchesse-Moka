# site/editor.html = the live site (desktop layout) + a mask painter, so painting shows the real gold effect.
import pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'site/index.html').read_text()
reps = [
    # desktop layout only
    ("const mq = matchMedia('(max-width: 820px)');", "const mq = { matches: false, addEventListener() {} };"),
    ("@media (max-width: 820px) {", "@media (max-width: 1px) {"),
    ("<title>Duchesse Moka</title>", "<title>Duchesse Moka 涂色工具</title>"),
    # the mask comes from a canvas the painter writes into
    ("tMask = tex('mask' + SFX + '.jpg');",
     "tMask = (() => { const cv = document.createElement('canvas'); cv.width = 1086; cv.height = 1448; const t = new THREE.CanvasTexture(cv); t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;"
     " window.DM_EDIT = { cv, ctx: cv.getContext('2d'), touch: () => { t.needsUpdate = true; window.DM_DIRTY && window.DM_DIRTY(); }, ready: () => { loaded++; } }; return t; })();"),
    ("let visible = true, introStart = -1, clockT = 0, last = performance.now(), dirty = true, wasIdle = false;",
     "let visible = true, introStart = -1, clockT = 0, last = performance.now(), dirty = true, wasIdle = false;\n  window.DM_DIRTY = () => { dirty = true; };"),
    # while painting, the pointer is a brush, not a lamp
    ("host.addEventListener('pointerenter', e => { move(", "host.addEventListener('pointerenter', e => { if (window.DM_PAINTING) return; move("),
    ("host.addEventListener('pointermove', e => { move(", "host.addEventListener('pointermove', e => { if (window.DM_PAINTING) { hovering = false; return; } move("),
    ("host.addEventListener('pointerdown', e => { holding = true;", "host.addEventListener('pointerdown', e => { if (window.DM_PAINTING) return; holding = true;"),
    ("host.addEventListener('pointermove', track);", "host.addEventListener('pointermove', e => { if (window.DM_PAINTING) { inHost = false; nearT = 0; hoverT = 0; return; } track(e); });"),
    ("host.addEventListener('pointerenter', track);", "host.addEventListener('pointerenter', e => { if (!window.DM_PAINTING) track(e); });"),
    ("host.addEventListener('pointerdown', track);", "host.addEventListener('pointerdown', e => { if (!window.DM_PAINTING) track(e); });"),
]
for a, b in reps:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
s += '\n' + (root / 'tools/editor_panel.html').read_text()
(root / 'site/editor.html').write_text(s)
skel = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
(root / 'site/editor_preview.html').write_text(skel + s + '</body></html>')
print('ok')
