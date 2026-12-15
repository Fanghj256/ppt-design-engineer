# 把 3D 素材放进一页演示稿

[飞书教程 · Spline 操作图](https://vupyskvyxk.feishu.cn/wiki/IouWw3ihmihAsXkNILdc6DZ2nhc#JdKMd1ZRqoN0LrxnIlXc3HgfnMg) · [Three.js 示例库](https://threejs.org/examples/) · [讲解控制](present-edit.md)

## 先给出观众能感受到的差异

以介绍一台收音机为例，先看有没有真实产品素材。实物讲解不能用相似的社区模型冒充。

| 观众看到什么 | 如何做好这页 | 交回物 |
|---|---|---|
| 开场时可绕着产品看，用户喜欢某个现成场景 | Spline，沿用已有灯光、材质、镜头和交互 | 允许嵌入的公开场景链接或完整 iframe，另备静帧 |
| 按下一步转向背面，再聚焦接口，随时能退回 | Three.js 加载有权限使用的模型，镜头由网页控制 | GLB 或完整 glTF 资源包、关注点和初始视角 |
| 观众只需要看清外形和标注，或演示机器性能有限 | 使用正面和背面两张真实渲染图，标注保持可编辑 | 授权静帧和标注文字 |

优先用现有素材。模型不明确时可先给两个能打开的候选，指出各自适合的视角、是否可改和下载条件。选中后再做适配。缺少登录权限时直接提供下面对应的一段操作说明。

## 路线 A · 复用 Spline 场景

1. 打开 [Spline Community](https://app.spline.design/community)，用具体对象或材质搜索，如 radio、transparent glass、orbital system。打开项目，先试拖动与缩放。检查作者、使用说明、是否有 Remix 入口以及是否允许在预期场合使用。
2. 有合适的项目且允许复用时，登录后点 **Remix** 进入个人副本。若只收到社区详情链接，先把它作为选型参考。需要公开嵌入时单独确认可见范围，不把私有项目直接发布。
3. 在副本里先设好镜头。若标题在左，确认主体和可点区域在右。通过 [Play Settings](https://docs.spline.design/exporting-your-scene/play-settings) 检查背景、交互、缩放和滚动，避免滚轮与翻页冲突。记录默认视角并准备一张授权静帧。
4. 按 [Spline 官方导出说明](https://docs.spline.design/exporting-your-scene/web/exporting-as-public-ur-ls) 进入 **Export → Public URL**。允许发布时生成链接，复制 **Embed / Copy Embed** 的完整 iframe 或分享 Public URL。之后更新场景，按需点 **Update Public URL**。不要交付账户编辑地址或登录凭证。
5. 将嵌入地址、希望放置的页和用途交给制作端。示例请求如下。

> 把这个场景放在「产品结构」页右侧，标题和图注保留在左侧。观众可以拖动。场景加载前显示产品正面图，退出交互后翻页笔能继续工作。附件是静帧和嵌入代码。

### 制作端如何接入

- 核对 iframe 的来源和参数，按可信的导出地址构建带标题的容器。保留固定比例和预留空间，旁边放独立的「进入交互」「返回讲解」「使用静态图」操作。背景装饰默认不接收指针。
- 跨域 iframe 内的按键不会自然冒泡到母页。不要依赖父页面截获内部 Escape，给观众能点到的外部退出按钮。退出后把焦点还给舞台。需要逐步控制内部对象时，先验证该资源是否提供对应接口，缺少接口时用本地模型或预渲染视角。
- 在未登录的演示环境实测访问。iframe 的 load 事件不能证明场景已经画出来。静帧放在本地并允许随时切回。在线嵌入依赖网络，离线需要另行准备素材。可核对项目是否支持并获准使用 [自托管导出](https://docs.spline.design/exporting-your-scene/web/exporting-as-self-hosted-project)。

## 路线 B · 自有模型或可下载模型

1. 有用户提供的模型时，先检查尺寸、朝向、材质、命名节点和授权。无指定素材时，可在 [Khronos glTF 样例库](https://github.com/KhronosGroup/glTF-Sample-Assets)挑选适合的实物，用[金属灯具示例](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/AnisotropyBarnLamp/README.md)练习。进入具体模型的 README，查看预览、作者和许可，符合用途时点 **Download GLB**。保留原始出处和署名。样例模型只用于所声明的示范用途。
2. 优先接收打包好的 `.glb`。若为 `.gltf`，把它引用的 `.bin`、纹理等按原目录一起打包。用 [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) 验证加载，检查是否还需外部贴图或压缩解码器。用本地 HTTP 服务试播，验证离线所需脚本、模型和解码器都在包内。
3. 让用户描述讲解重点即可。制作端根据场景计算构图，记录每一步的相机位置、目标、可见对象和字幕。聚焦零件前检查它能否单独选中。模型只有一张合并网格时，优先用镜头或标注，避免承诺拆件动画。
4. 例如「整体 → 背面 → 接口细节」。每步都可从任意状态直接重建。用户转动模型后，提供「回到本步」，避免手动位置影响后续讲解。关闭动效时瞬间切到预设视角。
5. 只在当前页运行渲染。离页取消动画帧、事件与控制器，销毁时释放独占的几何、材质和纹理。反复进出、断网、失去 WebGL 时，逐项核对图注、镜头、焦点和静帧。

## 一次收齐交接信息

只补未给出的内容。可直接代用户填写「页名／想让观众看清的细节／素材链接或文件／可否公开／演示环境／备用画面」。记录资源的作者、来源、许可、实际使用文件和依赖。无法访问资源时继续做正文与静态替代，交付说明指出缺少的具体交互。
