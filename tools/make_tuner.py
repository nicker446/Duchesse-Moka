# site/tuner.html = the live site (desktop layout) + a colour and material panel. Rebuild after every edit of index.html.
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'site/index.html').read_text()
for a, b in [
    ("const mq = matchMedia('(max-width: 820px)');", "const mq = { matches: false, addEventListener() {} };"),
    ("@media (max-width: 820px) {", "@media (max-width: 1px) {"),
    ("<title>Duchesse Moka</title>", "<title>Duchesse Moka 调色台</title>"),
]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
s += '\n' + (root / 'tools/tuner_panel.html').read_text()
(root / 'site/tuner.html').write_text(s)
skel = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
(root / 'site/tuner_preview.html').write_text(skel + s + '</body></html>')
print('ok')
