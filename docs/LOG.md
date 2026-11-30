# 开发日志

格式：日期（新西兰时间）· Artifact 版本号 · 做了什么 · 谁决定的。最新的在最下面。

## 2026-11-28

- **起点**：落合在抖音看到 Wild 的 Athens 页面（week.wild.plus/athens-26，口号"No Work, Only Fun"，即"不谈工作，只管玩"）。调研了它的浮雕 + 金属悬停效果：WebGL 着色器、法线贴图、鼠标拖尾。
- 用落合的 ChatGPT 生成了古典浮雕：宝箱装满咖啡豆，两侧是骑士和女神，穆夏风格。落合认可（`01_relief_chatgpt.webp`）。
- **v1–v2**：第一版网站。修复着色器里的 GLSL 保留字 `active` / `flat`，改用深度图生成法线，做出缎面青铜效果。
- **v3–v4**：用 SAM 分割做遮罩，修了头盔、月桂、卷轴、箱盖支柱。落合指出边缘不齐、颜色太重、过曝、暗部太黑。
- **v5**：落合提供自己的抠图和背景板（`05_cutout_v1`、`06_plate`），遮罩直接用抠图的 alpha，边缘问题解决。
- **v6**：落合要求光泽更明显、更高级 → 加强移动时的光泽。
- **v7–v8**：修鼠标在箱盖上时的过曝 → 落合要求回到上一版的光，只在箱盖中间减弱。
- **品牌命名**：给了带欧洲贵族感、日语好读的名字，落合选定 **Duchesse Moka**（デュシェス・モカ）。

## 2026-11-29

- **v9–v10**：品牌字放进拱门中间，左右对称。做成磨砂金，悬停时浮起、放大、出现影子，跟着鼠标立体倾斜。落合的修改要求：静止时没有影子，影子更虚、更近，碰到字才出现金色，静止时更亮。
- **v11–v13**：打开调参面板，落合亲自调参数；按落合的参数定稿，然后去掉面板。
- **v14**：去掉所有说明文字，做成高级咖啡概念网站。电脑版改成整面浮雕可往下滚动；手机版竖向排列。
- **v15–v17**：手机版改成 iPhone 比例构图。光泽交互试过陀螺仪，又试过点击水波纹，落合最终决定手机版不要浮雕效果，只保留点品牌字的效果。
- **v18–v20**：试了 2 倍、4 倍超分，落合评价"效果太差"，恢复原贴图。
- **v21**：人物和宝箱上移 40 px（落合要求）。
- **v22–v23**：落合拿 Wild 对比，觉得我们的阴影"死"、生硬。原因是统一偏移的贴图投影，没有高度变化、没有交界过渡。改成按浮雕高度计算的柔和投影，加墙面环境光遮蔽（先只做了电脑版）。
- **v24**：落合提供新版人物和宝箱图（`11_cutout_v2`，箱内有月桂花环，地上散落咖啡豆），电脑版和手机版全部换成新图。重新生成深度、法线、遮罩；手机版也换成柔和投影。在本地渲染了电脑版和手机版，没有报错。
- **建仓库**：落合要求之后所有内容同步到 GitHub `nicker446/Duchesse-Moka`，并记录过程、写日志。项目从临时目录搬到 `~/code/duchesse-moka`，加上流水线脚本（`pipeline/build.sh` 一条命令重建全部贴图）、制作文档和这份日志。
- **v25**：落合反馈电脑版构图不协调，人物偏下。原因是换图后，宽屏首屏里头像在画面中间、拱门上方空着，宝箱被切在屏幕外。人物和宝箱整体再上移 50 px（累计 90 px），品牌字跟着上移 50 px（中心 y 300 → 250，BOX cy 20.718% → 17.265%），和宝箱盖的间距不变，离拱门内侧顶部（y≈90）还有约 30 px。重新生成桌面版贴图和柔和投影，手机版不变。本地在 1200×1600 和 1440×820 下渲染过，没有报错。`build.sh` 新增 `DY`、`LOGO_CY` 两个参数。
- **v25 补充**：发现 `site/preview.html` 是 `index.html` 的旧副本，没有自动更新，所以 v25 的本地检查渲染的是旧代码（Logo 还在 y=300）。线上发布的是 `index.html`，不受影响。新增 `tools/make_preview.sh`，每次改完 `index.html` 都重新生成预览。用新预览重新检查 v25，Logo 在 y=250，和宝箱盖、拱门之间都留有空隙。
- **v26**：落合要求鼠标划过咖啡豆时，豆子变成偏古铜的金色。
  - 用 SAM 把豆子单独抠出来（`pipeline/bean_mask_sam.py`）。地上 5 颗按每颗的框分割；箱子里那堆用网格点逐颗分割，只保留单颗豆子大小、椭圆形的结果，排除箱子内壁和箱盖下沿，再把豆子间的缝隙合上。
  - 豆子遮罩跟抠图走同一套摆放流程，存进 `mask.jpg` 的 G 通道（R 仍是浮雕轮廓，JPEG 用 4:4:4 防止通道串色）。
  - 着色器里豆子单独用一套配色：深烘古铜 → 旧金 → 暖金，金属度至少 0.85；人物和宝箱不变。
  - 第一版偏香槟色，又往深、往暖调了一次。本地在 1200×1600 下渲染过鼠标划过豆子的效果，没有报错。
