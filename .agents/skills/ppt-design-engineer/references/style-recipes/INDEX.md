# 自定义风格配方索引

制作 HTML 时，优先从[在线模板画廊](https://fanghj256.github.io/ppt-design-engineer/)选一套可直接使用的代码模板。离线时打开 `gallery/index.html`。
用 `templates/registry.json` 核对主题 ID，按[模板速查](../template-guide.md)生成样稿。
下列八份文字配方仅供自定义或非模板工作参考。已有品牌规范、母版或指定参考图时优先遵循。
按场景挑一份即可，只看对应的预览。无需读完整套配方。

## 先看整套 2×2 参考图

用户发来飞书画册或自选多页拼图，优先看图提取跨页共性，不把图中素材直接搬进成稿。
没有用户参考时，只看所选配方附带的内置原创图（MIT）。有对应参考图且宿主能看图时，才将成稿总览与参考图并排对照。无图或无法看图时按文字规范执行。

[克制发布会](previews/apple-keynote.jpg) · [瑞士网格简报](previews/swiss-grid.jpg) · [中文杂志专题](previews/editorial-magazine.jpg) · [精密暗色工程](previews/linear-studio.jpg)

## ① 按六大流派

| 流派 | 关键判断 | 配方 |
|---|---|---|
| 信息架构 | 快速比选看列线，需要追问证据看测点 | [瑞士网格简报](swiss-grid.md) / [研究图版](research-tufte.md) |
| 编辑极简 | 叙述地点看跨页，揭晓单品看留白 | [中文杂志专题](editorial-magazine.md) / [克制发布会](apple-keynote.md) |
| 动态实验 | 后排能否看清一次变化 | [高对比舞台演说](stage-contrast.md) |
| 粗野先锋 | 问题本身能否撑住一张头版 | [先锋粗野报刊](raw-editorial.md) |
| 温暖人文 | 作者的声音是否要留在画面上 | [温暖人文出版](warm-humanist.md) |
| 现代工具 | 需要追踪哪个对象的状态 | [精密暗色工程](linear-studio.md) |

同流派的邻项也不能混用。网格与图版的分界在于听众究竟要做选择，还是要审查依据。
杂志与发布会都很节制，前者让读者进入现场，后者把现场让给单件产品。

## ② 按高频 PPT 场景

星号（*）代表无照片也可高完成度落地。标记说明整套可依靠原始文字、数字或关系完成。
无照片不等于无证据。没有实测值时不能为图版补造样本。

| 场景 | 先拿哪一页试排 | 推荐 |
|---|---|---|
| 走访、城市观察、专题报道 | 最能定位现场的一张照片与图注 | [editorial-magazine](editorial-magazine.md) |
| 产品亮相、单项能力发布 | 单品大图与一句实际收益 | [apple-keynote](apple-keynote.md) |
| 策略简报、方案比选、进度汇报 | 一句判断和同口径的对比表 | [swiss-grid](swiss-grid.md) * |
| 科研答辩、评估、实验复盘 | 原始测点、误差和口径旁注 | [research-tufte](research-tufte.md) * |
| 技术分享、故障复盘、工具演示 | 一条有真实起止状态的调用链 | [linear-studio](linear-studio.md) * |
| 大会开场、展陈、空间演说 | 最远处也能辨认的轮廓和短句 | [stage-contrast](stage-contrast.md) |
| 议题辩论、独立刊物、社团提案 | 有证据回应的尖锐问题 | [raw-editorial](raw-editorial.md) * |
| 读书会、人物小传、文化分享 | 带上下文、署名与页码的引语 | [warm-humanist](warm-humanist.md) |

## ③ 按明暗模式

| 模式 | 候选 | 实机先检 |
|---|---|---|
| 浅底优先 | [发布会](apple-keynote.md)、[杂志](editorial-magazine.md)、[网格](swiss-grid.md)、[图版](research-tufte.md)、[人文](warm-humanist.md) | 白底投影时宋体横画、细线和图注是否消失 |
| 深底优先 | [工程](linear-studio.md)、[舞台](stage-contrast.md) | 暗部是否糊成一片，亮字有无溢光 |
| 明暗皆可 | [粗野报刊](raw-editorial.md) | 反转底色后主体轮廓、强调色与字重是否仍成立 |

明暗皆可表示可以选定其中一种，也可为明确转折安排反白页。
若目标设备无法辨认暗部细节，在方向确认前更换候选。别把整套偷偷调成另一种风格。

## 没有合适的配方时

从用户给的材料提取主角占比、标题断行和对齐线，按[设计指南](../design.md)试排最难的一页。
按[制作流程](../../SKILL.md)确认大纲和真实样稿。用户的资产与偏好只用于当前稿。
