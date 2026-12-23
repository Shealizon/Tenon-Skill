# 环境与模型连接

## 发现已有环境

`check` 是只读探测。`existing_cli` 是当前 PATH 中的命令，`managed` 是 Skill 托管的 Python 环境，`packages` 只列后者。`installed_in_elan` 表示指定版本是否已注册，缺少 Elan 时为 `null`。检测到 Codex 可执行文件后仍要核对登录状态。

- 已在使用某个项目或虚拟环境，先用原环境的 `tenon tools --all --json` 和 `tenon list --json` 确认接口与数据目录。继续用原命令。当前环境可用时无需重装或迁移。`cli` 优先使用托管环境。尚未安装托管核心且没有指定 `TENON_WHEELHOUSE` 时，它会核对 PATH 中的 Tenon 工具目录后复用该命令。空参数 `cli` 只显示帮助。
- 默认程序目录为 `${XDG_DATA_HOME:-$HOME/.local/share}/tenon-skill`，用 `TENON_SKILL_HOME` 可指定独立位置。`core` 只安装核心，`panel` 安装核心和面板，`open` 启动交互面板。重复安装会复用相同版本和校验值。路径中已有匹配版本的 `tenon-desktop` 且尚无托管面板时，`open` 可以直接复用。
- 打开、查询和关闭交互面板对应 `open`、`status` 和 `stop`，均支持 `--home "$home"`。命令返回本机地址和运行状态。重复打开同一目录时检查 `reused` 和 `pid`。若浏览器未显示，直接提供 `url`。若 `available=false`，当前环境没有匹配的启动器，无法据此判断其他安装的状态。不要通过进程名批量结束服务。
- 本地发行包将 `wheels/` 放在 Skill 目录、仓库根目录或与 `Tenon-Skill/` 同一级。自动查找时只接受 `scripts/SHA256SUMS` 锁定的 wheel。若用户指定了另一份可信的本地构建，在 `core`、`panel` 或 `open` 后加 `--wheelhouse "/绝对路径/wheels"`，或指定 `TENON_WHEELHOUSE`，此时使用指定目录内的 `SHA256SUMS`。缺少文件或校验失败时停止，核对来源。
- 未找到本地 wheel 目录时，安装器使用 PyPI，并核验固定版本与 SHA-256。0.22.0 上架前需使用本地发行包。仅 wheel 安装可完全离线。Lean、Mathlib 和模型登录可能需要网络。
- 首次打开面板时，浏览器首选语言为中文则显示简体中文，其他语言显示英文。之后在「设置」中切换。分享项目链接时可用 `lang=zh-CN` 或 `lang=en` 指定显示语言，保留链接的其他查询参数。
- 核心默认在 `${XDG_STATE_HOME:-$HOME/.local/state}/tenon` 管理研究项目。演示单独放在托管目录的 `demo` 下，每次执行 `demo` 都新建一个运行。保留项目数据，更新环境与清理数据分开处理。
- 若本机已有可用的 Lean 和 Lake 且版本匹配，可以直接跳到示例。`lean` 会复用 Elan 管理的 4.35.0，缺少时通过 [Elan](https://github.com/leanprover/elan) 安装指定工具链，保持默认工具链与 shell 配置不变。工具链下载不是模型请求。

## 处理安装障碍

1. 先找已有 `python3`、`python3.12` 或 `uv`。若已有 uv，可用 `uv run --no-project --python 3.12 "$S/scripts/bootstrap.py" core` 安装核心。Linux 上若创建 venv 提示缺少 ensurepip，安装对应发行版的 Python venv 组件后重试。没有 Python 时通过[Python 官方安装包](https://www.python.org/downloads/)或可用的系统包管理器准备。Windows 使用用户已有的 WSL Linux 环境。
2. 需要安装 Elan 时使用 `curl`、`sh` 和系统解包工具。在新终端中可临时使用 `export PATH="$HOME/.elan/bin:$PATH"`。自定义 Elan 目录沿用 `ELAN_HOME`。已有 Lake 工程先检查其 `lean-toolchain`。
3. 区分代码下载、Python 构建依赖、Lean 工具链和 Mathlib 依赖四类网络错误。校验不符时停止对应安装，核对提交和来源。需要离线使用时可用用户提供的可信本地源码与 wheel，在独立虚拟环境中安装，再用其中的 `tenon`。
4. `--system-env mathlib` 需要已准备的同版依赖。优先复用用户的 Lake 根目录或已准备的预设。运行 `tenon preset systems --json` 查询已有环境，必要时用 `tenon preset install mathlib --json` 准备 Mathlib。大型依赖首次获取需额外网络、磁盘与编译时间。

## 选择模型

- 直接提交本地 Lean 证明和查看历史无需启动 Tenon 的模型任务。`doctor --json` 的 `ok=false` 可能仅表示 Codex 尚未登录，按 `lean`、`lake`、`codex`、`login` 或 `api_hosts` 分项处理。
- 已配置模型时沿用项目设置。选择 Codex 时用 `tenon connection list --json` 查看 `codex_login`，用 `tenon doctor --json` 核实 Tenon 工作区登录，需要授权时执行 `tenon connection login codex`，由用户完成身份验证。可通过 `TENON_CODEX` 或 `start --codex` 指定已有可执行文件。
- 使用 `tenon connection list --json` 查看当前连接和版本。用户选择自定义 API 时，用本机受信任的凭据输入工具将带有 version 和 connection 的 JSON 通过标准输入交给 `tenon connection save --input - --json`。用 `tenon connection defaults --input - --json` 设置默认模型与角色覆盖。Linux 上密钥存储需要可用的 Secret Service 与 `secret-tool`。不要让用户把密钥贴进对话、命令行、仓库或日志。
- 自动协作会向所选提供方发送相关数学材料。优先使用用户允许的输入范围和预算。`--owner human` 说明委托方式，`resume` 仍会启动自动任务。只做本地验证时使用 `demo`、手动工作流或离线角色 API。