- **涂色工具 v1**：落合要求能自己手动涂色、擦除、调细节。做了单独的工具页「Duchesse Moka 涂色工具」：https://claude.ai/artifact/HnATqdzQ6qK1j2P3cKz9mw
  - 用 `tools/make_editor.py` 从 `site/index.html` 生成 `site/editor.html`，所以渲染和正式网站完全一样（固定电脑版布局）。
  - 两层可涂：「咖啡豆金色」（mask 的 G 通道）和「浮雕光泽区域」（R 通道）。工具有涂色、擦除、预览效果，可以调大小、柔边、力度、放大，支持撤销/重做（15 步）、显示/隐藏遮罩、恢复网站原版。快捷键 B / E / P / [ ] / H / ⌘Z / ⇧⌘Z / ⌘S。
  - 保存时把遮罩 PNG 上传到工具页的素材库，id 写进数据库 `edits/mask`，下次打开自动载入；Claude 读取后用 `tools/apply_mask.py` 写回 `site/mask.jpg`，再发布网站。也可以「下载 PNG」。
  - 本地 Playwright 测过涂、擦、预览、撤销都正常。线上保存这一步要等落合第一次点保存才能验证；发布后数据库是空的，符合预期。
- **v27**：落合在涂色工具里补涂了「咖啡豆金色」层：箱内豆堆左上角的半颗豆、底部豆子之间的缝隙（约 2200 像素）。浮雕光泽层没有改动。原图存为 `assets/masks/mask_painted_2026-11-29.png`，套用到 `site/mask.jpg` 后发布。
- **v28 + 调色台**：落合要求关掉涂色工具，改成调颜色、调质感的地方。
  - 网站着色器里写死的颜色（浮雕暗部 / 高光，咖啡豆三色、金属度、金色起点）都改成 `DEFAULTS` 里的参数。数值换算成十六进制后有极小的取整差，本地渲染对比几乎没有差别。
  - 原来的涂色工具链接改成「Duchesse Moka 调色台」：21 个控件，分浮雕金属、咖啡豆、鼠标笔刷、品牌字四组。可以「按住看原版」对比，也能恢复原版；保存到数据库 `tuning/current`。新增 `tools/apply_tuning.py`，把保存的参数写回网站。
  - 本地测过：改颜色和金属度后效果马上变，没有报错；发布后 `tuning` 是空的，符合预期。保存功能要等落合第一次点保存才能验证。
  - 删除旧文件被安全检查拦下，所以涂色工具的文件没有删，移到了 `tools/archive/`。
