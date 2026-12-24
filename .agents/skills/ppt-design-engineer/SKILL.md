---
name: ppt-design-engineer
description: 设计、制作与修改演示稿，用于课堂汇报、答辩、产品展示、可交互 HTML 幻灯片、可编辑 PowerPoint / WPS 文件及 HTML 转 PPTX。可从材料提炼叙事、按参考风格做高保真样稿、设计翻页笔讲解或局部改稿。Use for slide deck design, interactive HTML presentations and native PPTX creation or conversion.
license: MIT
---

# PPT Design Engineer

新稿按下面五步做。只改一页时，沿用原稿，检查相邻页与受影响的结论。
只要建议就给建议。忠实转格式时保留内容和顺序，直接核对转换结果。

## Step 0 · 核对事实与真实素材

通读原稿、附件和讲者备注，确认听众、场合、时长和语言。
只补问会影响结果的问题，和格式选择一起问。

- 核对数字、单位、日期和口径。引文保留出处、归属和必要限定。
- 缺数据就标出缺口，不编数字、引文或看似真实的截图。
- 品牌展示必须有真实 Logo。先找用户原件或官方资源，仍缺就停下索取，不能仿画。
- 区分灵感参考与获准使用的素材。保留来源，未经许可不上传私有材料。

## Step 1 · 选交付格式与模板

新稿未指定格式，先问「你想用浏览器放映，还是用 PowerPoint / WPS 打开，或两种都要？」
收到明确答案就沿用。用户让你决定时，按放映条件和后续编辑需求选，并说明原因。

| 交付物 | 做法 |
|---|---|
| HTML（主力路径） | 先选模板，优先支持离线放映 |
| 原生 PPTX | 按 [PowerPoint 工作流](references/powerpoint.md)制作可编辑对象，沿用指定母版 |
| 两种都要 | 共用事实和页序，为每个交互选定静态画面或拆成连续页 |

请用户打开[在线模板画廊](https://fanghj256.github.io/ppt-design-engineer/)，或离线打开 `gallery/index.html`，选 **1 个主题 ID**。
无法看画廊时，在仓库根目录运行以下命令，按材料推荐少量候选。

```sh
python tools/compose_deck.py --list
```

已有编号就直接用。全权委托时自行选一套，说明它如何容纳最难的一页。
只加载选中的底盘和主题，不把整库样式或预览放入上下文。
有自定义参考图或品牌规范时优先遵循，必要时从[风格配方](references/style-recipes/INDEX.md)选一份补充。

## Step 2 · 排大纲与版式槽位（停顿 1）

先把标题连读一遍，让听众顺着标题看懂结论如何得出。
逐页列一行，HTML 用[版式表](references/template-guide.md)选 `L01`–`L10`，原生稿写母版版式名。

| 页码 | 一句话结论 | 真实素材与出处 | 版式 |
|---|---|---|---|
| 示例 | 两个入口都能打开同一份记录 | 用户提供的两张操作截图 | L08 左右对照 |

避免连续三页用同一版式。流程靠顺序，对照靠对齐，细节靠放大。
讲者补充放进备注，页面保留支持结论的证据。

仅在 HTML 中，若静态图或逐步揭示仍讲不清，主动提一个交互建议。
说明点一下会看到什么、断网时怎么讲。按需查[前端资源](references/visual-resources.md)。
图表用 ECharts，三维用 Spline 或 Three.js，光影用 Shadertoy 或 Unicorn Studio，
物理实验用 Matter.js，状态切换用 Rive，地图用 Mapbox。

**停顿 1**　给出选定模板、逐页大纲与版式表、素材清单，等用户确认。
明确授权「直接做完」或全权委托时，两次停顿都改为内部复核。
局部改页、忠实转稿跳过选样。已确认的内容不重复问。

## Step 3 · 套模板做 1–3 页真实样稿 V0（停顿 2）

在仓库根目录用选定 ID 和新输出目录初始化 HTML。

```sh
python tools/compose_deck.py --theme <id> --init <dir>
```

沿用生成的结构，直接往对应槽位填内容，保留每页的 `data-layout`。
优先换版式或拆页，避免从零重写布局 CSS。网页截图和文档一律套 `.shot-frame`。
原生 PPTX 在真实母版上试排。需要双格式时，提前核对哪些对象要能编辑。

先做最难的正文、数据或关键交互页，可带封面。使用真实文字、图片和最终字号。
**停顿 2**　交付能打开的 1–3 页样稿，指出需要判断的取舍，确认后再铺开全稿。

## Step 4 · 扩全稿、跑浏览器体检、交付

沿用通过的样页。需要网页改稿时按[侧栏说明](references/editor.md)启用编辑器。
需要转换时按[导出说明](references/pptx-export.md)标记对象，逐页核对 PPTX。

对最终 HTML 在仓库根目录运行 Chrome 体检。

```sh
node .agents/skills/ppt-design-engineer/scripts/validate_deck.cjs <deck.html>
```

按页码和溢出像素删字、换版式或拆页。修复压页脚、裂图、小字、控制台错误和缺失的版式编号。
重跑全稿直到零报错，再离线试放。无法实测时明确说明缺什么、影响哪些检查。
体检零报错后仍须看实景渲染图，复核上下视觉重心、字族字重层次、孤字与标签遮挡；眉标和行动按钮等可选槽位按需取舍，无用则省。
按[验收清单](references/acceptance.md)分别检查各格式，交付文件、必要素材和打开方式。

## 按需查阅

| 要解决的问题 | 只读对应文档 |
|---|---|
| 主题、槽位、截图代码 | [模板速查](references/template-guide.md) |
| 中文字号、构图、修正溢出 | [设计指南](references/design.md) |
| 侧栏修改与保存 | [编辑器](references/editor.md) |
| 离线翻页与分步 | [HTML 舞台](references/html-stage.md) |
| 网页转办公稿 | [PPTX 导出](references/pptx-export.md) |
| 原生制作与渲染 | [PowerPoint](references/powerpoint.md) |
| 图表、地图、交互 | [前端资源](references/visual-resources.md) |
| 文件复核 | [验收](references/acceptance.md) |
| 模型与视角 | [3D 工作流](references/3d-workflow.md) |
| 翻页笔、批注与局部修改 | [放映与改稿](references/present-edit.md) |
