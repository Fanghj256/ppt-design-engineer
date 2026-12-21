# HTML 模板速查

在完整仓库根目录运行命令。单独安装技能后若找不到画廊或工具，先定位完整仓库。
打开 `gallery/index.html` 离线看样式，也可将画廊连同依赖发布到 GitHub Pages。
首批 6 种底盘、12 套原创 MIT 主题，计划逐步扩到约 48 套。以当前清单为准。

## 选一个主题

`templates/registry.json` 含 `chassis` 和 `themes`。
主题字段为 `id`、`code`、`name`、`chassis`、`mode`、`bestFor`、`css`、`preview`。
用户给出数字编号 `code` 时先查对应 `id`。命令行用 `id`，无需打开其他主题的 CSS。

| 底盘 | 风格 | 适合的画面 |
|---|---|---|
| `swiss-grid` | 瑞士与精密网格 | 多列数字对齐 |
| `editorial-magazine` | 杂志与人文画廊 | 现场照片与长叙事 |
| `modern-product` | 现代浅色产品与清新风 | 产品特写与界面 |
| `dark-instrument` | 深色科技与精密仪器 | 监测数据与工程流程 |
| `bold-poster` | 高对比海报与撞色风 | 开场与行动号召 |
| `retro-pixel` | 像素、复古界面与网点实验 | 创意工具与展览 |

| 编号 | 主题 ID | 底盘 | 可试的材料 |
|---|---|---|---|
| 01 | `swiss-ikb` | swiss-grid | 交通研究 |
| 02 | `swiss-red-ink` | swiss-grid | 产能与质量 |
| 03 | `editorial-warm` | editorial-magazine | 书店观察 |
| 04 | `monocle-journal` | editorial-magazine | 城市漫游 |
| 05 | `meridian-light` | modern-product | 账单服务 |
| 06 | `apple-stage` | modern-product | 新品发布 |
| 07 | `linear-obsidian` | dark-instrument | 开发工具 |
| 08 | `pulse-radar` | dark-instrument | 网络监控 |
| 09 | `acid-code` | bold-poster | 社区招募 |
| 10 | `tempo-vermilion` | bold-poster | 赛事发布 |
| 11 | `retro-os-window` | retro-pixel | 创意工作坊 |
| 12 | `overprint-dot` | retro-pixel | 像素艺术展 |

## 初始化离线稿

把尖括号及其中内容替换成主题 ID 和新目录，路径有空格时加引号。

```sh
python tools/compose_deck.py --list
python tools/compose_deck.py --theme <id> --init <output_dir>
```

例如 `python tools/compose_deck.py --theme swiss-ikb --init output/report`。
生成的离线 HTML 只合入 `_base.css`、一个底盘和一个主题的样式，
以及 `deck-stage.js` 和 `deck-editor.js`。新增本地图片要随稿交付或嵌入文件。

## 每页选一个槽位

在 `deck-stage` 内使用 `<section class="slide" data-layout="L01" id="cover">`，每页单独闭合。
每个直属 `<section>` 必须有非空、全稿唯一且稳定的 `id`。缺失或重复会让 `deck-editor.js` 停用整稿编辑器。调整页序时保留原 ID，方便恢复到上次放映的页面。
按下表换编号和子元素。通用标题区用 `.slide-head`，可选页脚 `.slide-footer` 直接放在页内。

| 编号 | 何时选 | 类名与结构 |
|---|---|---|
| L01 | 封面，亮出主角 | `.cover-kicker`、`.cover-title`、`.cover-sub`、`.cover-meta`，可加 `.cover-media` |
| L02 | 转场，进入新章节 | `.sec-num`、`.sec-title`、`.sec-desc` |
| L03 | 图文分栏，解释局部 | `.split-grid` 内放 `.split-copy` 和 `.split-media`，加 `.is-reverse` 对调 |
| L04 | 全幅视觉或界面特写 | `.stage-media` 内放 `.shot-frame` |
| L05 | 多图并排，比较细节 | `.media-grid.cols-2` 或 `.media-grid.cols-3` 内各图用 `.media-card` |
| L06 | 强调判断或原话 | `.quote-kicker`、`.quote-text`、`.quote-attr` |
| L07 | 关键指标与条形图 | `.kpi-row` 内用 `.kpi-item` 包 `.kpi-val` 和 `.kpi-label`，下接 `.bar-list` 与 `.bar-row` |
| L08 | 两列同口径对照 | `.compare-grid` 放两个 `.compare-col`，重点列可加 `.is-highlight` |
| L09 | 流程、时间线或层级 | `.step-track` 放 `.step-item`，分层用 `.layer-stack` 放 `.layer-row` |
| L10 | 收束结论和下一步 | `.closing-kicker`、`.closing-title`、`.closing-points`、`.closing-cta` |

## 图片放进框里

下面是一页 L04。替换图片和说明，默认框有衬底和内边距，`contain` 保留完整界面。

```html
<section class="slide" data-layout="L04" id="order-detail">
  <h2 class="slide-head">从订单页查看账单明细</h2>
  <div class="stage-media">
    <figure class="shot-frame">
      <img src="images/order.png" alt="订单页右侧的账单明细入口">
    </figure>
  </div>
</section>
```

需要简洁的窗口栏、纸张衬底或满框照片时，用下面任一段替换上面的 `figure`。

```html
<figure class="shot-frame is-browser" data-bar="订单详情">
  <img src="images/web.png" alt="网页中的订单详情">
</figure>

<figure class="shot-frame is-doc">
  <img src="images/chart.png" alt="按月份列出的费用构成">
  <figcaption class="shot-caption">来源为月度账单附表</figcaption>
</figure>

<figure class="shot-frame is-photo">
  <img src="images/store.jpg" alt="门店入口" style="object-position: 60% 40%">
</figure>
```

文档、图表和截图保持原比例，不裁字。照片用 `cover`，调整焦点保住主体，不用羽化遮边。

## 在 Chrome 中体检

仅检查可信本地 HTML，例如上面的 `output/report/index.html`。
准备 Node.js 和 Chrome，确保 Node 能找到 `playwright-core`，必要时设置 `NODE_PATH`。

```sh
node .agents/skills/ppt-design-engineer/scripts/validate_deck.cjs <deck.html>
```

按页码修正溢出、页脚碰撞、裂图、小于 14px 的字、控制台错误与缺失的 `data-layout`。
对照[设计指南](design.md)复核中文字号，重跑至零报错，再按[验收清单](acceptance.md)断网试放。
