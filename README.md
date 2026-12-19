# PPT Design Engineer

把讲稿、表格或零散笔记交给 AI，告诉它要讲给谁听、讲多久。这个 Skill 会先问你要 **HTML 网页、PowerPoint 文件（PPTX），还是两者都要**。默认先和你确认大纲和风格，再挑最难讲的 **1–3 页**做初版。你看过效果、确认方向后，它再做完整套。

- **现场演示选 HTML**。用浏览器打开，可以分步讲解、拖动模型或点击图表。现场没网，开始时就说一声。
- **要交文件或让同事接着改，选 PPTX**。可以指定哪些文字、表格或图表必须能编辑。
- **两者都要**，可以现场用网页演示，会后发 PPTX。提前选好哪些交互步骤值得单独留一页。

## 安装和第一次使用

1. 下载并解压仓库源码，找到 [ppt-design-engineer 文件夹](.agents/skills/ppt-design-engineer/)。如果看不到 `.agents`，请开启显示隐藏文件。
2. 按[八款 AI 工具的安装指南](docs/hosts.md)把整个文件夹放到对应位置。在项目里新开对话，选中 `ppt-design-engineer`。可以打开 [SKILL.md](.agents/skills/ppt-design-engineer/SKILL.md) 查看完整流程。
3. 附上可以分享的材料，试试这句话。

> 我要给学院老师做 8 分钟答辩，附件里有论文和学院模板。请做 PPTX，先给我看大纲，再试排实验结果和局限性两页。表格里的数字要能改。

## 八套中文风格怎么选

内置 4 套 2×2 风格参考图，每张把封面、讲解、对比和收尾放在一起，方便你和 AI 对齐整套画风。也可以直接把飞书画册里的 48 张图，或自己收藏的多页 PPT 拼图发给 AI，让它照着同一套底色、字体和页脚来做。

有学校模板或公司规范就直接发给 AI。没有固定要求，可以按下面的场景挑，也可以让 AI 用同一页材料说明几种排法有什么区别。

| 你要讲什么 | 风格 | 这一页怎么排 |
| --- | --- | --- |
| 社区走访、城市观察 | 中文杂志专题 | 用一张现场照片带出故事，图注交代时间和地点 |
| 新品亮相、功能发布 | 克制发布会 | 放大产品细节，用一句话讲清它解决了什么问题 |
| 周报、预算或方案比选 | 瑞士网格简报 | 把成本、周期和收益逐列对齐，方便横向比较 |
| 科研答辩、实验复盘 | 研究图版 | 把测量值、误差和实验条件放在图旁，方便答疑 |
| 技术分享、故障复盘 | 精密暗色工程 | 在深色背景上沿着请求路径标出出错的一步 |
| 大会开场、大屏演讲 | 高对比舞台演说 | 用醒目的轮廓和短句，让后排也能看清 |
| 辩论、社团提案 | 先锋粗野报刊 | 像报纸头版一样抛出问题，紧跟一条有力证据 |
| 读书会、人物故事 | 温暖人文出版 | 给原话留出空间，保留署名、页码和上下文 |

[查看八套风格配方和选择建议](.agents/skills/ppt-design-engineer/references/style-recipes/INDEX.md)

## 进阶玩法：搭配第三方网站做高表现力 PPT

**不知道去哪找效果？** 做 HTML 或双格式时，AI 会在确认大纲时主动找出值得升级的页。比如一张销售图里有六条线，观众很难跟上你讲的两条，AI 可以建议点击时依次突出它们。先挑最有用的 1–2 页就好。静态标注或普通翻页已经讲得清，就省掉额外组件。

**自己看到了喜欢的效果？** 打开下表的网站，挑一个接近的例子。把链接、允许复用的示例代码、嵌入代码或文件发给 AI，加上你的真实材料，再说清楚希望观众做什么、看到什么。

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

**可以直接这样说**

> 这是各门店过去一年的月销量。帮我做网页汇报，看看哪一两页值得加交互。老板最关心的是，暑假以后哪家店掉得最快。

> 我喜欢这个 ECharts 示例的效果。请用附件里的销售表替换示例数据，沿用我们前面定的深蓝色。点一下只看华东，再点一下对比全国。PPTX 里分成两页。

> 这是产品模型和 Three.js 的示例链接。讲到滤芯时请让镜头绕到背面，停下来等我讲。展厅可能断网，另外留三张能按顺序讲的图。

更多操作见[可视化资源指南](.agents/skills/ppt-design-engineer/references/visual-resources.md)和 [3D 操作指南](.agents/skills/ppt-design-engineer/references/3d-workflow.md)。

## 交付前要知道的事

- 生成文件、查资料、生图和预览都取决于你使用的 AI 工具及其权限。请在实际放映设备上检查字体、布局和离线效果。
- 在带[网页编辑器](.agents/skills/ppt-design-engineer/references/editor.md)的静态单文件里，按 **E** 打开右侧编辑栏，可以直接改文字、调样式，用滑块微调整套字号和留白，也可以点选元素或框选区域写批注，一键复制给 AI 改稿。**刷新和退出编辑都不会自动保存**，退出编辑还会清空临时批注，请先复制批注，再下载保存可编辑稿或导出纯放映稿。
- [网页转 PPTX](.agents/skills/ppt-design-engineer/references/pptx-export.md)需要 Python、Node.js、浏览器和相关依赖。可保留部分文本、普通图片和简单表格供编辑，复杂画面可能变成底图，网页交互不会一起转过去。

高质量真题成品样例将在本轮验收后补充。

## 社区来源与许可

设计方法以 [Garden · web-design-engineer](https://github.com/ConardLi/garden-skills/tree/bd5d426380cf7cded41104f271a819be55c6068b/skills/web-design-engineer) 为主。放映组件改编自 [Frontend Slides](https://github.com/zarazhangrui/frontend-slides/blob/9906a34d640d2111f724544cbc50f7f130569ae1/bold-template-pack/deck-stage.js)，加入逐步回退、进度恢复和减少动态效果支持。

中文编辑设计参考[归藏](https://github.com/op7418/guizang-ppt-skill)，分步聚焦参考 [DynamicDecks](https://pjhprojects.github.io/dynamic-decks-skill/#9)，原生对象拆分参考 [PPT Master](https://github.com/hugohe3/ppt-master)，素材与编辑线索来自[大师的 AI 小灶](https://vupyskvyxk.feishu.cn/wiki/IouWw3ihmihAsXkNILdc6DZ2nhc)。这些项目提供方法和案例，未打包其模板或素材。

[MIT 许可证](LICENSE) · [上游版权声明](.agents/skills/ppt-design-engineer/licenses) · [参与开发](CONTRIBUTING.md)
