# Copy values saved in the tuner (db doc tuning/current, read with ArtifactData and saved as JSON) into site/index.html.
# Usage: python3 tools/apply_tuning.py tuning.json
import sys, json, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
doc = json.load(open(sys.argv[1])); doc = doc.get('data', doc)
p = root / 'site/index.html'; s = p.read_text()
def put(block_name, values):
    global s
    m = re.search(r'const ' + block_name + r' = \{(.*?)\};', s, re.S); assert m, block_name
    body = m.group(1)
    for k, v in values.items():
        val = f"'{v}'" if isinstance(v, str) else repr(round(float(v), 3))
        if isinstance(v, str): assert re.fullmatch(r'#[0-9a-fA-F]{6}', v), (k, v)
        body, n = re.subn(r'(\b' + re.escape(k) + r':\s*)([^,\n}]+)', lambda mm: mm.group(1) + val, body, count=1)
        assert n == 1, k
    s = s[:m.start(1)] + body + s[m.end(1):]
put('DEFAULTS', doc.get('relief', {})); put('CP_DEFAULTS', doc.get('crest', {}))
p.write_text(s); print('site/index.html updated')
