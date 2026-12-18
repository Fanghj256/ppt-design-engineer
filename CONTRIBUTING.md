# 参与开发

欢迎通过 [Issues](https://github.com/Fanghj256/ppt-design-engineer/issues) 提交复现步骤，或从 main 新建分支，在本地测试并提交后发起拉取请求。公开材料请用可分享的样稿，去除个人信息、私有链接、密钥和无再分发授权的素材。引用代码请附上原始出处、版本、许可和改动说明。

## 适合独立推进的工作

- **设计与案例**　沿用编号目录，新案例带上原始问题、画面取舍、试放方式与授权范围。请用同一段材料说明改动前后的差异。设计经验优先放到参考文件，入口保留触发条件。
- **放映与编辑**　验证触屏、翻页笔、低性能设备。可选编辑器要能单独移除。修改标题、重排、保存、重开和导出纯放映版时检查页面身份与讲解步骤。
- **PPTX**　从可复现的复杂页面入手。优先原生文本、表格、独立图片和简单形状。报告保真度、回退到图片的区域和真实办公软件的编辑结果。
- **宿主适配**　欢迎提交 Codex、Claude Code、Cursor、Antigravity、OpenCode、DeepSeek Harness、Z Code、WorkBuddy 的安装与使用记录。注明实际产品、版本、系统、技能发现路径、文件读写和浏览器能力。这是待测清单。不要把模型能回答问题视作客户端已能生成文件。

## 在仓库根目录检查

```sh
python -m unittest discover -s tests -v
node --check .agents/skills/ppt-design-engineer/assets/deck-stage.js
python tools/build_release.py
```

打包脚本只生成 `output/ppt-design-engineer.zip`，读取 Git 已跟踪的 Skill 文件的工作区内容。新增文件先暂存，发布前从干净的提交重新构建，检查八份配方、索引和两个上游许可。

浏览器检查需要本机有相应浏览器。舞台和转稿测试直接使用 `tests/fixtures/` 下的测试稿。

```sh
npm install --no-save --package-lock=false playwright-core@1.66.0
node tests/stage.cjs chrome
node tests/stage.cjs msedge
node tests/editor-example.cjs
node tests/editor.cjs chrome
node tests/editor.cjs msedge
```

编辑器测试稿生成在 `output/rain.edit.html`，仅供本地验证。

按[转稿说明](.agents/skills/ppt-design-engineer/references/pptx-export.md)安装可选依赖。运行 Python 全套测试前设置 `PPTX_EXPORT_CHANNEL` 为 `chrome` 或 `msedge`，启用浏览器改字、调序、纯稿下载和 PPTX 转稿的联合检查。未设置时会跳过这些测试。

单独验证转稿时，在仓库根目录运行 `python .agents/skills/ppt-design-engineer/scripts/export_pptx.py tests/fixtures/export/index.html --out output/inks`。生成的演示文稿、校样和报告留在本地。

## 改动 Skill 后的对话检查

| 试用请求 | 预期行为 |
|---|---|
| 把附件做成下周汇报的 PPT | 首轮合并询问格式和影响结果的缺口，不要求逐项选择风格参数 |
| 用学院模板做 PPTX，先试排第三页 | 直接给真实样页，保留模板，等确认 |
| 用 HTML 讲清产品内部结构，教室断网，直接做完 | 自主判断是否值得做剖面或旋转，对比静态替代，检查离线可用，无需再次等待确认 |
| 只改第二页数字 | 找出依赖该数字的图和结论，提示冲突，保护其他页面 |
| 把定稿网页转成 PPTX | 跳过风格探索，逐页核对可见状态、可编辑对象和静态替代项 |
