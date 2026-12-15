# 原生 PowerPoint 与 HTML 转稿

先确认交付格式、比例、模板和哪些内容会继续修改。仅需 PPTX 时可直接制作。已有定稿 HTML 或需要双格式时，以浏览器实景为视觉基准，按稳定页标识对应内容、讲解步骤和备注。全程无需 PDF。

本 Skill 附结构检查脚本。下列制作工具均为外部选择，先检查当前环境、版本和样稿效果。未经授权不上传稿件。

## 直接制作原生 PPTX

1. 有指定模板时，在副本中沿用母版、版式、主题、尺寸与占位符。可用 PowerPoint 或 [python-pptx](https://python-pptx.readthedocs.io/en/latest/) 打开副本。新建可用 [PptxGenJS](https://github.com/gitbrent/PptxGenJS)。先做一张包含最难内容的代表页，保存后重开。
2. 借鉴 [PPT Master](https://github.com/hugohe3/ppt-master) 的对象拆分方法。标题与正文按语义段落放入文本框，流程用形状和连接线，表格用可选中单元格的原生表格。数据齐全时用带数据源的原生图表，保留单位与来源。只有截图时不推算缺失数据。
3. 照片独立嵌入，保留裁剪和替换能力。按逻辑分组并命名。用户需要讲稿时写入对应页的演讲者备注，检查有无模板遗留备注。

## HTML 转 PPTX，先保留画面

1. 在固定舞台尺寸下逐页激活，等字体、图片、图表和动画稳定，隐藏控制条。保存每个目标状态的参考截图。默认取讲解完成态，关键推演可分成连续页，记录源页与步骤对应关系。
2. 可按 [PPTAgent](https://github.com/icip-cas/PPTAgent/tree/main/skills/pptagent) 的工作流试转、渲染和复查。Slidev 项目先确认本地版本支持 [可编辑导出](https://sli.dev/guide/exporting#editable-pptx)，再用 `slidev export --format pptx-editable --with-clicks false`。需要展开点击步骤时移除最后两个参数。普通 `--format pptx` 输出图片页，可编辑模式也要查逐页回退日志。
3. 工具不适用或丢失对象时，参考 [Huashu Design](https://github.com/alchaincyf/huashu-design/blob/43dc901889c24750a5661fd8defdd98695c57155/references/pptx-from-rendered-html.md)，按浏览器实际渲染的元素边界减去舞台原点，等比映射到幻灯片。记录字体、换行、层叠和裁剪，用上面的原生工具重建。优先调整字框内边距、行距和字体回退，保留原文。
4. 复杂图表、渐变、滤镜、Canvas、三维等难以还原时，只截取该区域的清晰静帧。分离可编辑标签，避免底图重复文字。保留 HTML 中的互动，列出静态替代项。遇到整页截图回退，重建该页的文字、表格和独立图片。

可查看[第 01 套示例的双格式实现](https://github.com/Fanghj256/ppt-design-engineer/tree/main/examples/01-type)。它将网页里的三种排版状态展开成三页，保留可编辑的标题与正文。该示例按显式换行测量，自动折行、旋转文字与复杂图表需要单独处理。

## 验收与交付

在 Skill 根目录运行 Python 3.8+ 标准库检查，输出 JSON，按放映顺序列页。

```sh
python scripts/check_pptx.py "deck.pptx"
```

- 退出码 0 表示未触发已知问题。1 提示复查空对象树、纯图片或缺少原生文字、表格和图表的页面。合法的照片页可保留。2 表示读取失败或发现结构错误，先修复缺页、未定义引用或丢失的内部资源。
- 脚本按常见 PPTX 目录检查内部关系目标与页内引用，不访问外链。计数有交集，文本形状包含在形状中，表格和图表通常也计入图形框。背景、母版和隐藏对象会影响判断。对象存在不能证明内容完整、可见、数据可改或版式正确。
- 逐页对照渲染图，检查缺字、遮挡、对齐、裁剪和顺序。在副本上改标题、编辑单元格、替换图片、修改图表数据并重开，抽查备注和放映步骤。PowerPoint 与 WPS 分别记录软件版本、实测结果和未测项，无法打开的环境标为未验证。
- 交付 PPTX 和约定的源稿，说明需安装的字体、静态替代的页码与区域、待核验项。双格式修改后同步复查对应页。