- **调色台 v3**：落合要求面板能缩小，不挡视线。面板右上角加了「—」按钮（快捷键 H）：点一下，面板缩成右下角一个半透明的「调色」小按钮；点小按钮或再按 H 就能展开。本地测过缩小、展开和快捷键，都正常。
- **v29**：落合在调色台调好并保存了参数（`assets/tuning/tuning_2026-11-29.json`）。改动只在咖啡豆：暗部 #361d0d → #220e02，主色 #a3692b → #8f5b24，亮部 #f2c473 → #e5b35d，金属度 0.85 → 0.88，金色起点 0.62 → 0.57（金色面积更大）。用 `tools/apply_tuning.py` 写进网站后发布；调色台也重新生成，「原版」就是新参数。本地渲染没有报错。
- 落合决定：调色台一直保留，随时打开、点保存就存好；保存的参数要等落合说了，才由 Claude 同步到网站。
- **v30**：落合说全屏浏览时构图太大，第一屏看不到咖啡豆，希望缩小一点但不能变形。
  - 电脑版浮雕宽度改为 `min(100%, 100dvh × 1086 / 830)`：第一屏正好显示到原图第 830 行（箱里的豆堆刚好露全）；按原比例缩放，左右露出墙面，内容居中，仍可往下滚。窗口窄、高时还是铺满整宽。
  - 两侧墙面和浮雕边缘原本有色差接缝：网页墙色 #e3e0d8 → #ece7e4（取自原图边缘平均色）。
  - 手机版不变。本地在 1764×990、1440×900、1280×1000 和手机 390×844 下渲染过，没有报错（截图 `docs/v30_desktop_fit_1764x990.png`）。调色台同步重新生成（v5）。
- **v31**：落合指出 v30 两侧露出的墙面是纯色，没有纸的肌理，问能不能无缝接上。
  - 新增 `tools/make_wall_side.py`：从原图宝箱下方的空白纸面取纸纹，随机小块用汉宁窗无缝拼合，生成左右两张纸面 `site/wall_l.jpg`、`site/wall_r.jpg`（各 1024 × 1448）。接缝处每一行的亮度都等于浮雕最外一列，往外约 40 像素内过渡成平滑纸色。没有用生图。
  - 中途发现：人物披风一直垂到原图边缘，最外几列有影子；原图最下面 2 行边缘也偏暗。直接横向延伸会拉出横纹，右下角也会发灰，所以改成近处贴边、远处平滑，并排除最外两行。
  - 页面用 `main::before/::after` 把两张纸贴在浮雕两边，按浮雕高度缩放，纸纹颗粒大小一致；手机版不显示；页面没有横向滚动条。
  - 本地在 1764×990（顶部和滚到底部）、1440×900、1280×1000 和手机 390×844 下渲染过，接缝放大看不出来，没有报错（截图 `docs/v31_side_paper_1764x990.png`）。调色台同步（v6）。
  - 删除中间产物 `site/wall_side.jpg` 时被权限拦下，没有绕过，把它移到了不提交的 `build/` 里。
- **v32**：落合选了转场方案「熔金漫墙」，先做手机版。
  - 点品牌字：字变金浮起 → 熔金从字里流出，顺着浮雕往下淌，先到宝箱让豆子亮起来，再铺满整面墙变成古铜色 → 画面推进拱门 → 菜单从字的位置圆形展开，浮雕上的金字滑上去变成菜单标题。全程约 2.9 秒，中途再点一下可以跳过。
  - 菜单页：和浮雕同样的石膏纸面，产品名做成刻进石膏的字，按下时字里填满金色。返回时整段倒放（金液退回字里），手机的返回手势也能用。
  - 菜单里的四个分类是占位内容，等落合给真实产品。电脑版和调色台不受影响。
  - 调整过程：第一版金液前沿发白发糊（跟着走的灯在平墙上照出白斑），人物和宝箱几乎同时变金看不出流动；改成按到达时间逐像素流动、去掉大片高光后才像熔金往下淌。菜单字太淡，加深了。菜单出现时浮雕的字和菜单标题有重影，改成浮雕的字直接滑到标题位置。
  - 本地用手机尺寸（390×844）真点品牌字测过：打开、自动聚焦第一项、`#menu` 地址、点返回后关闭并恢复，全程没有页面报错（唯一一条 404 是浏览器自动请求网站图标）；电脑版菜单不显示。截图 `docs/v32_mobile_menu_transition.jpg`。没有在真手机上测过。
