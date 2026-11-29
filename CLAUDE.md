# Duchesse Moka — 给 Claude 的项目说明

- 这是落合的咖啡品牌概念网站。先读 `README.md`、`docs/PROCESS.md`、`docs/LOG.md`。
- **每次改动都要**：
  1. 在 `docs/LOG.md` 末尾按日期追加一条：做了什么、为什么、谁决定的、Artifact 版本号、验证了什么（没验证的写明没验证）。
  2. 方法或参数变了就同步改 `docs/PROCESS.md`。
  3. 提交并推送到 `origin`（github.com/nicker446/Duchesse-Moka，公开仓库）的 `main` 分支。
- 改网站后同时更新 Artifact：https://claude.ai/artifact/WGym2aWFZPBH62u4S8LrNV （发布 `site/index.html`，root 设为 `site/`，贴图放在 files 里）。
- 落合定下的参数（见 PROCESS.md）不要擅自改；手机版只保留品牌字的点击效果。
- 改完 `site/index.html` 先跑 `tools/make_preview.sh` 再测试。
- 调色台常驻（落合 2026-11-29 决定）。落合在「调色台」保存后，按 docs/PROCESS.md 第 4 节同步到网站；改了 index.html 后要跑 tools/make_tuner.py 并重新发布调色台。
- 本地测试：`cd site && python3 -m http.server 8765`，打开 `preview.html`；`tools/render_test.js` 需要设置 `PLAYWRIGHT_CORE` 和 `CHROME_PATH`。
