# PPT Design Engineer

给 AI 编程助手（Codex、Claude Code、OpenCode 等）准备的演示稿工作流与独立模板库。
先看画廊挑风格，再把你的讲稿、截图和数据填进现成版式里——不管用 GPT、Claude 还是 DeepSeek，都能稳稳做出能直接上台的演示稿。

**[打开在线模板画廊（48 套）](https://fanghj256.github.io/ppt-design-engineer/)** · [快速上手](#快速上手) · [安装指南](docs/hosts.md) · [MIT 许可](LICENSE)

![Meridian Light 模板四页预览](gallery/previews/meridian-light.jpg)
*示例：`meridian-light`（更多 6 大系列共 48 套风格，可直接在[在线画廊](https://fanghj256.github.io/ppt-design-engineer/)浏览并一键复制编号）*

---

## 为什么做这个项目

让 AI 直接写 PPT 或 HTML 幻灯片，最让人头疼的不是它写不出内容，而是**结果完全像开盲盒**：

- **全靠文字猜风格，几页放一起不像同一套稿**。跟模型说“简约科技感”，不同模型画出来的天差地别，稍微复杂一点就容易发灰、发闷，像拼出来的廉价网页。
- **截图和图表直接裸贴**。放进来的操作截图、报告图要么缩得看不清字，要么硬邦邦贴在白底上，四周空出一大片。
- **只管生成不管验收**。AI 写完代码就交差，实际打开经常文字撑出屏幕、正文压住页脚，或者浅字压在浅底上根本看不清。
- **小改动成本太高**。想把标题改短两字、把某块区域微调一下，还得费劲用文字描述位置让 AI 返工，常常改好一处又碰坏另一处。

我们自己也走过弯路：前几版把 `SKILL.md` 里的设计规则越写越长、禁令越列越细，结果实测发现**好排版靠长篇禁令教不出来**——限制越多，AI 反而越僵硬，换个能力弱一点的模型更稳不住。

后来我们换了思路：**规则做减法，把确定性的事交给代码和工具。**

1. **先选好骨架和皮肤，再填内容**：把常见演示版式抽成 6 套布局底盘 × 48 套原创主题，放进独立的[在线画廊](https://fanghj256.github.io/ppt-design-engineer/)。人用眼睛直接挑定 1 套，AI 只加载这一套代码往现成版式槽位里填内容，既不占上下文，也不挑模型。
2. **两步停顿，先攻最难的页**：AI 不会一上来闷头写 20 页，而是先和你确认大纲与素材缺口，再拿最难排的 1–3 页做出真实样稿；看过样稿满意再铺全套。
3. **用真浏览器自动体检**：交付前自动用 Chrome 跑一遍检查，把文字溢出、压页脚、裂图和过小字号精确报到页码，修到零报错再交稿。
4. **网页右侧栏直接微调**：成稿自带轻量编辑栏，最后改几个字、调字号留白自己随手就能改，需要大改也能直接框选区域写批注复制给 AI。

---

## 快速上手

1. **挑一套风格**
   打开[在线模板画廊](https://fanghj256.github.io/ppt-design-engineer/)（不用下载仓库就能逛），挑一套顺眼的样式，点开复制模板编号，比如 `meridian-light`。离线环境也可以直接打开本地的 `gallery/index.html`。

2. **启用技能**
   下载或克隆本仓库（保留 `templates/`、`gallery/` 和 `tools/`），在你的 AI 工具里按[安装指南](docs/hosts.md)启用 `.agents/skills/ppt-design-engineer/`（Claude Code 可将技能目录复制到 `.claude/skills/`）。

3. **把编号和材料发给 AI**
   新开对话，直接说明主题编号、听众和你的真实材料，例如：

   > 用 ppt-design-engineer，选 `meridian-light`。帮我把附件里的产品截图和讲稿做成一份 8 分钟的离线 HTML 演示稿，讲给第一次接触这个工具的同事听。先给我看大纲，再试做 2 页最难排的界面特写。

   如果赶时间不想中途确认，直接补一句「模板你选，直接做完」即可。手头有学校母版或公司规范，也可以一并发给它优先沿用。

---

## 这套工作流能帮你做什么

### 1. 独立模板库（6 套底盘 × 48 套 MIT 主题）

所有模板均为原创 MIT 代码，按常见汇报材料分成 6 大系列。每套都内置 10 种常用页面版式（封面、章节转场、图文分栏、界面特写、多图对照、数据指标、流程时间线等）和截图画框（浏览器窗口框、纸张文档框、照片框），不用 AI 每次从零画布局。

| 适合的材料 | 布局系列 | 示例主题 |
|---|---|---|
| 数据汇报、方案对比 | 瑞士网格（8 套） | `swiss-ikb`、`blueprint-ink` |
| 访谈纪实、照片专题 | 人文杂志（9 套） | `editorial-warm`、`aesop-botanical` |
| 产品界面、功能演示 | 浅色产品展示（8 套） | `meridian-light`、`breeze-sky` |
| 技术架构、工程复盘 | 深色仪表（9 套） | `pulse-radar`、`vercel-prism` |
| 发布会开场、观点宣讲 | 高对比海报（8 套） | `tempo-vermilion`、`route-sunshine` |
| 创意工具、独立展陈 | 像素与网点（6 套） | `retro-os-window`、`arcade-nebula` |

`templates/` 和 `gallery/` 与核心 [Skill](.agents/skills/ppt-design-engineer/SKILL.md) 完全解耦：一方面保证 AI 每次只读选中的那一套模板，另一方面也方便后续直接把这套模板库接进 DeepSeek harness、OpenCode 等工具里做成独立插件。

### 2. 离线放映、右侧栏微调与 PPTX 交付

- **主力格式是单文件离线 HTML**：不依赖在线 CDN，会议室断网也能用浏览器全屏流畅翻页、支持分步聚焦。
- **按 `E` 呼出右侧栏改稿**：支持直接改文案、微调字号与留白；想让 AI 改局部时，可以直接点选元素或框选画面写批注，一键复制带位置信息的修改意见发回给 AI。改完可导出干净的纯放映版。详见[编辑器说明](.agents/skills/ppt-design-engineer/references/editor.md)。
- **需要发给同事二次编辑**：可以直接走[原生 PowerPoint / WPS 工作流](.agents/skills/ppt-design-engineer/references/powerpoint.md)，也可以把做好的 HTML [导出为 PPTX](.agents/skills/ppt-design-engineer/references/pptx-export.md)（保留常规文字、图片和简单表格供编辑，复杂交互画面自动展开为静态页）。

### 3. 按需加入网页交互元素（进阶玩法）

如果某一页靠静态图和分步翻页确实讲不清，可以在确认大纲时，从下面这些现成网站挑一个效果链接，连同你自己的数据或素材一起交给 AI 融进页面里（同时会自动约定好断网或转 PPTX 时的静态替代页）：

<details>
<summary>展开查看常用交互素材来源（ECharts / Three.js / Spline / Rive / Mapbox 等）</summary>

| 想在现场展示什么 | 去哪里挑素材 |
|---|---|
| 可点击筛选、悬停看数值的动态图表 | [ECharts 示例](https://echarts.apache.org/examples/zh/index.html)（带上链接或配置 + 你的真实数据） |
| 可拖拽旋转的 3D 场景 | [Spline Community](https://app.spline.design/community)（发公开链接或嵌入代码） |
| 3D 模型拆解与镜头特写 | [Three.js 示例](https://threejs.org/examples/)（附上你的模型文件和部件说明） |
| 封面流动光影与视觉背景 | [Shadertoy](https://www.shadertoy.com/browse) / [Unicorn Studio](https://www.unicorn.studio/dashboard/community) |
| 可交互的物理碰撞实验 | [Matter.js Demo](https://brm.io/matter-js/demo/) |
| 带状态切换的 2D 交互动画 | [Rive Marketplace](https://rive.app/marketplace/)（附上 `.riv` 文件与状态说明） |
| 沿地图逐站移动讲解路线 | [Mapbox FlyTo 示例](https://docs.mapbox.com/mapbox-gl-js/example/flyto/)（附上地点与顺序） |

</details>

---

## 本地命令（可选）

正常使用时让 AI 自己调用即可；如果你想在本地手动体验模板拼装和页面体检，按 [CONTRIBUTING.md](CONTRIBUTING.md) 准备好 Python、Node.js 和 Chrome 后，在仓库根目录运行：

```sh
# 查看全部 48 套主题
python tools/compose_deck.py --list

# 用指定主题初始化一份离线 HTML 起步稿
python tools/compose_deck.py --theme meridian-light --init output/demo

# 用 Chrome 自动检查排版溢出、压页脚、裂图和字号
node .agents/skills/ppt-design-engineer/scripts/validate_deck.cjs output/demo/index.html
```

更多版式槽位和截图画框写法见[模板速查](.agents/skills/ppt-design-engineer/references/template-guide.md)。

---

## 致谢与开源许可

本项目采用 [MIT 许可证](LICENSE)，内置的 6 套底盘与 48 套主题均为原创重写。

项目在设计和演进过程中受到以下优秀社区项目的启发：
- 设计流程与方法参考了 [Garden Skills · web-design-engineer](https://github.com/ConardLi/garden-skills/tree/bd5d426380cf7cded41104f271a819be55c6068b/skills/web-design-engineer)
- 离线放映器改编自 [Frontend Slides](https://github.com/zarazhangrui/frontend-slides/blob/9906a34d640d2111f724544cbc50f7f130569ae1/bold-template-pack/deck-stage.js)（补充了分步回退、进度恢复与减少动效支持）
- 中文编辑排版、分步聚焦、PPTX 对象拆分与交互素材线索参考了 [归藏](https://github.com/op7418/guizang-ppt-skill)、[DynamicDecks](https://pjhprojects.github.io/dynamic-decks-skill/#9)、[PPT Master](https://github.com/hugohe3/ppt-master) 与 [大师的 AI 小灶](https://vupyskvyxk.feishu.cn/wiki/IouWw3ihmihAsXkNILdc6DZ2nhc)（仅借鉴思路，未打包其模板或素材）

[上游版权声明](.agents/skills/ppt-design-engineer/licenses) · [参与开发](CONTRIBUTING.md)