- **v33**：落合看了 v32 的转场，觉得太难看，要求恢复上一个版本。页面文件（`site/index.html`、预览、调色台）恢复到 v31，网站发布为 v33，调色台 v8。v32 的代码留在提交 309ed7a 里，方法说明移到 PROCESS.md 的「放弃方案」。转场方案待重新讨论。
- **锚点**（2026-11-30）：落合指定当前版本为锚点，git 标签 `anchor`（提交 2456843 = 网站 v33 / 调色台 v8）。落合说「回到锚点」时，把页面文件恢复到这个标签并重新发布。
- **v34**：落合想要点品牌字后「弹出」古典的击凸纸卡片，不要背景模糊（觉得像常见 AI 界面，很土），考虑过折纸和扇形发牌。按扇形发牌做了第一版 demo。
  - 卡片图：用落合的 ChatGPT 生成 6 张同一风格的盲压凸纸卡（象牙白棉纸、无墨、侧光、希腊回纹拱框、新艺术风角花、底部空白名牌），分别是阿波罗、阿佛洛狄忒、雅典娜、宙斯、狄俄尼索斯、赫尔墨斯。原图在 `assets/cards/`，`tools/make_cards.py` 缩成 640×960 放进 `site/cards/`。卡上的名字是网页文字（浮雕字效果），不是 AI 生成的字。
  - 动效：点品牌字的字身 → 字变金并浮起（菜单开着时一直保持金色）→ 六张卡从字的中心依次发出，后排先到、正中最后，展开成扇形 → 下方一张同样纸质的小签条显示中文名、烘焙度和风味。背景浮雕保持清晰，只在四角加了很淡的暖色暗角，没有模糊。
  - 操作：左右滑动、点旁边的卡、方向键或滚轮切换；点空白处、右上角 ×、Esc 收起，卡片按相反顺序飞回字里。键盘可以用隐藏的「打开咖啡菜单」按钮打开。
  - 咖啡名和风味是占位文案，等落合给真实产品。
  - 代码：`tools/menu_deck.html`（样式和脚本），`tools/add_menu.py` 把它接到 `site/index.html` 末尾；品牌字脚本加了点击打开和保持金色两处。
  - 本地用 Playwright 在手机（390×844，真点品牌字）和电脑（1440×900，鼠标点品牌字）上测过：打开、切换、Esc 收起都正常，没有页面报错，没有横向滚动。截图 `docs/v34_mobile_card_deal.jpg`（发牌过程 4 帧）和 `docs/v34_desktop_card_fan.jpg`。没有在真手机上测过。网站发布为 v34，调色台同步。
- **v35**：落合看了 v34 说太廉价：卡片从字里直接冒出来没有层次；卡面人像太细太乱，分不清谁是谁；卡片直接摊在主页上很突兀。商量后改成「翻页 + 极简烫金卡」，落合补充：在白色击凸为主的前提下，每张卡用不同的烫金工艺点睛（银、金、玫瑰金等），卡片可以是带花边的异形，要奢侈品的高级感。
  - 翻页：点品牌字，字变金停一拍，整屏浮雕像书页一样从右下角翻起，绕左边书脊翻过去（three.js 透视，纸会弯，纸背是同一种纸并有浮雕的淡淡透印，下面的页面有阴影）。不叠在主页上，也不模糊背景。
  - 菜单页（新的纸 `site/paper.jpg`）：翻到一半时一道光从左扫到右，压出双线拱框、品牌字和「LE PANTHÉON · 众神之饮」；翻完后六张卡依次落下。左上「‹ RETOUR」、Esc 收起，书页翻回来。
  - 卡片：用落合的 ChatGPT 重新生成 6 张（`assets/cards2/`），拱顶花边异形卡，白色击凸纸，每张只有一个大符号，只在符号上烫一种金属：阿波罗竖琴烫金、阿佛洛狄忒扇贝玫瑰金、雅典娜头盔烫银、宙斯闪电古金、狄俄尼索斯葡萄烫铜、赫尔墨斯权杖烫银。抠成透明 WebP（`tools/make_cards2.py`），神名压印在底部名牌里，悬停或选中时有一道光扫过金属。
  - 电脑版六张一排，悬停切换下方说明；手机版一次一张，左右滑动。名称、烘焙度和风味仍是占位文案。
  - 删掉 v34 的卡片图和代码（在提交 66862d3 里还能找到）。
  - 本地 Playwright 测过手机（390×844，真点品牌字）和电脑（1440×900）：打开、滑动/悬停切换、Esc 收起都正常，没有页面报错（唯一的 404 是浏览器请求网站图标），没有横向滚动。另用 `DM_MENU.pose(k)` 定格逐帧检查了翻页形态。截图 `docs/v35_mobile_page_turn.jpg`、`docs/v35_desktop_menu.jpg`。没有在真手机上测过。网站发布为 v35，调色台同步。
