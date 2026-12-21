# Tenon Skill

**让 Codex 等智能体带你完成第一个 Lean 证明。** 你提供题面、论文或已有工程，智能体负责检查环境、下载 [Tenon](https://github.com/Shealizon/Tenon)、核对证明结果，并在你需要时接入[可视化面板](https://github.com/Shealizon/Tenon-Panel)。

[仓库合集](https://github.com/stars/Shealizon/lists/tenon) · [Skill 文件](skills/tenon/SKILL.md) · [环境与连接](skills/tenon/references/setup.md) · [Agent 操作手册](skills/tenon/references/agent.md)

## 只需发给智能体一句话

在能操作本机的 Codex 或其他智能体里粘贴下面这段话。

> 请安装 https://github.com/Shealizon/Tenon-Skill/tree/main/skills/tenon 里的 Tenon Skill。直接阅读安装后的 SKILL.md，检查我的环境，先完成一个不调用模型的本地 Lean 示例。面板等我需要再装。

首次安装需要 macOS 或 Linux、Python 3.9 及以上版本，以及下载依赖的网络。智能体会检查已有工具，在独立环境安装核心，准备 Lean 4.35.0 和 Lake，再用 `rfl` 证明自然数满足 `n + 0 = n`。看到 `Demo.addZero` 和 `accepted=true` 时，证明已完成核验。

## 接下来可以这样说

| 想做的事 | 对智能体说 |
| --- | --- |
| 查看刚才的证明 | 「打开刚才那个示例的只读面板，带我找到 Lean 代码。」 |
| 从自己的问题开始 | 「$tenon 帮我把下面的问题整理成 Lean 命题。先列出假设和证明路线，等我确认再调用模型。」 |
| 使用论文和项目 | 「只做论文中的定理 2，使用当前 Lake 工程作为背景，保留原文件。」 |
| 控制自动协作 | 「使用已配置的连接，先给 20 轮响应、两个模型并发名额。启动后告诉我怎么查看进度。」 |
| 继续已有任务 | 「找出上次的运行，检查受阻原因和剩余预算，保留已证的引理。」 |
| 核对交付 | 「列出原目标、实际用到的引理和 Lean 核验结果。告诉我还有哪些陈述需要人工复核。」 |

示例保存在单独的数据目录，重开面板时让智能体使用之前返回的 `home` 和 `id`。正式项目可以使用已登录的 Codex CLI，或在交互面板配置 API 连接。自动运行会使用所选模型的额度。

## 安装到支持 Skills 的客户端

Codex 用户可以通过内置 Skill Installer 安装 [skills/tenon](https://github.com/Shealizon/Tenon-Skill/tree/main/skills/tenon)。也可把这个子目录放入用户级 `~/.agents/skills/tenon` 或项目级 `.agents/skills/tenon`。再次打开会话后输入 `$tenon` 即可使用。[Codex 技能目录说明](https://developers.openai.com/codex/skills/)

其他本机智能体可以直接读取 [SKILL.md](skills/tenon/SKILL.md)，从该目录解析 `scripts/` 与 `references/`。从仓库根目录可分步执行以下命令。

```sh
python3 skills/tenon/scripts/bootstrap.py check
python3 skills/tenon/scripts/bootstrap.py core
python3 skills/tenon/scripts/bootstrap.py lean
python3 skills/tenon/scripts/bootstrap.py demo
```

`check` 只探测环境。`core` 和 `panel` 分开安装，固定对应的 GitHub 提交并校验下载摘要。`lean` 复用或安装指定工具链。`demo` 在独立目录中创建并核验一个新项目。需要面板时将下面的 `home` 和 `id` 换成示例输出的对应值。

```sh
python3 skills/tenon/scripts/bootstrap.py panel
python3 skills/tenon/scripts/bootstrap.py cli monitor --home "$home" --run "$id" --detach --json
```

## 面向 Agent 的接口

| 入口 | 内容 |
| --- | --- |
| [CLI](https://github.com/Shealizon/Tenon/blob/main/docs/CLI.md) | 命令、输入、运行状态、退出码、预算、暂停和恢复 |
| [Python 与角色 API](https://github.com/Shealizon/Tenon/blob/main/docs/API.md) | 工具发现、权限、参数、版本冲突、事件和验收 |
| [面板 HTTP API](https://github.com/Shealizon/Tenon-Panel/blob/main/docs/API.md) | 本地服务、运行快照、分页、Lean 库和交互操作 |
| [可执行示例](skills/tenon/scripts/demo.py) | 用本地 Session 读取草稿、试检、提交和核对交付 |

[对比实验](https://github.com/Shealizon/Tenon/tree/main/docs/benchmarks)收录不同规模问题的交付率、时间和用量。可在浏览器中[从主界面回放三维挂谷猜想的选题、委托和证明过程](https://shealizon.github.io/Tenon-Panel/examples/kakeya/?opening=home&play=1)，或下载[独立 Lean 工程](https://github.com/Shealizon/Kakeya-Lean)复核。

## 验证安装流程

维护者可运行 `python3 tests/smoke.py`。测试在临时目录下载核心并验收本地证明，要求 Elan 已安装 Lean 4.35.0。加 `--panel` 会在证明完成后安装面板，核对只读页面使用同一份结果。

## 许可证

[MIT](LICENSE)
