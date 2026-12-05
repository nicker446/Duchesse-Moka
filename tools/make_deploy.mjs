// The public site on Vercel (落合 2026-12-04). Vercel runs this on every push (see vercel.json) and serves deploy/.
// It takes site/choose.html as the home page, as a whole document in Japanese, with the working tools put away:
// the colour tuner and the gold painter open only with ?tune in the address. The pictures are copied as they are.
// Run it by hand to check:  node tools/make_deploy.mjs && cd deploy && python3 -m http.server 8770
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const site = path.join(root, 'site'), out = path.join(root, 'deploy');
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out);

let src = fs.readFileSync(path.join(site, 'choose.html'), 'utf8');
const swap = (a, b) => {
  const n = src.split(a).length - 1;
  if (n !== 1) throw new Error(`expected once, found ${n}: ${a.slice(0, 60)}`);
  src = src.replace(a, b);
};
// the working tools (painter, chest editor) read the full relief for themselves; on the public site only with ?tune
{ const n = src.split("baseIm.src = 'base.jpg';").length - 1; if (n !== 2) throw new Error('tools base.jpg: ' + n); }
src = src.replaceAll("baseIm.src = 'base.jpg';", "if (document.documentElement.classList.contains('tune')) baseIm.src = 'base.jpg';");
// 落合 2026-12-05: the crest shows the page loading, so it reads its light WebP copy (tools/make_phone_view.py)
{ const n = src.split('logo.png').length - 1; if (n !== 4) throw new Error('logo.png: ' + n); }
src = src.replaceAll('logo.png', 'logo.webp');
// its own head comes from here
swap('<meta charset="utf-8">\n<title>Duchesse Moka · 卡牌出场四方案</title>\n', '');
swap('aria-label="Duchesse Moka 石膏浮雕：拱门里刻着品牌字样，骑士与女神守着一只装满咖啡豆的希腊纹宝匣。鼠标划过处会显出金属光泽，碰到字样时字会变成金色并浮起。"',
     'aria-label="Duchesse Moka の石膏レリーフ。アーチの中にブランドの紋章、その下に戦士と女神が珈琲豆を満たしたギリシャ文様の宝箱を守り、四柱の神々がそれぞれひとつの珈琲を表しています。"');
swap('↺ 重新演示</button>', '↺ もう一度</button>');

const title = 'Duchesse Moka デュシェス・モカ ｜ 神々が守る、四つの珈琲';
const desc = '白い石膏のレリーフに刻まれた古代ギリシャの神々が、それぞれひとつの珈琲を物語る、架空のコーヒーブランドのコンセプトサイト。';
const head = `<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>${title}</title>
<meta name="description" content="${desc}">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#ece7e4">
<script>if (/[?&]tune\\b/.test(location.search)) document.documentElement.classList.add('tune');</script>
<style>
:root { color-scheme: light; }
[hidden] { display: none !important; }
html:not(.tune) .tn, html:not(.tune) .tn-pill, html:not(.tune) .chooser, html:not(.tune) .painter { display: none !important; }
.replay { font: 13px/1 var(--ja-mincho, serif) !important; letter-spacing: 0.14em; }
</style>
</head>
<body>
`;
fs.writeFileSync(path.join(out, 'index.html'), head + src + '\n</body>\n</html>\n');
// 落合 2026-12-04: the desktop version on a phone, at /pc. The page is laid out 1440 wide and the phone shows it whole;
// one canvas pixel per CSS pixel is already finer than the phone's screen at that scale, and keeps the canvases small
const pc = head
  .replace('<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
           '<meta name="viewport" content="width=1440">\n<script>try { Object.defineProperty(window, \'devicePixelRatio\', { get: () => 1 }); } catch (e) {}</script>')
  .replace(`<title>${title}</title>`, `<title>${title}（PC版）</title>`);