- **v36（回到锚点）**：落合看了 v35，说金属效果的意思被理解错了：生图时只要生成白模（白色击凸），金属感要像主页那样，之后在蒙版上用交互效果做出来（鼠标划过或手指点到才显出银、金、玫瑰金）。整体仍不理想，要求回到锚点。`site/` 恢复到标签 `anchor`（与 v33 相同），网站发布为 v36，调色台 v11。v35 的菜单代码删掉（提交 0e461fd 里还在），生成的卡片原图留在 `assets/cards2/`，中间文件移到不提交的 `build/v35/`。
- **v37**：落合设计的交互（电脑版）。点品牌字后：
  1. 一只看不见的「手」从字出发往下走，滑进宝箱里的豆子，豆子变金。
  2. 页面跟着缓缓往下滚，这只手带着光泽一路往下，扫过地上的豆子。
  3. 走到页面底部，卡牌一张张翻上来，叠起后摊成扇形。

  卡牌按落合 v36 的要求重做：生图只生成白模，金属在浏览器里用蒙版和着色器做，鼠标移动时金属上的光跟着走。
  - **看不见的手**
    - 走的是浮雕原来的鼠标拖尾（`DM_RELIEF.drive/release`），所以光泽和真鼠标划过完全一样。
    - 路线是浮雕原图坐标上的一串点，依次经过品牌字、宝箱里的豆堆（来回扫三趟）、宝箱正面、地上的豆子（来回两趟），一直到底；用样条曲线连成平滑路径。全程 7.2 秒，开头和结尾放慢。
    - 页面滚动让这只手保持在屏幕偏上的位置。
    - 手在走的时候，真鼠标不起作用，品牌字保持金色。用户滚轮或按键会打断它，卡牌照常出现。
  - **卡牌区**：浮雕下面新加一屏同样的纸（`site/paper.jpg`，由 `tools/make_paper.py` 生成），上沿用渐变接住浮雕，没有接缝线。用户自己滚到这里也会发牌。
  - **发牌**
    - 六张卡依次从「背面朝上、吊在下面」绕底边翻上来，叠在中间：每张间隔 0.16 秒，翻一次 1.05 秒。
    - 然后从中间向两边摊成扇形。摊开后，金属由一道光从卡底往上扫出来。
    - 缓动借鉴 Sonder：入场 `cubic-bezier(.625,.05,0,1)`，界面 `cubic-bezier(.22,.85,.3,1)`。
  - **卡片素材**
    - ChatGPT 在同一对话里生成 6 张白色击凸正面，加 1 张卡背（菱格纹，中间月桂环绕一颗咖啡豆）。原图在 `assets/cards3/`。
    - `tools/make_cards3.py` 做三件事：抠掉黑底；从纸的明暗推出法线（RGB 通道）；自动圈出中间图案作为烫金蒙版（A 通道）。
    - 个别卡单独调了参数：扇贝放宽、闪电收紧、权杖左右放宽并避开内框。检查图在 `build/cards3_check/`。
  - **金属**
    - 竖琴烫金、扇贝玫瑰金、头盔烫银、闪电烫金、葡萄烫铜、权杖烫银。
    - 着色器按纸的明暗决定金属深浅，再加一盏跟着鼠标的灯（高光和光泽）；卡片也会微微转向鼠标。
    - 鼠标悬停的卡会抬起，下方显示名字和风味（占位文案）。神名压印在名牌里，每张卡在纸上有柔和投影。
  - **手机版不变**：卡牌区不显示，点字仍是原来的效果。
  - **测试**：本地 Playwright 在 1440×900 下真点品牌字，测过整段流程，并悬停了三张卡；1280×1000 和手机 390×844 加载正常。没有页面报错（只有浏览器请求网站图标的 404），也没有横向滚动。截图在 `docs/v37_click_to_cards.jpg`、`docs/v37_cards_foil.jpg`。没有在真机触控板或其他浏览器上测过。网站发布为 v37。
