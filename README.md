# PPT Design Engineer · v0.4

**先在[在线模板画廊](https://fanghj256.github.io/ppt-design-engineer/)挑风格，再让 AI 把你的讲稿、截图和数据填进现成版式。**
做完用浏览器自动检查排版，最后几处小改动，你可以直接在右侧栏完成。

用 GPT、Claude 或 DeepSeek，都能从同一套版式出发。
比如做产品演示，先挑一套能看清界面细节的模板。AI 会把截图放大，给操作说明留位置，再检查文字有没有压住页码。

## 快速开始

1. 无需下载，直接打开[在线模板画廊](https://fanghj256.github.io/ppt-design-engineer/)，挑一套喜欢的样式，复制主题编号。已有仓库时，也可以离线打开 `gallery/index.html`。
2. 下载并解压完整仓库，保留 `templates/`、`gallery/` 和 `tools/`。看不到 `.agents` 时请开启显示隐藏文件。
3. 在项目里打开 AI 工具，按[安装指南](docs/hosts.md)启用 [ppt-design-engineer](.agents/skills/ppt-design-engineer/)。Claude Code 可将技能文件夹复制到 `.claude/skills/`。
4. 新开对话，把主题编号和允许分享的材料一起发给 AI。可以这样说。

> 用 ppt-design-engineer，选 meridian-light。根据附件里的操作截图，给第一次用这个产品的同事讲 8 分钟。
> 会议室没网，请做离线 HTML。先给我看大纲，再试做一页前后对比和一页界面特写。

**想让 AI 直接做完？** 加一句「模板你选，直接做完」。有学校母版或品牌规范，也可以一并交给它。

## 怎么选交付格式

| 要在哪里用 | 建议交付 |
|---|---|
| 现场用浏览器讲解，想逐步展示操作 | 离线 HTML，支持翻页和交互 |
| 同事还要改文字和表格 | 原生 PowerPoint / WPS 文件（PPTX），说明哪些对象要能编辑 |
| 现场演示，会后发文件 | 两种都要，把关键交互展开成几页静态画面 |

默认先确认主题、逐页大纲和缺少的素材，再拿最难讲的 **1–3 页**做真实样稿。
看过样稿再铺开全套。缺少品牌 Logo 时，AI 会先索取原件。

## 画廊里有什么

内置 6 大布局系列 × 48 套原创 MIT 主题（编号 `01`–`48`）。
打开[在线模板画廊](https://fanghj256.github.io/ppt-design-engineer/)比较同类预览，离线时打开 `gallery/index.html`。也可以运行 `python tools/compose_deck.py --list` 查看全部主题。

| 主要材料 | 布局系列 | 主题 ID 示例 |
|---|---|---|
| 预算和方案对照 | 瑞士网格（8 套） | `swiss-ikb`、`blueprint-ink` |
| 访谈和现场照片 | 人文杂志（9 套） | `editorial-warm`、`aesop-botanical` |
| 产品截图 | 浅色产品展示（8 套） | `meridian-light`、`breeze-sky` |
| 技术流程 | 深色仪表（9 套） | `pulse-radar`、`vercel-prism` |
| 大屏开场 | 高对比海报（8 套） | `tempo-vermilion`、`route-sunshine` |
| 复古界面 | 像素与网点（6 套） | `retro-os-window`、`arcade-nebula` |

模板库 `templates/` 和离线画廊 `gallery/index.html` 独立于 [Skill](.agents/skills/ppt-design-engineer/SKILL.md)。AI 每次只读选中的那一套，把更多空间留给你的材料。在线画廊托管在 GitHub Pages，随主分支的 `gallery/` 目录自动更新。以后还能把同一套模板接入 DeepSeek harness 或 OpenCode 插件。

## 想让现场演示动起来

静态图和分步翻页讲不清时，再挑一个有用的交互。
把下表中的示例链接和自己的材料交给 AI，说清楚观众点一下应该看到什么。

| 想让观众看到什么 | 去哪里找，带什么回来 | 断网或发 PPTX 时 |
| --- | --- | --- |
| 点击图例比较不同地区的销量 | [ECharts](https://echarts.apache.org/examples/zh/index.html) 选图，复制示例链接或图表配置，附上自己的表格和单位 | 用两幅标好重点的图 |
| 转动现成的 3D 场景 | [Spline Community](https://app.spline.design/community) 选可复用的场景，发公开链接或嵌入代码 | 留下正面和侧面图 |
| 镜头转到产品背面，再拆开外壳 | [Three.js](https://threejs.org/examples/) 挑镜头效果，附上自己的模型文件和零件名称 | 按顺序放几张分解图 |
| 封面有缓慢流动的光影 | 从 [Shadertoy](https://www.shadertoy.com/browse) 带回允许改写的代码和纹理，或复制 [Unicorn Studio](https://www.unicorn.studio/dashboard/community) 的嵌入代码 | 选一帧能看清标题的画面 |
| 拖动小球，观察碰撞 | [Matter.js](https://brm.io/matter-js/demo/) 挑实验，说明起始位置、速度和要改变的条件 | 并排展示碰撞前后 |
| 点击开关，看按钮如何响应 | [Rive](https://rive.app/marketplace/) 选 2D 交互动画，附上 `.riv` 文件和要切换的状态 | 展示开关的两种状态 |
| 沿地图逐站讲解行程 | [Mapbox](https://docs.mapbox.com/mapbox-gl-js/example/flyto/) 挑移动效果，附上地点清单和路线顺序 | 用标了序号的路线示意图 |

AI 会先检查素材许可和联网要求，在可修改的部分沿用整套稿的配色与字体，把示例数字换成你的真实数据。缺数据时请先补齐，别让演示数字混进结论。确认大纲时一起定好离线和 PPTX 备选画面。第三方服务可能需要账号或授权，请勿把私密密钥贴进对话。

## 在右侧栏做最后的调整

打开带[编辑器](.agents/skills/ppt-design-engineer/references/editor.md)的静态单文件，按 **E** 改文字、调字号和留白。也可以点选元素或框选区域写批注，复制给 AI 改稿。
**先复制批注，再保存可编辑稿或导出纯放映稿。** 退出编辑会清空临时批注，刷新不会自动保存。

[网页转 PPTX](.agents/skills/ppt-design-engineer/references/pptx-export.md)可保留部分文字、普通图片和简单表格供编辑。复杂画面可能保留为底图，网页交互不会随文件转换。交付前请在实际设备上试放。

## 在本地生成和检查

也可以让 AI 代跑。按[本地准备说明](CONTRIBUTING.md)装好 Python、Node.js、playwright-core 和 Chrome，在完整仓库根目录运行。

```sh
python tools/compose_deck.py --list
python tools/compose_deck.py --theme meridian-light --init output/demo
```

填好内容后，把 `<deck.html>` 换成可信的本地文件路径，如 `output/demo/index.html`。第一条检查页面，第二条检查技能安装目录。

```sh
node .agents/skills/ppt-design-engineer/scripts/validate_deck.cjs <deck.html>
python tools/check_install.py .agents/skills/ppt-design-engineer
```

按页码修复溢出、页脚遮挡、图片缺失和小字，重新检查到零报错，再断网打开成稿试放。
更多示例见[模板速查](.agents/skills/ppt-design-engineer/references/template-guide.md)。

## 社区来源与许可

本项目采用 MIT 许可。首批模板均为原创重写，第三方字体、照片、模型和示例仍按各自许可使用。

设计方法以 [Garden Skills · web-design-engineer](https://github.com/ConardLi/garden-skills/tree/bd5d426380cf7cded41104f271a819be55c6068b/skills/web-design-engineer) 为主。放映组件改编自 [Frontend Slides](https://github.com/zarazhangrui/frontend-slides/blob/9906a34d640d2111f724544cbc50f7f130569ae1/bold-template-pack/deck-stage.js)，加入逐步回退、进度恢复和减少动态效果支持。

中文编辑设计参考[归藏](https://github.com/op7418/guizang-ppt-skill)，分步聚焦参考 [DynamicDecks](https://pjhprojects.github.io/dynamic-decks-skill/#9)，原生对象拆分参考 [PPT Master](https://github.com/hugohe3/ppt-master)，素材与编辑线索来自[大师的 AI 小灶](https://vupyskvyxk.feishu.cn/wiki/IouWw3ihmihAsXkNILdc6DZ2nhc)。这些项目提供方法和案例，未打包其模板或素材。

[MIT 许可证](LICENSE) · [上游版权声明](.agents/skills/ppt-design-engineer/licenses) · [参与开发](CONTRIBUTING.md)
