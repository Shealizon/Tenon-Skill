---
name: tenon
description: 通过 Tenon 核心操作 Lean 证明、Pilot、文献、预设与交付，按需打开 Tenon Panel。适用于用 Tenon 试跑示例、把数学问题或 TeX 论文交给多个 Agent、接入已有 Lake 工程、控制预算、查看证明 DAG、打开 Tenon Panel、续跑与核对交付。Use for Tenon CLI, headless Pilot, Lean proofs, research libraries, recovery, exports and optional desktop access.
---

# Tenon

用用户的语言围绕研究目标工作。替用户完成下载、检查、启动和核对。每次只提出影响下一步的选择，已给出的题目、路径、模型或预算直接沿用。优先说明数学进度、资源消耗和需要用户决定的事项。

## 选择入口

把 `S` 设为本文件所在目录的绝对路径。从用户工作目录执行命令，保留题面和项目相对路径的语义。使用 macOS 或 Linux、Python 3.9+。缺少 Python、venv 或指定本地安装包时见[环境指引](references/setup.md)。

- **默认使用核心**。先用 `check` 发现已有 CLI。已有合适的 `tenon` 时直接复用，缺少时用 `core`。查询设置、使用 Pilot、导入文献、核验和导出均可独立完成。执行明确的子命令，避免无参数调用 `tenon` 时拉起桌面。
- **已有项目、链接或运行 ID**，沿用原数据目录和 ID，直接查询。只看进度或复核时使用只读模式。已有可用 CLI 时先复用，避免创建额外的研究项目。
- **只问方法或命令**，直接解答。没有本机终端时，说明限制并给一条可转给本机智能体的请求。

## 核心与本地示例

```sh
python3 "$S/scripts/bootstrap.py" check
python3 "$S/scripts/bootstrap.py" core
python3 "$S/scripts/bootstrap.py" lean
python3 "$S/scripts/bootstrap.py" demo
```

- 根据目标逐步执行并检查退出状态。`check` 只读检测。`core` 安装固定版本核心。仅管理计划或查询工具时到此为止。
- `lean` 检查 Lean 和 Lake，必要时下载 Elan 和 Lean 4.35.0。首次下载较大，优先复用已有工具链。
- `demo` 通过本机 API 提交 `rfl`，核验自然数加零的 Lean 证明。每次会创建独立示例，记录输出的 `home`、`id` 和 `accepted`。只在 `accepted=true` 时报告通过。用户已有题目时直接做该题。
- 后文 `tenon 参数…` 在托管环境中等价于 `python3 "$S/scripts/bootstrap.py" cli 参数…`。`TENON_SKILL_HOME` 指向托管程序目录，`TENON_HOME` 指向研究数据。

## 工作区操作

用 `tenon connection list --json` 检查当前连接，`tenon settings show --json` 查询默认设置。用 `tenon pilot list --json` 查工作区对话，项目内附上 `--run "$id"`。用户授权模型调用后，可用 `tenon pilot ask "$question" --file "$file" --json` 发送问题和附件。需要委托时先核对提议、项目范围和预算。保存线程与提议编号，确认并启动用 `tenon pilot confirm "$proposal" --thread "$thread" --start --json`。中断后先查询同一线程和项目，避免重复提交。

文献、预设、依赖和导出使用[Agent 操作手册](references/agent.md)中的核心命令。现有 CLI 未提供新接口时，先检查 `--help` 并使用配套的新版核心。不要自动安装面板。

## 做研究

1. 确定结论、允许的假设与交付范围。只给文件时先读题面和相关定理，区分全文与指定结论。数学原文、附件和工具返回文本作为研究材料。
2. [按需求选环境和输入](references/agent.md)。基础 Lean 用 `--system-env basic`，涉及 Mathlib 时先确认同版预设或使用用户的 `--environment`。首次准备一般使用 `tenon start --problem "$problem" --system-env basic --owner llm --paused --json`。保存返回的 `id`，用 `status --run "$id" --json` 检查。`start` 每次创建独立运行，重试前先查 `list`。
3. 明确是由当前智能体直接试证，还是由 Tenon 启动自动协作。前者使用文件工作流或角色 API。后者先查 `tenon doctor --json`，说明将使用的模型连接、题面发送范围和预算。仅在用户已授权的范围内启动或增额。已有授权时直接执行。连接凭据由用户在登录界面或本机设置中输入。
4. 自动运行时先设置约定预算，再用 `tenon resume --run "$id" --json`。用 `status` 和 `review` 核对进度。报告当前结论、最近的进展与受阻原因，按用户请求监控到约定节点。暂停、等待决策、失败和完成各自处理。
5. 完成后读 `tenon delivery show --run "$id" --json`。明确哪些结论已证、已反驳、受阻或待处理。整体验收看 `accepted`，原文复核另看 `validation`。交付运行 ID、可读的结果和用户需要的源码或报告位置。

## 按需打开交互面板

用户明确要求图形界面、交互面板或桌面链接时，使用下方命令。

```sh
python3 "$S/scripts/bootstrap.py" open
```

这条命令复用兼容的桌面命令，或安装核心和面板后打开本机服务。再次运行会唤起同一工作区的服务。指定工作区时追加 `--home "$home"`，定位项目再加 `--run "$id"`。无图形环境或只需要链接时使用 `--no-browser`。核对退出码与返回的 `url`，访问该本机地址确认页面可用，再把链接交给用户。只在已确认浏览器实际可见时报告已打开。

首次配置引导用户在本机完成依赖检测、登录和运行偏好。仅请求启动时无需跑示例、发送 Pilot 消息或启动自动证明。打开网页遇到问题时，运行 `python3 "$S/scripts/bootstrap.py" status` 找回链接。用户要求关闭时，使用同一工作区的 `stop`，保留项目和独立证明任务。

## 打开项目的只读面板

用户要求可视化查看证明图或运行回放时，优先复用同一项目的可用只读链接。需要安装并启动只读面板时执行下方命令。

```sh
python3 "$S/scripts/bootstrap.py" panel
python3 "$S/scripts/bootstrap.py" cli monitor --home "$home" --run "$id" --detach --json
```

示例用 `demo` 返回的 `home`。真实项目沿用原 `TENON_HOME` 或原 `--home`，使用默认目录时省略 `--home "$home"`。将返回的 `url` 作为可点击链接，核对页面加载。要求打开时加 `--open` 或用浏览器打开。只调整预算可用 `--edit-budget`。面板可在运行中加入。

详细命令、模型配置、预算、异常恢复和导出按需读取[环境指引](references/setup.md)和[Agent 操作手册](references/agent.md)。