- **v38**：落合指出卡片上烫金的范围参差不齐，要求像钢笔工具那样贴着边描。
  - 原来的蒙版是按「哪里纹理多」估的，边缘离图案的真实轮廓有 5–15 像素，还会把几道闪电、几块叶子之间的空隙连成一片。
  - 试过两种方法都不行：分水岭吸附（纸面毛毡纹理太强，边界跟着纹理跑）和边缘检测（纸纹产生大量假边）。
  - 改用的方法：浮起的图案，受光面比周围纸面亮、背光面比纸面暗，平纸面不亮也不暗。所以先算出每处和周围纸面（41 像素中值）的明暗差，超过阈值的就是图案的轮廓；再把轮廓围住的部分填实，零件之间没被围住的空隙留成纸面。之后整体往里收 2 像素，离开投影、落到图案自己的边上。
  - 最后像钢笔路径那样，沿每条轮廓顺成平滑曲线，用 4 倍超采样填回去，边缘干净、带抗锯齿（`trace()`）。竖琴只补小洞，琴弦后面的大块空白保留为纸面；扇贝、竖琴、葡萄单独降低了阈值，因为它们的受光面太白。
  - 检查图：`docs/v38_foil_outlines.jpg`（六张卡的描边，红线）、`docs/v38_foil_edges_zoom.jpg`（网页里渲染的近景）。
  - 已知不足：图案右下方还包含一窄条投影，渲染成金属后像金属的暗边。网站发布为 v38。
- **v39**：落合看了 v37/v38 的点字动画，提出四处修改。
  1. **隐形鼠标不要左右拐弯**：改成从品牌字中心笔直往下流，像水一样不停留，一路流到卡牌区。以前那串折返的路点全部删掉。速度约 300 像素/秒（4.2–6.8 秒），起步轻、中间匀速、进卡牌时稍缓。页面跟着滚，让它保持在屏幕偏上的位置；它碰到卡牌区上沿时触发发牌。
  2. **豆子从中间往两边展开，并且一直保持**：浮雕着色器新加一个「豆子展开」，不再靠会褪掉的拖尾。
     - 隐形鼠标经过宝箱豆堆（第 705 行）时，金色从它经过的那一点向左右铺开，约 1 秒铺满，前沿有一道亮边，之后永久保持金色。
     - 经过地上的豆子（第 1085 行）时同样处理。
     - 接口是 `DM_RELIEF.openBeans(0|1, x)`。展开期间持续绘制，展开完就停（不额外耗电）。
  3. **卡牌金属过曝**：压低了高光和整体亮度（中间试过压得太暗，银色发灰，又调回到一半）。卡牌和说明文字整体往上挪了约 7% 屏高。
  4. **浮雕外框底边收到豆子下方**：新增 `tools/trim_relief.py`。
     - 在电脑版浮雕第 1195–1335 行之间（豆子以下、外框底边以上的空白纸面）剪掉 140 行，接缝处做 16 行渐变过渡，看不出痕迹。
     - 浮雕底图、法线、蒙版、高度图、左右两侧的纸同步裁剪，浮雕由 1086×1448 变为 1086×1308。剪前的原图备份在 `build/pre_trim/`。
     - 页面里依赖高度的数字都按新高度换算：品牌字的位置和大小、浮雕比例、宝箱盖附近的灯光调暗区。
     - `pipeline/build.sh` 末尾加了这一步；`tools/apply_mask.py` 收到 1448 行的蒙版时会同样裁剪。
     - 手机版不变。
  - 本地 Playwright（1440×900）真点品牌字测过整段流程，1280×1000 和手机 390×844 加载正常，没有页面报错。截图在 `docs/v39_flow_down.jpg`、`docs/v39_beans_open.jpg`、`docs/v39_cards.jpg`。网站发布为 v39。
- **v40（回到锚点）**：落合要求回到锚点。
  - `site/`、`pipeline/build.sh`、`tools/apply_mask.py` 恢复到标签 `anchor`：浮雕回到 1086×1448，外框底边回到原位，没有卡牌区。网站发布为 v40，调色台 v15。
  - v37–v39 的代码删掉了（提交 0b1774f 里还在），白模卡片原图留在 `assets/cards3/`，网站用过的卡片和纸移到不提交的 `build/v39/`。
