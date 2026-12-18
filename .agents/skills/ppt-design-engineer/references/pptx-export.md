# 可选工具：把 deck-stage 导出为 PPTX

适合有源文件、能标明哪些对象还要改的双格式稿。只运行**可信、离线**的本地 HTML。浏览器会执行稿件中的 JavaScript，离线模式和拦截 HTTP 请求不能代替安全沙箱。工具不上传稿件。任意网页、复杂排版和动画无法保证无损转换。

## 从一个文件开始

使用[放映舞台](html-stage.md)的单个 1920 × 1080 舞台，每个直接子页 `section` 都有唯一的 `id`。在页内的独立对象上加标记，避免父子同时标记。建议给重要对象加唯一的 `id`，便于在选择窗格和报告里找到它们。

```html
<h1 id="title" data-pptx="text">三色印样</h1>
<p data-pptx="text">右上方是三块色样，<br>右下方是用它们做成的渐变。</p>
<img data-pptx="image" src="inks.png" alt="深蓝、青绿与橙黄">
<table data-pptx="table" style="border-collapse:collapse">
  <tr><th>颜色</th><th>十六进制色值</th></tr>
  <tr><td>青绿</td><td>#18817D</td></tr>
</table>
<div id="gradient" data-pptx="static"></div>
```

| 标记 | 输出与适用范围 |
|---|---|
| `text` | 横排标题、中文正文。用 `<br>` 显式换行，允许简单行内 `span`、`b`、`strong`、`i`、`em`。按可见文本节点分别建立文本框，多行不能一起重排。 |
| `image` | 本地文件或 base64 数据 URI 的静态 PNG、JPEG 原图，独立嵌入可替换。使用普通 `img`，不裁剪、不加边框、圆角、阴影或内边距。先确认原图及其元数据可以交付。 |
| `table` | 原生表格。矩形网格，`border-collapse:collapse`，每格单行纯文字、垂直居中，透明或纯色单元格背景，实线或无边框。不要合并、嵌套或把底色设在行上。 |
| `static` 或不标 | 保留在该页的静态底图中，适合渐变、插画、SVG、已经稳定的 Canvas 等。显式标注便于逐项检查。底图内各区域不能单独编辑。 |

可编辑对象按 DOM 顺序置于底图上方，需避免遮挡、裁剪和前后穿插。让 `goTo(页序, 步骤)` 能直接重建目标状态。网页控制条应在导出副本里隐藏，视频、延迟加载和 JS 动画应预先固定到合适的静帧。导出器启用减少动态效果，等待两帧、图片解码和字体加载，不知道业务脚本何时绘制完成。

## 安装与运行

常规 HTML 放映和 [PPTX 结构检查](powerpoint.md) 均不需要这些依赖。要导出时，准备 Python、Node.js 和本机 Chrome 或 Edge。以下 PowerShell 示例从 Skill 根目录运行，依赖放在系统临时目录。复用已有环境可跳过安装。其他系统可用等价虚拟环境与 `NODE_PATH`。

```powershell
$deps = Join-Path ([IO.Path]::GetTempPath()) ("deck-" + [guid]::NewGuid())
python -m venv "$deps/py"
$python = "$deps/py/Scripts/python.exe"
& $python -m pip install python-pptx==1.0.2
npm install --prefix "$deps/js" --no-save --package-lock=false playwright-core@1.66.0
$env:NODE_PATH = "$deps/js/node_modules"
& $python scripts/export_pptx.py ../lesson.html --out ../lesson-final
& $python scripts/export_pptx.py ../lesson.html --out ../lesson-steps --mode steps --channel msedge
& $python scripts/check_pptx.py ../lesson-final/deck.pptx
```

入口为 [export_pptx.py](../scripts/export_pptx.py)，保留同目录的 [export_capture.cjs](../scripts/export_capture.cjs)。Python 侧用 python-pptx 和其依赖 Pillow，Node 侧用 playwright-core 和 Chromium 字体测量接口。默认 Chrome，`--channel chromium` 要求已有匹配的浏览器。默认 `--mode final` 对每页只取最后一步。`--mode steps` 从 0 到 `data-steps` 逐步生成连续页。默认浏览器采集时限 120 秒，可用 `--timeout` 调整。

## 检查结果

`--out` 指向尚不存在的目录。成功后有 `deck.pptx`、`report.json`、逐页网页参照 `N.png` 和去掉原生对象的 `N-base.png`。报告和图片包含稿件内容，按私有校样保管。

1. 按报告的 `number`、源页 `id` 和 `step` 核对页序。查 `native`、当前步骤不可见的 `hidden`、`fallback` 和 `warnings`。未标记的常见文本、媒体和背景会列入静态清单，清单不逐项枚举 CSS、伪元素或插画内部细节。检查底图有没有残字或误删的装饰。
2. 可编辑标记遇到已识别的不支持样式，或某页无原生对象时，默认报错。优先修源稿，确认可接受后才用 `--allow-static` 保留该区域或整页并记录警告。嵌套标记、缺图、舞台异常、遮罩无变化或区外像素变化等错误仍中止。遮罩差分无法发现所有部分遮挡、换行和层级错误。
3. 运行 [check_pptx.py](../scripts/check_pptx.py)，再用办公软件逐页导图对比。坐标按 2 px 对 1 pt 映射。报告列出浏览器版本、依赖版本和字体，单个节点按浏览器主要字体设置，字体未嵌入。混排回退、标点、字重、行框位置、表格边距和边线可能变化。用副本修改标题、单元格和图片，另存重开。

## 仓库复现与覆盖范围

以下命令从完整仓库根目录执行，沿用前面的环境变量。测试默认跳过，设置 `PPTX_EXPORT_CHANNEL` 后才启动浏览器。

```powershell
$s = ".agents/skills/ppt-design-engineer/scripts"
& $python "$s/export_pptx.py" tests/fixtures/export/index.html --out output/inks
& $python "$s/export_pptx.py" tests/fixtures/stage/index.html --out output/type-steps --mode steps --text-selector "h1,h2,p,.proof span"
& $python "$s/check_pptx.py" output/type-steps/deck.pptx
$env:PPTX_EXPORT_CHANNEL = "chrome"
& $python tests/test_export_pptx.py -v
```

`--text-selector` 为已有 HTML 补选文字，显式标记优先。舞台测试稿（`tests/fixtures/stage/index.html`）默认导出 3 页。上面的 `--mode steps` 命令将中间实验页的第 0、1、2 步分别导出，全稿共 5 页，每页分别有 2、3、3、3、1 个可编辑文字对象，合计 12 个，另有 5 张底图。`tests/fixtures/export/index.html` 单独测试独立图片、原生表格、按步骤显隐和渐变背景。请在目标办公软件中复查字体、版式和编辑效果。