if (pc === head) throw new Error('pc head not changed');
// a phone held upright is far taller than a desktop screen at 1440 wide: the crest waits in the middle of the first
// desktop-shaped screen (1440 x 900), where the paper is bare, not in the middle of the whole phone screen
const crestAt = 'dy = innerHeight / 2 - (hr.top + wrap.offsetTop + wrap.offsetHeight / 2);';
if (src.split(crestAt).length !== 2) throw new Error('crest placement not found');
const pcSrc = src.replace(crestAt, 'dy = Math.min(innerHeight, innerWidth * 0.625) / 2 - (hr.top + wrap.offsetTop + wrap.offsetHeight / 2);');
fs.writeFileSync(path.join(out, 'pc.html'), pc + pcSrc + '\n</body>\n</html>\n');

// the pictures: everything in site/ but its other pages and the phone mock-up
for (const e of fs.readdirSync(site, { withFileTypes: true })) {
  if (e.isDirectory()) { if (['cards', 'cardtext', 'products', 'wallhead'].includes(e.name)) fs.cpSync(path.join(site, e.name), path.join(out, e.name), { recursive: true }); continue; }
  if (/\.(jpg|png|json|webp)$/.test(e.name)) fs.copyFileSync(path.join(site, e.name), path.join(out, e.name));
}

// 落合 2026-12-04: on a phone the full desktop page was far too heavy ("一进去完全动不了，加载太慢了"). /pc is now a
// shell that shows a desktop screen (1440 x 900) scaled to the phone; inside it, pcv/frame.html is the desktop page drawn
// at 0.75 of its CSS pixels, reading the lighter pictures of site/pc_light/ (tools/make_phone_view.py). The frame sits
// in its own folder, so its pictures are the light ones; everything else it needs is copied beside them (not the
// phone layout's own pictures, which the desktop page never reads).
const pcv = path.join(out, 'pcv');
const phoneOnly = f => /_p(_fx)?\.[a-z]+$/.test(path.basename(f));
fs.mkdirSync(pcv);
for (const e of fs.readdirSync(out, { withFileTypes: true })) {
  if (e.name === 'pcv' || e.name.endsWith('.html') || phoneOnly(e.name)) continue;
  fs.cpSync(path.join(out, e.name), path.join(pcv, e.name), { recursive: true, filter: f => !phoneOnly(f) });
}
fs.cpSync(path.join(site, 'pc_light'), pcv, { recursive: true });
const dprA = "Object.defineProperty(window, 'devicePixelRatio', { get: () => 1 });";
const frame = fs.readFileSync(path.join(out, 'pc.html'), 'utf8');
if (frame.split(dprA).length !== 2 || frame.split('</body>').length !== 2) throw new Error('pc page not as expected');
const shim = fs.readFileSync(path.join(site, 'phone_view/shim.html'), 'utf8');
fs.writeFileSync(path.join(pcv, 'frame.html'), frame.replace(dprA, dprA.replace('=> 1', '=> 0.75')).replace('</body>', shim + '</body>'));
let shell = fs.readFileSync(path.join(site, 'phone_view/index.html'), 'utf8');
const shellSwap = (a, b) => { if (shell.split(a).length !== 2) throw new Error('shell: ' + a); shell = shell.replace(a, b); };
shellSwap('<meta charset="utf-8">', `<!doctype html>\n<html lang="ja">\n<meta charset="utf-8">\n<meta name="description" content="${desc}">\n<meta name="theme-color" content="#f2eeea">`);
shellSwap('<title>Duchesse Moka · 电脑版（手机看）</title>', `<title>${title}（PC版）</title>`);
shellSwap('src="desktop.html" title="Duchesse Moka 电脑版"', 'src="pcv/frame.html" title="Duchesse Moka PC版"');
shellSwap('横过来看画面更大 · 手指按住拖动 = 鼠标移动', '横向きで大きく表示　·　指でなぞると光が動きます');
shellSwap('const TOP = 96;', 'const TOP = 24;');   // no viewer's buttons above it here
fs.writeFileSync(path.join(out, 'pc.html'), shell);
console.log('deploy/ written:', fs.readdirSync(out).length, 'entries');