- **v41**：Luohe left a comment on the artifact: "把这个边框向上移" (move this frame up). Based on the anchor, I brought back only the frame part of v39:
  - `tools/trim_relief.py` takes out the blank paper between the beans and the bottom edge of the frame (desktop rows 1195–1335), so the frame's bottom edge comes up to just below the beans. The relief goes from 1086×1448 to 1086×1308.
  - The numbers in the page are converted to the new height.
  - `pipeline/build.sh` and `tools/apply_mask.py` are updated to match.
  - Nothing else from v37–v39 came back (no clicking the crest to send the hand down, no card area).
  - Tested locally at 1440×900 (top and bottom of the page, hover gold on the crest) and on a 390×844 phone: no page errors, no horizontal scrolling, phone unchanged. Screenshot: `docs/v41_frame_up.jpg`. Site published as v41, tuner as v16.
- **v42**: Luohe left a comment on the artifact: "拉长这个白色的画布，往下拉长" (make the white canvas longer, extend it downwards).
  - New `tools/extend_relief.py` adds 380 rows of the same paper below the desktop relief's bottom edge (1086×1308 → 1086×1688). The frame stays just below the beans.
  - How the new paper is made:
    - Each column starts out the same as the original last row, then eases within about 10 rows into an even paper tone.
    - The grain is patched together from the blank paper between the beans and the frame.
    - The outermost 8 columns are darkened by the image edge, so I replaced them with a normal paper tone (otherwise a dark line would run all the way down).
    - The side paper is extended the same way, and normal / mask / height are filled with flat values.
  - The page's height-dependent numbers (crest, proportions, lid dimming) are converted to 1688. `pipeline/build.sh` runs this step after the trim, and `tools/apply_mask.py` adds the matching blank rows when it imports a mask.
  - Tested locally at 1440×900 (page height 1418 → 1830 px) and on a 390×844 phone: no page errors, phone unchanged. Screenshot: `docs/v42_canvas_longer.jpg`. Site published as v42, tuner as v17.
- **v43**：落合在 v42 的同一条评论下要求「继续往下拉长，给我更多的空间」。`tools/extend_relief.py` 的 EXTRA 从 380 行加到 1210 行（电脑版浮雕 1086×2518），外框以下的纸面约 1.5 屏（1440×900 下整页 1830 → 2730 像素）。页面里依赖高度的数字按 2518 重新换算；`tools/apply_mask.py` 直接读取脚本里的 EXTRA。本地 1440×900 和手机 390×844 测过，没有页面报错，手机版不变。网站发布为 v43，调色台 v18。
- **v44**: Luohe left an artifact comment asking about a rectangular bump in each lower corner (left and right, mirrored), and to get rid of them.
  - **Cause**: inside the frame there are two thin inner-frame lines on each side that used to run down to row 1265. When v41 cut out the blank band, they kept only a short piece below the figures' hems. That piece stops abruptly, so it reads as a raised rectangular strip.
  - **Fix**: new `tools/clean_relief.py` paints out the two areas (left x 88–124, right x 955–990, from just below the hem to the frame corner):
    - Tone: row by row, a straight blend between the paper just to the left and just to the right. Nothing is carried down from above, so the hem's shadow line is not dragged down.
    - Grain: taken from the clean paper added below the frame, and the edges are feathered.
    - normal and mask are filled the same way, so hovering the mouse no longer shows lines or bronze rectangles there.
  - **Detours along the way**:
    - Inpainting dragged the hem's shadow line down.
    - The first piece of paper borrowed for grain sat right against the chest base's shadow line and pasted a dark horizontal line in.
    - The topmost bit of the right strip needed a small patch of its own (to stay clear of the sole).
  - **Pipeline**: `pipeline/build.sh` now runs this step after the extension.
  - **Testing**: Locally at 1440×900, moved the mouse over both spots: no metal shows. Phone 390×844 unchanged, no page errors. Before/after: `docs/v44_corner_stubs_before_after.jpg` (top before, bottom after). Site published as v44, tuner as v19.
