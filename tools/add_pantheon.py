# site/index.html = the relief page + tools/pantheon.html at its end, plus the small hooks it needs in the relief and crest scripts.
# Safe to rerun: the appended block is replaced, the hooks are only added once.
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / 'site/index.html'; s = p.read_text()
mark = '<!-- ===== the pantheon:'
if mark in s: s = s[:s.index(mark)].rstrip() + '\n'

def hook(a, b):
    global s
    if b in s: return
    assert s.count(a) == 1, a
    s = s.replace(a, b)

# relief: while the unseen hand is at work, the real pointer is ignored; the hand drives the same trail as a mouse
for ev in ('pointerenter', 'pointermove', 'pointerdown'):
    hook(f"host.addEventListener('{ev}', e => {{ ", f"host.addEventListener('{ev}', e => {{ if (window.DM_SEQ) return; ")
hook("host.addEventListener('pointerleave', () => { hovering = false;", "host.addEventListener('pointerleave', () => { if (window.DM_SEQ) return; hovering = false;")
if 'drive(x, y) { move(x, y)' not in s: hook("window.DM_RELIEF = { params, DEFAULTS, apply: applyParams };",
     "window.DM_RELIEF = { params, DEFAULTS, apply: applyParams,\n    drive(x, y) { move(x, y); hovering = true; }, release() { hovering = false; holding = false; } };   // the crest's unseen hand (tools/pantheon.html)")
# crest: a click on the letters sends the hand; the crest stays gold while it goes
hook("  // ---------- crest parameters and their panel ----------",
     """  // a click on the letters sends the unseen hand down the page (tools/pantheon.html)
  host.addEventListener('click', e => {
    const r = wrap.getBoundingClientRect();
    if (!MOBILE && window.DM_ERRAND && onLetters((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height)) window.DM_ERRAND.start();
  });

  // ---------- crest parameters and their panel ----------""")
hook("    gold = ease(gold, hoverT, 6, dt);",
     "    if (window.DM_SEQ) { hoverT = 1; px = 0.5; py = 0.55; inHost = true; }   // gold while the hand is on its way\n    if (!MOBILE) host.style.cursor = hoverT ? 'pointer' : '';\n    gold = ease(gold, hoverT, 6, dt);")
s = s.rstrip() + '\n' + (root / 'tools/pantheon.html').read_text()
p.write_text(s)
print('ok')
