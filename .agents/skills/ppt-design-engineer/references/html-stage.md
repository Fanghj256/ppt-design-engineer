# HTML 放映舞台 v0.1

**下方示例仅演示舞台接口、翻页和分步功能。** 制作实际页面时，字阶、留白和版式严格按 [设计指南](design.md) 执行，请勿照搬示例样式。

将 [deck-stage.js](../assets/deck-stage.js) 放在 HTML 旁边，用普通脚本加载。交付单文件时可将脚本全文连同许可内联到 `</body>` 前。一个文档只放一个舞台。示例中的第一张有三种画面，按第三次前进才到第二张。

```html
<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>两条路线</title>
<style>
  deck-stage:not(:defined) { visibility: hidden }
  deck-stage > section { padding: 140px; font-size: 56px; background: #fff }
  #route[data-step="0"] .evidence,
  #route:not([data-step="2"]) .decision { visibility: hidden }
</style>
<body>
<deck-stage data-deck-id="route-review">
  <section id="route" data-label="路线比较" data-steps="2">
    <h1>哪条路线走得更快？</h1>
    <p class="evidence">走北门要等两次红灯，走南门只需一次。</p>
    <p class="decision">两条路一样长，今天试走南门。</p>
  </section>
  <section id="measure" data-label="实测">
    <h1>明天同一时段，换走北门计时。</h1>
  </section>
</deck-stage>
<script src="./deck-stage.js"></script>
</body>
</html>
```

## 编排与控制

- 画布固定 1920 × 1080，居中等比缩放。每张幻灯片用直接子元素 `section`。稿件的 `data-deck-id` 和各页 `id` 要唯一，调序时保持不变。当前页有 `data-deck-active` 和 `data-step`。省略 `data-steps` 即为静态页。页序从 0 计入 `data-deck-slide`，从 1 计入 `data-screen-label`。
- PageDown、→、↓、空格前进，PageUp、←、↑ 后退。点画面左侧三分之一后退，其他区域前进。鼠标和轻触共用 click。回到上一页时落在最后一步。Home 或 R 回开头，End 到末页最后一步。F 在浏览器允许时切换全屏。
- 按钮、表单、链接、可编辑文字、音视频和 Canvas 等保留自己的输入。自定义交互区加 `data-deck-interactive`。文字有选区时先取消选择。焦点在 iframe 内时，由嵌入页接收按键。
- 每次切换写入网址片段（如 `#deck=route-review&slide=route&step=1`）和本机 localStorage。刷新时优先匹配网址中的稿件标识，再查本机记录。页已删除则回首页，步骤超出范围则回该页第 0 步。浏览器若同时限制两种写入，就无法记住位置。调整步骤含义后可换稿件标识以清空进度。

## 接入脚本

取 `const deck = document.querySelector('deck-stage')`。初始化后读取 `index`、`length`、`step`、`steps`，调用 `next()`、`prev()`、`reset()` 或 `goTo(index, step = 0)`。初始化和换页先触发 `slidechange`，再触发 `stepchange`。页内切换仅触发后者。可在加载舞台脚本前监听冒泡事件。

```js
document.addEventListener('stepchange', ({ detail }) => {
  const { slide, index, total, step, steps, previousSlide, previousIndex, reason } = detail;
  // 按 slide.id 和 step 直接设置画面，跳转和恢复时也能重建同一状态。
});
```

启用系统「减少动态效果」时，舞台关闭页内 CSS 动画和过渡。请确保静态样式可读，视频和 JS 动画自行处理。交付前断网双击文件，实测逐步前进、跨页回退、刷新、控件点击与全屏。内嵌预览可能拒绝全屏请求，此时在独立浏览器打开，使用浏览器菜单中的全屏功能。触控和翻页笔需在目标设备另测。

改编自 [Zara Zhang 的 frontend-slides](https://github.com/zarazhangrui/frontend-slides/blob/9906a34d640d2111f724544cbc50f7f130569ae1/bold-template-pack/deck-stage.js)，保留自定义元素、缩放、页面标记与导航接口，增加分步、进度恢复和全屏。此版省略原浮层、讲稿通信和打印导出，不含编辑器或双屏控制。[MIT 许可](../licenses/frontend-slides.txt)随脚本保留。
