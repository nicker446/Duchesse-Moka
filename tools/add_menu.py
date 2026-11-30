# site/index.html = the relief page + tools/menu_deck.html at its end. Rerun after editing menu_deck.html.
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / 'site/index.html'; s = p.read_text()
mark = '<!-- ===== the menu:'
if mark in s: s = s[:s.index(mark)]
p.write_text(s.rstrip() + '\n' + (root / 'tools/menu_deck.html').read_text())
print('ok')
