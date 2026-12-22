# 环境与模型连接

## 发现已有环境

`check` 是只读探测。`existing_cli` 是当前 PATH 中的命令，`managed` 是 Skill 托管的 Python 环境，`packages` 只列后者。`installed_in_elan` 表示指定版本是否已注册，缺少 Elan 时为 `null`。检测到 Codex 可执行文件后仍要核对登录状态。

- 已在使用某个项目或虚拟环境，先用原环境的 `tenon tools --all --json` 和 `tenon list --json` 确认接口与数据目录。继续用原命令。当前环境可用时无需重装或迁移。`cli` 子命令始终指向托管环境。
- 默认托管目录为 `${XDG_DATA_HOME:-$HOME/.local/share}/tenon-skill`。可指定 `TENON_SKILL_HOME` 使用独立位置。`core` 与 `panel` 从 Shealizon 的 GitHub 公开仓库下载固定提交，pip 校验归档摘要，在同一环境安装 0.21.0 版的核心与可选面板。首次构建还需获取构建依赖。重复安装会复用相同版本。
- 首次打开面板时，浏览器首选语言为中文则显示简体中文，其他语言显示英文。之后在「设置」中切换。分享项目链接时可用 `lang=zh-CN` 或 `lang=en` 指定显示语言，保留链接的其他查询参数。
- 核心默认在 `${XDG_STATE_HOME:-$HOME/.local/state}/tenon` 管理研究项目。演示单独放在托管目录的 `demo` 下，每次执行 `demo` 都新建一个运行。保留项目数据，更新环境与清理数据分开处理。
- 若本机已有可用的 Lean 和 Lake 且版本匹配，可以直接跳到示例。`lean` 会复用 Elan 管理的 4.35.0，缺少时通过 [Elan](https://github.com/leanprover/elan) 安装指定工具链，保持默认工具链与 shell 配置不变。工具链下载不是模型请求。

## 处理安装障碍

1. 先找已有 `python3`、`python3.12` 或 `uv`。可用 `uv python find 3.12` 定位解释器，用返回的绝对路径执行脚本。Linux 上若创建 venv 提示缺少 ensurepip，安装对应发行版的 Python venv 组件后重试。没有 Python 时通过[Python 官方安装包](https://www.python.org/downloads/)或可用的系统包管理器准备。Windows 使用用户已有的 WSL Linux 环境。
2. 需要安装 Elan 时使用 `curl`、`sh` 和系统解包工具。在新终端中可临时使用 `export PATH="$HOME/.elan/bin:$PATH"`。自定义 Elan 目录沿用 `ELAN_HOME`。已有 Lake 工程先检查其 `lean-toolchain`。
3. 区分代码下载、Python 构建依赖、Lean 工具链和 Mathlib 依赖四类网络错误。校验不符时停止对应安装，核对提交和来源。需要离线使用时可用用户提供的可信本地源码与 wheel，在独立虚拟环境中安装，再用其中的 `tenon`。
4. `--system-env mathlib` 需要已准备的同版依赖。优先复用用户的 Lake 根目录或已准备的预设。需要新建时可在交互面板「Lean 环境」中准备 Mathlib。大型依赖首次获取需额外网络、磁盘与编译时间。

## 选择模型

- 直接提交本地 Lean 证明和查看历史无需启动 Tenon 的模型任务。`doctor --json` 的 `ok=false` 可能仅表示 Codex 尚未登录，按 `lean`、`lake`、`codex`、`login` 或 `api_hosts` 分项处理。
- 已配置模型时沿用项目设置。选择 Codex CLI 时用 `codex login status` 核实登录，必要时请用户在登录页面完成身份验证。可通过 `TENON_CODEX` 或 `start --codex` 指定已有可执行文件。
- 用户选择自定义 API 时，打开 `tenon monitor --interactive --detach --json`，引导其在「设置 → 账号与模型」中添加连接、测试并选为默认，随后创建使用该连接的新运行。Linux 上密钥存储需要可用的 Secret Service 与 `secret-tool`。不要让用户把密钥贴进对话、命令行、仓库或日志。
- 自动协作会向所选提供方发送相关数学材料。优先使用用户允许的输入范围和预算。`--owner human` 说明委托方式，`resume` 仍会启动自动任务。只做本地验证时使用 `demo`、手动工作流或离线角色 API。
