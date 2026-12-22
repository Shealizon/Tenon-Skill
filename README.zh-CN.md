# Tenon Skill

[English](README.md)

**Tenon Skill 帮你把多 Agent 协作的 Lean 4 证明框架 [Tenon](https://github.com/Shealizon/Tenon/blob/main/README.zh-CN.md) 接入常用的智能体。** 第一次使用时，把下面这段话发给 Codex 等能操作本机的智能体即可。

```text
请从 https://github.com/Shealizon/Tenon-Skill 安装 skills/tenon，检查本机环境，运行一个不调用模型的 Lean 示例。等我需要查看证明图时再装面板。
```

这个示例用 `rfl` 证明任意自然数 `n` 都满足 `n + 0 = n`。看到 **`Demo.addZero`** 和 **`"accepted": true`**，就说明证明通过了核验。整个示例在本机运行，Tenon 不消耗模型额度。

- **按需安装**。智能体先检查你已有的工具，准备好 Tenon 核心和 Lean 环境。等你想看证明图时，再安装[交互面板](https://github.com/Shealizon/Tenon-Panel/blob/main/README.zh-CN.md)。
- **自己决定证明范围和预算**。你可以直接给出一道题、一篇 TeX 论文或已有的 Lake 工程，也可以只选其中一条定理，先核对假设，再指定模型响应轮数和并发上限。
- **随时继续证明**。智能体可以找出同时卡住几条分支的引理，查看哪些 Lean 声明已经通过核验，再从原项目继续证明。

[仓库合集](https://github.com/stars/Shealizon/lists/tenon) · [回放三维挂谷猜想的证明过程](https://shealizon.github.io/Tenon-Panel/examples/kakeya/?opening=home&play=1) · [独立 Lean 工程](https://github.com/Shealizon/Kakeya-Lean/blob/main/README.zh-CN.md) · [对比实验](https://github.com/Shealizon/Tenon/blob/main/docs/benchmarks/README.zh-CN.md)

## 接下来可以这样说

| 你想做什么 | 发给智能体的话 |
| --- | --- |
| 查看刚才的证明 | 打开刚才那个示例的只读面板，带我找到 `Demo.addZero` 的证明。 |
| 尝试自己的问题 | 把下面的问题写成 Lean 命题，先给我看假设和证明路线，等我确认再启动自动证明。 |
| 证明论文中的一部分 | 只证明 `paper.tex` 里的定理 2。在当前 Lake 工程的副本里完成证明，保留原文件。 |
| 控制预算 | 用我配置好的模型，最多接收 20 轮成功响应，同时最多发两个请求。启动后告诉我怎么看进度。 |
| 接着上次做 | 找出上次的运行，先看看卡在哪一步、还剩多少预算，再继续证明。 |
| 核对结果 | 列出每个原始命题对应的 Lean 声明和实际用到的引理，标出还需要对照论文复核的陈述。 |

自动证明可以使用已登录的 Codex CLI。要用 API，打开交互面板，在「Pilot 设置 → 模型连接」中添加连接，再到「默认模型」选择系统连接和模型。Tenon 会把相关数学材料发给你选定的服务商并使用模型额度。详见[环境与模型连接](skills/tenon/references/setup.md)。

## 把 Skill 装进你的智能体

在 Codex 中，你可以让 Skill Installer 安装 [skills/tenon](https://github.com/Shealizon/Tenon-Skill/tree/main/skills/tenon)。也可以把这个目录复制到 `~/.agents/skills/tenon`，让所有项目都能使用。只想在当前项目使用时，复制到项目下的 `.agents/skills/tenon`。重新打开会话后输入 `$tenon` 即可调用。详见 [Codex 技能目录说明](https://developers.openai.com/codex/skills/)。

其他能操作本机的智能体可以直接读取 [SKILL.md](skills/tenon/SKILL.md)。保留同一目录下的 `scripts/` 和 `references/` 即可。

## 自己动手运行示例

使用 macOS 或 Linux，准备好 Git 和 Python 3.9 及以上版本。首次下载需要联网。下面的命令按顺序在同一个终端运行。

### 1. 下载 Skill，检查本机环境

```sh
git clone https://github.com/Shealizon/Tenon-Skill.git
cd Tenon-Skill
setup=skills/tenon/scripts/bootstrap.py
python3 "$setup" check
```

`check` 会列出本机已有的工具。安装脚本会给 Tenon 单独创建一个 Python 环境。

### 2. 安装核心，验证第一个证明

```sh
python3 "$setup" core
python3 "$setup" lean
demo=$(python3 "$setup" demo)
printf '%s\n' "$demo"
```

`core` 安装 Tenon 0.18.0。`lean` 通过 Elan 复用或安装 Lean 4.35.0 和 Lake。每次执行 `demo` 都会在单独的示例目录中新建一次运行。看到 `"accepted": true` 后，在终端保存这次运行的数据目录 `home` 和编号 `id`，方便稍后打开同一份证明。

```sh
home=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["home"])' "$demo")
id=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["id"])' "$demo")
```

### 3. 想看证明图时再打开面板

```sh
python3 "$setup" panel
python3 "$setup" cli monitor --home "$home" --run "$id" --open
```

浏览器会以只读方式打开刚才的示例。面板默认显示英文，点顶栏的「中文」切换为简体中文，点「EN」切回英文。在终端按 Ctrl+C 即可关闭本地服务，证明仍保存在原目录中。想和 Pilot 一起开始新项目时，运行 `python3 "$setup" cli monitor --interactive --open`。

安装脚本分别锁定核心和可选面板（0.18.2）的 GitHub 提交，并核对下载文件的 SHA-256 摘要。

## 接入其他 Agent

用 `python3 "$setup" cli` 可以调用独立环境中的 Tenon。完成第 2 步后，即可列出可用工具，读取示例的验收结果。

```sh
python3 "$setup" cli tools --all --json
python3 "$setup" cli delivery show --home "$home" --run "$id" --json
```

| 入口 | 用途 |
| --- | --- |
| [Agent 操作手册](skills/tenon/references/agent.md) | 选择输入方式、限制预算、恢复运行、核对交付 |
| [CLI](https://github.com/Shealizon/Tenon/blob/main/docs/CLI.md) | 跟进事件、查询状态、处理退出码 |
| [Python 与角色 API](https://github.com/Shealizon/Tenon/blob/main/docs/API.md) | 发现工具、授权角色、处理并发修改 |
| [可执行示例](skills/tenon/scripts/demo.py) | 用 Python `Session` 读取草稿、试检、提交证明和核对结果 |
| [面板 HTTP API](https://github.com/Shealizon/Tenon-Panel/blob/main/docs/API.md) | 读取运行快照、分页查询事件、获取已核验的 Lean 源码 |

## 验证安装流程

先用 Elan 安装 Lean 4.35.0，再在仓库根目录运行 `python3 tests/smoke.py`。测试会在临时目录安装核心并核验示例。加上 `--panel`，测试还会在证明完成后安装面板，核对页面打开的是同一次运行。

## 许可证

[MIT](LICENSE)
