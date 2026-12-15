# PPT Design Engineer

一个从真实材料出发的演示设计 Skill。给它一份讲稿、论文或产品资料，先用最难讲的一页试设计，再决定整套怎么做。可以交付离线 HTML、原生 PPTX，或两种都要。

**[下载 Skill v0.2.0](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.2.0/ppt-design-engineer.zip)**　·　[试用网页编辑器](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.2.0/rain.edit.html)　·　[查看设计流程](.agents/skills/ppt-design-engineer/SKILL.md)

![第 01 套作品《先读哪一行？》。左侧是拆成两行的问题，右侧的月字映在水中。](examples/01-type/opening.png)

### 01　先读哪一行？

[试放单文件 HTML](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.1.0/01-type.html) · [下载可编辑 PPTX](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.1.0/01-type.pptx)

同一首短诗，三种排版。打开下载的 HTML，按方向键进入第二页，再按两次，看错开的诗句如何对齐、诗题怎样从正文中显出来。退一步可以回看。按 Home 回到开头，F 尝试全屏。

<img src="examples/01-type/step2.png" width="49%" alt="标题放大，行首对齐，旁边标注字号"> <img src="examples/01-type/poem.png" width="49%" alt="夜色中的一轮月，右侧是船和水波，左侧是完整的诗">

PPTX 把这三个状态展开成连续三页，整套共五页。你可以直接改标题和诗句，插画与标尺保留为图片。[查看两种格式的制作代码和实测范围](examples/01-type/README.md)

### 02　少等一班车，能省几分钟？

<img src="examples/02-transit/opening.png" width="49%" alt="蓝黄交通导视风格的换乘课封面"> <img src="examples/02-transit/missed.png" width="49%" alt="出发时间滑杆与等待十一分钟的换乘时间轴">

[下载离线 HTML](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.2.0/02-transit.html) · [查看试算规则与源码](examples/02-transit/README.md)

第 3 页点一次「＋」，把公交发车时间从 08:00 调到 08:01。用这份虚构时刻表试一试，为什么晚发一分钟，最后却晚到十二分钟？按 Esc 离开控件，翻到下一页对照两趟行程。

### 试用网页编辑器

下载[《雨后的校园》可编辑练习稿](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.2.0/rain.edit.html)，用桌面浏览器打开，按 **E** 改虚线框内的文字，试试整页移动和撤销。选「保存可编辑稿」下载一份能继续修改的文件，或选「导出纯放映稿」移除编辑工具。**刷新和退出不会自动保存。** [接入与交付说明](.agents/skills/ppt-design-engineer/references/editor.md)

### HTML 改好后还要交 PPTX

下载[《三色印样》PPTX](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.2.0/inks.pptx)，试改左侧的表格、替换右上角的图片。右下角的渐变保留在底图上。

要转换自己的稿件，可以请 Agent 阅读[导出说明](.agents/skills/ppt-design-engineer/references/pptx-export.md)，为受信任的本地 `deck-stage` 标记需要修改的对象，选择每页完成态或把讲解步骤展开为连续页，再逐页核对。生成普通 PPTX 也可以直接使用原生工具。

## 开始使用

[查看八款 Agent 的安装目录与试用方法](docs/hosts.md) · [检查解压目录](docs/hosts.md#可选的离线目录检查)

1. 解压 Skill 下载包，把含 `SKILL.md` 的整个 `ppt-design-engineer` 文件夹放入宿主的技能目录。例如在本仓库用 Codex 时，项目目录 [`.agents/skills/`](.agents/skills) 已经就绪。Claude Code 项目可放入 `.claude/skills/`。
2. 重新打开项目或会话，确认能找到 `ppt-design-engineer`。若宿主只能读取文件，直接让它阅读 [SKILL.md](.agents/skills/ppt-design-engineer/SKILL.md)，保留旁边的资源与脚本。
3. 给它材料和场景。没有指定格式时，它会先问你在哪里放映。有固定模板就直接试排，没有模板可以比较几种方向。

> 用 ppt-design-engineer 读附件，给大一同学做一次 8 分钟的课堂汇报。教室没网，交付 HTML。先拿最难的对比页做两个视觉样稿，等我选。

> 参考第 01 套作品的中文排版，用学院模板做一份 PPTX。评委需要修改表格，保留原始数据。时间紧，直接做完。

> 这是产品拆解稿，现场可用浏览器，客户还要一份 PPTX。帮我判断哪处值得做旋转展示，说明断网时怎么讲。

## 设计时怎么取舍

| 遇到的问题 | Skill 会怎么做 |
|---|---|
| 稿子长、重点散 | 在保留事实和归属的前提下梳理讲述顺序。用真实正文做可查看的 V0，默认确认后再展开 |
| 只有主题，想不出风格 | 分别决定构图、密度、动效、素材和品牌还原程度。[设计判断与样例](.agents/skills/ppt-design-engineer/references/design.md) |
| 讲者需要反复指向同一处 | 提出能讲清差异的[交互方案](.agents/skills/ppt-design-engineer/references/visual-resources.md)，必要时查找[三维素材](.agents/skills/ppt-design-engineer/references/3d-workflow.md)。静态图已经清楚就保留静态 |
| 现场没网，或只收 PPTX | 网页可以使用[离线舞台](.agents/skills/ppt-design-engineer/references/html-stage.md)。办公文稿优先[原生制作](.agents/skills/ppt-design-engineer/references/powerpoint.md)，转稿时优先保真，尽量保留可编辑对象 |
| 交付前又要改一页 | 按[改稿指南](.agents/skills/ppt-design-engineer/references/present-edit.md)局部修改，复查关联结论、步骤和[最终文件](.agents/skills/ppt-design-engineer/references/acceptance.md) |

**适用范围**　查资料、生图、生成文件和实际渲染取决于宿主工具。编辑器适用于标记过的静态单文件。可选导出器需要 Python、Node.js、浏览器与相应依赖，支持显式换行的文本、普通图片与简单表格。复杂画面可保留为底图，交互逻辑不会随之迁移，换机后还需核对字体和版式。

## 社区来源与许可

设计方法以 [Garden · web-design-engineer](https://github.com/ConardLi/garden-skills/tree/bd5d426380cf7cded41104f271a819be55c6068b/skills/web-design-engineer) 为主。放映组件改编自 [Frontend Slides](https://github.com/zarazhangrui/frontend-slides/blob/9906a34d640d2111f724544cbc50f7f130569ae1/bold-template-pack/deck-stage.js)，加入逐步回退、进度恢复和减少动态效果支持。

中文编辑设计参考[归藏](https://github.com/op7418/guizang-ppt-skill)，分步聚焦参考 [DynamicDecks](https://pjhprojects.github.io/dynamic-decks-skill/#9)，原生对象拆分参考 [PPT Master](https://github.com/hugohe3/ppt-master)，素材与编辑线索来自[大师的 AI 小灶](https://vupyskvyxk.feishu.cn/wiki/IouWw3ihmihAsXkNILdc6DZ2nhc)。这些项目提供方法和案例，未打包其模板或素材。

[MIT 许可证](LICENSE) · [上游版权声明](.agents/skills/ppt-design-engineer/licenses) · [参与开发](CONTRIBUTING.md)
