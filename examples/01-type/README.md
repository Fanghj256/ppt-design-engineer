# 01　先读哪一行？

这是一堂关于中文排版的小课。先请听众判断哪一行是诗题，再通过对齐和字级给出答案。最后让月亮、船和水面的倒影接住诗里的意象。

[下载单文件 HTML](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.1.0/01-type.html) · [下载 PPTX](https://github.com/Fanghj256/ppt-design-engineer/releases/download/v0.1.0/01-type.pptx)

| HTML | PPTX | 画面 |
|---|---|---|
| opening | 1 | 先读哪一行？ |
| experiment 第 0 至 2 步 | 2 至 4 | 错开、行首对齐、放大诗题 |
| poem | 5 | 一江月 |

## 文件与复现

完整仓库里的 [index.html](index.html) 可以直接打开，引用项目的放映组件。单独携带请下载上面的 HTML。PPTX 用 [capture.cjs](capture.cjs) 在离线浏览器中逐步测量显式换行的文字并隐藏正文，保留背景和 SVG 插画，再用 [build_pptx.py](build_pptx.py) 把测得的坐标映射成原生文本框。图片中的「月」字、标尺与数字属于插画。

从仓库根目录运行。需要 Python、Node.js 和 Chrome。也可给生成脚本加 `--channel msedge` 使用 Edge。仅下载成品无需安装开发工具。

```sh
python -m pip install python-pptx==1.0.2
npm install --no-save --package-lock=false playwright-core@1.66.0
python examples/01-type/build_pptx.py
python .agents/skills/ppt-design-engineer/scripts/check_pptx.py output/01-type.pptx
```

## 已验证的范围

- Windows 下的浏览器预览分别检查了 1280 × 720 和 1024 × 768。独立 HTML 禁用网络后没有外部资源请求。Chrome 与 Edge 的无头测试覆盖刷新、逆向回退、控件、关闭动效与全屏 API。内嵌预览可能拒绝全屏，可用独立浏览器的全屏菜单。未实测触屏、翻页笔和投影机。
- PowerPoint 16.0 和 WPS Office 12.1.0.29690 分别打开五页文件，逐页导出查看，在副本上改末页标题、另存、重开，修改均保留。检查脚本统计出 33 个含文字的形状和 5 张图片。
- 制作机使用 Source Han Serif SC Heavy 和微软雅黑。字体未嵌入，换机可能回退。字重、标点位置和垂直对齐在两套办公软件中略有不同。PPTX 按页前进，不带网页过渡或位置记忆。