- **v45**：落合想看「把浮雕主体（人物、宝箱）的阴影、影子取消掉」的效果。
  - 新增 `tools/unshadow.py`，只处理纸面（mask R < 0.5 的地方），人物和宝箱本身的明暗不动。
  - 做法分三步：
    - 用 13 像素的中值滤波量出纸面在每个位置的亮度（含影子）。外框、拱门这类细刻线比窗口窄，不会被当成影子。
    - 用 121 像素窗口取亮度上沿，再做模糊，估出没有影子时的纸色。
    - 两者相除，把被压暗的地方按比例提亮，最多提亮 1.5 倍，纸纹和刻线的反差保留。
  - 第一版窗口太大（31 像素），影子边缘没被照到的地方也被提亮，豆子和宝箱底部一圈发白。改成 13 像素，并规定结果不超过干净纸色加上原有纸纹，光晕就没了。
  - 流水线顺序：去影子要在生成两侧纸面之前做，这样两侧的纸能和提亮后的浮雕边缘对上。之后照旧裁剪外框、延长画布、修补角落。
  - 本地 1440×900 和手机 390×844 测过，没有报错，手机版不变（手机用的是另一张图，没有去影子）。前后对比：`docs/v45_no_shadows_before_after.jpg`（左为原图，右为去影子后），局部：`docs/v45_no_shadows_zoom.jpg`。网站发布为 v45，调色台 v20。
  - 想恢复影子：删掉 `pipeline/build.sh` 里的 unshadow 那一行重建，或者回到 v44。
- **v46**: Luohe drew a layout for the blank paper below the frame and sent the first figure, Apollo.
  - The sketch is in `assets/figures/layout_sketch_2026-11-30.jpg` and the figure in `assets/figures/apollo.webp`.
  - Layout: four rectangles interlocking like a pinwheel, no frame around each one:
    - Top-left: landscape. Top-right: portrait. Bottom-right: landscape. Bottom-left: portrait.
    - They leave a small square gap in the middle.
    - The whole block is about as wide as the inside of the frame (relief x 118–968) and starts at row 1350 (just below the frame), 780 rows tall.
    - The slots are in `SLOTS` in `tools/place_figures.py`, and the outline sketch is in `docs/v46_layout_slots.jpg`.
  - Apollo goes in the top-left landscape slot, scaled to fit without stretching (426×244 relief pixels, about 460 px wide on a 1440 screen).
  - Approach (`tools/place_figures.py`):
    - Only his brightness is multiplied onto the paper underneath. His image runs cool, and with full colour he came out blue-grey; using brightness only keeps him the same warm plaster as the paper.
    - His silhouette is added to the mask's R channel, so he turns bronze on hover like the figures above.
    - The four beans by his hand are picked out separately and written to G (bean gold).
    - A normal map is derived from his shading, so the light follows the mouse.
  - `pipeline/build.sh` runs this step last. To add the other three figures later, just add a line to `FIGURES`.
  - Tested locally at 1440×900 (still and hover) and on a 390×844 phone: no errors, phone unchanged. Screenshot: `docs/v46_apollo_placed.jpg`. Site published as v46, tuner as v21.
- **v47**: Luohe asked for two things.
  1. **Turn off the hover metal on the figures below for now** (to be replaced later by an editable panel).
     - Added a `METAL = False` switch to `tools/place_figures.py`.
     - The figures' silhouettes and beans are no longer written into the mask; everything below the frame in the mask is 0.
     - Setting it to True restores the v46 behaviour.
  2. **Place the other three figures** (`assets/figures/athena.webp`, `urn_goddess.webp`, `dionysus.webp`). With Apollo they form the pinwheel, all facing the middle:
     - Top-left, landscape: Apollo, facing right.
     - Top-right, portrait: the goddess holding an urn of coffee beans, facing left.
     - Bottom-right, landscape: Athena reclining with an armful of beans, head to the left.
     - Bottom-left, portrait: Dionysus with the scales and wine cup, facing right.
  - **Adjustment**: Dionysus's image is wide. Fitted to the slot width he came out clearly smaller than the urn goddess, so I let his width exceed the slot by 1.2×. His outer edge stays put, and the scales reach a little into the gap in the middle without touching Athena.
  - **Test**: local Playwright at 1440×900 (bottom of the page; mouse over Apollo shows no metal) and on a 390×844 phone. No page errors, phone unchanged.
  - Screenshot: `docs/v47_four_figures.jpg`. Site published as v47, tuner v22.
