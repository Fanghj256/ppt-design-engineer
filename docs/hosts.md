# 在八款 Agent 中使用 PPT Design Engineer

第一次试用，只需要一个空项目和下面的两句虚构材料。**不要上传私有讲稿、客户模板或整个工作区**。技能装在本地时，宿主仍可能把对话和读取的文件发给远端模型。使用真实材料前，请先核对数据处理方式和分享权限。

## 把文件夹放在哪里

1. 从 [Releases](https://github.com/Fanghj256/ppt-design-engineer/releases) 下载 `ppt-design-engineer.zip` 并解压。也可以直接用仓库里的 [ppt-design-engineer](../.agents/skills/ppt-design-engineer/) 文件夹。
2. 在下表选一行。建议先用项目目录，只有希望其他项目也能用时才选用户目录。项目路径从宿主打开的项目根目录算起，`~` 代表你的用户主目录。表中列的是**父目录**，缺少时可手动创建。若宿主已经能找到仓库里的技能，跳过复制。
3. 把整个 `ppt-design-engineer` 文件夹放进去，保留脚本、参考资料和许可。例如 Claude Code 项目中应看到 `.claude/skills/ppt-design-engineer/SKILL.md`。如果解压后出现两层同名文件夹，只取直接包含 `SKILL.md` 的内层。不要同时安装多份同名技能或覆盖已有改动。
4. 在该项目新开会话，用对应入口选中技能，再发送下方试用请求。找不到时先检查目录层级、文件名大小写和是否启用，必要时重开客户端。

### 官方文档支持范围

每行链接均指向一手资料。表中列出的是可选路径，未穷举兼容目录。核查日期指查阅文档的日期。下表不代表逐台安装成功。

| 产品及官方依据 | 项目目录 | 用户目录 | 如何加载 | 核查日期 |
|---|---|---|---|---|
| [OpenAI Codex（CLI / IDE 扩展）](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `~/.agents/skills/` | 从当前目录向上查到仓库根目录。用 `/skills` 查看，输入 `$` 选择 `ppt-design-engineer` | 2026-12-15 |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` | 输入 `/ppt-design-engineer`，也可按任务描述自动匹配 | 2026-12-15 |
| [Cursor 2.4 更新记录](https://cursor.com/changelog/2-4) · [技能目录](https://cursor.com/docs/context/skills) | `.cursor/skills/` | `~/.cursor/skills/` | 在 Agent 对话输入 `/` 搜索技能。原文档现跳转到 Grok Build，此处只采用 Agents Window 一栏，终端的目录另列 | 2026-12-15 |
| [Google Antigravity（App 本地工作区）](https://antigravity.google/docs/skills/) | `.agents/skills/` | `~/.gemini/config/skills/` 或 `~/.agents/skills/` | 输入 `/ppt-design-engineer`，或由 Agent 匹配任务。可点击技能标签查看来源 | 2026-12-15 |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills/`，兼容 `.agents/skills/` | `~/.config/opencode/skills/` | 请 Agent 用 `skill` 工具加载 ID 为 `ppt-design-engineer` 的技能，检查调用记录 | 2026-12-15 |
| [DeepSeek Harness（dsh）](https://github.com/deepseek-ai/deepseek-harness) · [目录](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md) · [调用](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/client/ui-skill/README.md) | `.dsh/skills/` 或 `.agents/skills/` | 默认 `~/.dsh/skills/` 或 `~/.agents/skills/` | 需要文件系统技能提供程序和技能注册服务。使用默认搜索目录时，在 Web 输入框用 `/` 选择技能。自定义插件组合可能关闭默认目录 | 2026-12-15 |
| [ZCode（常写作 Z Code，内置 ZCode Agent）](https://zcode.z.ai/cn/docs/skill) | `.zcode/skills/` | `~/.zcode/skills/` | 在技能页检查启用状态，输入 `$` 选中技能，也可自动匹配 | 2026-12-15 |
| WorkBuddy · [项目](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) · [系统设置](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Setting) · [技能导入](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | 代码开发项目用 `.codebuddy/skills/` | 代码开发读取用户级配置，见 [目录说明](https://www.codebuddy.cn/docs/cli/skills) 中的 `~/.codebuddy/skills/` | 代码开发会读取上述配置。普通办公任务可在「技能 → 添加技能 → 上传技能」只选公开技能包，启用后在新任务中选择 | 2026-12-15 |

**本机验证**　2026-12-15 的 Windows 环境中，当前 Codex 会话的可用技能列表已显示本仓库 `.agents/skills/ppt-design-engineer/SKILL.md`，并能读取该文件。仓库目录和临时打包解压的副本都通过了下文的结构检查。未改用户配置。

**尚未确认**　本次未在其他七款客户端实际加载，也未单独测试 Codex CLI、IDE 扩展或用户级安装。WorkBuddy 普通办公任务手动复制的固定目录、各客户端对当前 ZIP 的直接导入、远端会话的同步行为均未实测。没有启动额外模型会话或验证八端的文件生成、浏览器预览与导出能力。

## 用同一段话试一次

> 请使用 ppt-design-engineer。给新同学做一次 3 分钟的课堂汇报。虚构材料如下。上周图书角借出 20 本书，本周借出 30 本。只知道借出量，不知道读者人数。先告诉我读到了哪份技能说明，再问我开始前需要确认的问题。不要联网、上传或生成文件。

先看宿主是否显示选中的技能、调用记录或实际读取的 `SKILL.md`，再看它是否询问浏览器放映、PowerPoint/WPS 或两种都要。仅凭回答像样，无法确认技能加载。若要继续，可以回复「只用离线 HTML，用文字描述一页对比稿，先别写文件」。检查它是否保留了“借出量”和“人数”的区别。

**没有原生技能入口时**，把解压后的文件夹放进允许读取的本地项目，在试用请求前加一句「先读 `ppt-design-engineer/SKILL.md`，按需从同一文件夹读取相对链接指向的参考资料」。如果只能聊天，可复制公开的 [SKILL.md](../.agents/skills/ppt-design-engineer/SKILL.md) 正文和相关参考段落，请它返回文字方案。这样可以试设计流程，脚本执行与文件交付仍依赖宿主工具。

## 可选的离线目录检查

无需 Python 也可以使用技能。想检查解压是否完整时，下载[检查脚本](../tools/check_install.py)或使用仓库源码。脚本位于仓库的 `tools/`，独立技能 ZIP 不含它。装有 Python 3 的用户可以在仓库根目录打开终端，运行下列命令。单独下载脚本时将 `tools/check_install.py` 换成脚本所在路径。

```sh
python tools/check_install.py ".agents/skills/ppt-design-engineer"
```

检查另一份解压目录时，把引号内的内容换成直接包含 `SKILL.md` 的本地文件夹路径，保留引号。Windows 可用 `py -3`，macOS 或 Linux 可用 `python3` 代替 `python`。

- **目录检查通过**（退出码 0）表示基础结构、入口头部和常见 Markdown 行内相对文件链接通过。脚本不检查外部网址、页内锚点、完整 YAML 或 Markdown 语法，也不判断文件内容是否可信。
- **列出问题**（退出码 1）时，先检查是否多解压了一层。缺文件、链接失效或文件为空时，请重新解压完整包到空目录再试。符号链接和 Windows 目录联接请换成普通副本。缺少目录参数时会显示用法（退出码 2）。
- 脚本只读取指定目录中的预期文件和链接目标，不搜索个人目录，不联网、不执行包内脚本、不修改文件或宿主设置。请使用本地磁盘，避免映射网络盘或按需下载的云盘目录。

维护者可在仓库根目录离线运行 `python -B -m unittest discover -s tests -p test_install.py -v`。测试在临时目录制作副本，不需要模型、API 密钥或客户端。
