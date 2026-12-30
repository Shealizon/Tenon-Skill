# Tenon Skill

[English](README.md)

**通过 Codex 等能操作本机终端的智能体使用 [Tenon](https://github.com/Shealizon/Tenon/blob/main/README.zh-CN.md)。** 智能体优先复用已有命令行工具。Pilot、文献管理、证明和导出均可在未安装面板的环境中运行。

[下载 0.23.1 安装包](https://github.com/Shealizon/Tenon-Skill/releases/tag/v0.23.1)。离线包附带内核和面板，在解压目录下保留相邻的 `Tenon-Skill/` 和 `wheels/`。只下载技能源码时，首次安装会从 PyPI 获取软件包。

安装器用 SHA-256 锁定两个 0.23.1 wheel，支持 macOS 和 Linux。Windows 请使用[原生套件](https://github.com/Shealizon/Tenon-Panel/blob/main/docs/Windows.md)。

## 先试跑一个证明

```text
请用当前目录中的 Tenon Skill 检查本机环境，运行一个不调用模型的 Lean 示例。等我需要查看证明图时再装面板。
```

这个示例用 `rfl` 证明任意自然数 `n` 都满足 `n + 0 = n`。看到 **`Demo.addZero`** 和 **`"accepted": true`**，就说明证明通过了 Lean 核验。整个示例在本机运行，Tenon 不消耗模型额度。

- **按需安装**。智能体先检查你已有的工具，准备好 Tenon 核心和 Lean 环境。等你想看证明图时，再安装[交互面板](https://github.com/Shealizon/Tenon-Panel/blob/main/README.zh-CN.md)。
- **自己决定证明范围和预算**。你可以直接给出一道题、一篇 TeX 论文或已有的 Lake 工程，也可以只选其中一条定理，先核对假设，再指定模型响应轮数和并发上限。
- **随时继续证明**。智能体可以找出同时卡住几条分支的引理，查看哪些 Lean 声明已经通过核验，再从原项目继续证明。

[仓库合集](https://github.com/stars/Shealizon/lists/tenon) · [回放三维挂谷猜想的证明过程](https://shealizon.github.io/Tenon-Panel/examples/kakeya/?opening=home&play=1) · [独立 Lean 工程](https://github.com/Shealizon/Kakeya-Lean/blob/main/README.zh-CN.md) · [对比实验](https://github.com/Shealizon/Tenon/blob/main/docs/benchmarks/README.zh-CN.md)

## 按需打开图形工作区

用智能体打开这个目录，发送一句话。体验本地版本时，保留 `Tenon-Skill/` 旁的 `wheels/` 目录。

```text
请用当前目录中的 Tenon Skill 安装并打开 Tenon 面板，把本机链接发给我。
```

智能体会在浏览器中打开 [Tenon 面板](https://github.com/Shealizon/Tenon-Panel/blob/main/README.zh-CN.md)。首次进入时，按向导检查依赖、连接模型、设置运行偏好。再次打开同一工作区会复用已有服务。如果浏览器没有切到前台，点击智能体回复中的链接即可。

## 接下来可以这样说

| 你想做什么 | 发给智能体的话 |
| --- | --- |
| 查看刚才的证明 | 打开刚才那个示例的只读面板，带我找到 `Demo.addZero` 的证明。 |
| 尝试自己的问题 | 把下面的问题写成 Lean 命题，先给我看假设和证明路线，等我确认再启动自动证明。 |
| 证明论文中的一部分 | 只证明 `paper.tex` 里的定理 2。在当前 Lake 工程的副本里完成证明，保留原文件。 |
| 控制预算 | 用我配置好的模型，最多接收 20 轮成功响应，同时最多发两个请求。启动后告诉我怎么看进度。 |
| 接着上次做 | 找出上次的运行，先看看卡在哪一步、还剩多少预算，再继续证明。 |
| 核对结果 | 列出每个原始命题对应的 Lean 声明和实际用到的引理，标出还需要对照论文复核的陈述。 |

自动证明前可用 `tenon connection list --json` 检查连接。支持 `tenon connection login codex` 登录和通过标准输入设置 API 连接。Tenon 会把相关数学材料发给你选定的服务商并使用模型额度。详见[环境与模型连接](skills/tenon/references/setup.md)。

## 把 Skill 装进你的智能体

如需 GitHub 上已发布的版本，把这句话发给 Codex。

```text
请从 https://github.com/Shealizon/Tenon-Skill 安装 skills/tenon，检查本机命令行工具，按需安装 Tenon 核心。
```

使用本地版本时，先从当前目录运行安装脚本。把 [skills/tenon](skills/tenon/) 复制到 `~/.agents/skills/tenon`，所有项目都能使用。只想在当前项目使用时，复制到项目下的 `.agents/skills/tenon`。重新打开会话后输入 `$tenon` 即可调用。详见 [Codex 技能目录说明](https://developers.openai.com/codex/skills/)。

其他能操作本机的智能体可以直接读取 [SKILL.md](skills/tenon/SKILL.md)。保留同一目录下的 `scripts/` 和 `references/` 即可。

## 命令行操作

在 macOS 或 Linux 上使用带 `venv` 的 Python 3.9 及以上版本。进入 Tenon-Skill 仓库根目录。离线安装 0.23.1 时，将配套的 `wheels/` 和 `Tenon-Skill/` 放在同一目录下。要指定另一份可信的本地安装包，把 `TENON_WHEELHOUSE` 设为存放 wheel 和 `SHA256SUMS` 的目录绝对路径。

```sh
setup=skills/tenon/scripts/bootstrap.py
python3 "$setup" check
python3 "$setup" core
python3 "$setup" cli tools --all --json
```

`python3 "$setup" open` 会复用 PATH 中版本匹配的 `tenon-desktop`，或在独立的 Python 环境里安装核心与面板。命令返回本机地址、进程 ID 和是否复用已有服务。本地 wheel 支持离线安装这两个包。其他依赖和模型登录可能需要网络。

| 目标 | 命令 |
| --- | --- |
| 检查现有环境 | `python3 "$setup" check` |
| 启动并仅返回链接 | `python3 "$setup" open --no-browser` |
| 找回当前面板地址 | `python3 "$setup" status` |
| 关闭该工作区的面板 | `python3 "$setup" stop` |

为 `open`、`status` 或 `stop` 加上 `--home "/工作区路径"` 可以指定其他工作区。为 `open` 加上 `--run "$id"` 可定位到具体项目。关闭面板后，独立运行的证明任务会继续执行。

### 只装核心，试跑示例

想先体验 Lean 时，可以从这一步开始。在同一个终端中执行以下命令。

```sh
setup=skills/tenon/scripts/bootstrap.py
python3 "$setup" core
python3 "$setup" lean
demo=$(python3 "$setup" demo)
printf '%s\n' "$demo"
```

`lean` 通过 Elan 复用或安装 Lean 4.35.0 和 Lake。每次执行 `demo` 都会在独立目录新建一个项目。保存输出中的 `home` 和 `id`，就可以在需要时打开同一份证明的只读面板。

```sh
home=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["home"])' "$demo")
id=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["id"])' "$demo")
python3 "$setup" panel
python3 "$setup" cli monitor --home "$home" --run "$id" --open
```

在终端按 Ctrl+C 即可关闭只读服务。证明仍保存在原目录中。

## 接入其他 Agent

用 `python3 "$setup" cli` 调用托管环境中的 Tenon。完成示例后可以查看可用工具和验收结果。

```sh
python3 "$setup" cli tools --all --json
python3 "$setup" cli delivery show --home "$home" --run "$id" --json
```

| 资料 | 用途 |
| --- | --- |
| [Agent 操作手册](skills/tenon/references/agent.md) | 选择输入方式、限制预算、恢复运行、核对交付 |
| [CLI](https://github.com/Shealizon/Tenon/blob/main/docs/CLI.md) | 跟进事件、查询状态、处理退出码 |
| [Python 与角色 API](https://github.com/Shealizon/Tenon/blob/main/docs/API.md) | 发现工具、授权角色、处理并发修改 |
| [可执行示例](skills/tenon/scripts/demo.py) | 用 Python `Session` 读取草稿、试检、提交证明和核对结果 |
| [面板 HTTP API](https://github.com/Shealizon/Tenon-Panel/blob/main/docs/API.md) | 读取运行快照、分页查询事件、获取已核验的 Lean 源码 |

## 验证安装流程

用 Elan 安装好 Lean 4.35.0 后，运行 `python3 tests/smoke.py --panel` 检查首次安装、证明核验和只读面板。运行 `python3 tests/desktop.py /安装包目录/wheels` 检查首次配置、重复启动、关闭和损坏包拦截。两项测试均使用临时工作区。

安装器会核对每个 wheel 的 SHA-256 摘要。准备发布时，对最终分发的安装包运行 `python3 scripts/pin_wheels.py /安装包目录/wheels` 生成校验清单。

## 许可证

[MIT](LICENSE)
