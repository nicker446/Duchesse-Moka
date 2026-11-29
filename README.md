# Duchesse Moka

高级咖啡品牌 **Duchesse Moka**（デュシェス・モカ）的概念网站：一整面白色石膏浮雕，鼠标划过时，浮雕底下透出一层哑光的青铜金属光泽；拱门里的品牌字在鼠标碰到时变成磨砂金色，浮起来并跟着鼠标倾斜。

- 电脑版：整面浮雕铺满宽度，可以往下滚动；鼠标划过有金属光泽，碰到字会变成金色并浮起。
- 手机版：按 iPhone 比例做的竖版构图，浮雕是静态的，只有点品牌字有效果。

灵感来自 Wild 的 Athens 页面（week.wild.plus/athens-26），技术是自己实现的（WebGL 着色器 + 法线贴图），没有用对方的代码或素材。

## 目录

| 路径 | 内容 |
|---|---|
| `site/` | 网站本身：`index.html`（页面和着色器）、`preview.html`（本地预览用的外壳）、贴图 |
| `assets/source/` | 原始素材：ChatGPT 生成的浮雕、两版抠图、背景板、品牌字 |
| `pipeline/` | 把抠图变成网站贴图的脚本（深度 → 高度 → 法线 / 遮罩 → 柔和投影） |
| `tools/` | 本地渲染检查脚本（Playwright） |
| `docs/LOG.md` | **开发日志**，每次改动都记在这里 |
| `docs/PROCESS.md` | 制作方法和关键参数 |

## 本地预览

```bash
cd site && python3 -m http.server 8765
```

打开 http://localhost:8765/preview.html（手机效果用浏览器的设备模拟，宽度 ≤ 820px）。

## 换一张浮雕图

```bash
DEPTH_PY=.venv/bin/python pipeline/build.sh assets/source/11_cutout_v2.webp
```

抠图需要是透明底的 PNG/WebP。详见 `docs/PROCESS.md`。
