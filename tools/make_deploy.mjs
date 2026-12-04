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
  if (/\.(jpg|png|json)$/.test(e.name)) fs.copyFileSync(path.join(site, e.name), path.join(out, e.name));
}
console.log('deploy/ written:', fs.readdirSync(out).length, 'entries');
