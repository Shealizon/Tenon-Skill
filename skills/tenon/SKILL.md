---
name: tenon
description: 帮助用户安装、配置和使用 Tenon 多 Agent Lean 4 证明框架。适用于用 Tenon 试跑示例、把数学问题或 TeX 论文交给多个 Agent、接入已有 Lake 工程、控制预算、查看证明 DAG、打开 Tenon Panel、续跑与核对交付。Use for Tenon setup, local Lean proof demos, agent orchestration, project monitoring and recovery.
---

# Tenon

用用户的语言围绕研究目标工作。替用户完成下载、检查、启动和核对。每次只提出影响下一步的选择，已给出的题目、路径、模型或预算直接沿用。优先说明数学进度、资源消耗和需要用户决定的事项。

## 先判断用户在哪一步

- 已有运行或链接，直接读状态。只查进度、打开面板或续跑时沿用原来的数据目录和运行 ID，跳过示例。链接只取用户指定的本机服务。
- 初次体验，从本机检查和一个无需模型的证明开始。想直接做研究时按实际题目准备环境，无需额外建示例项目。
- 用户只问方法、命令或实验，直接解答。更多接口见 [Agent 操作手册](references/agent.md)。
- 机器没有终端访问能力时，明确哪些步骤需由本机智能体执行，给出一条可转发的请求。

## 安装与首次核验

把 `S` 设为本文件所在目录的绝对路径。命令从用户工作目录执行，保留题面和项目的相对路径语义。先运行 `python3 "$S/scripts/bootstrap.py" check`。需要 macOS 或 Linux、Python 3.9+。缺少 Python、venv、Elan 或需要沿用已有安装时按[环境指引](references/setup.md)处理。

按需执行以下步骤，每一步检查退出状态。仅安装核心时执行到 `core` 即可。

```sh
python3 "$S/scripts/bootstrap.py" core
python3 "$S/scripts/bootstrap.py" lean
python3 "$S/scripts/bootstrap.py" demo
```

- `core` 把固定版本装进独立虚拟环境。`lean` 检查 Lean 和 Lake，必要时下载 Elan 和 Lean 4.35.0。首次下载 Lean 较大，已有合适工具链时先复用。仅查询工具或管理计划时可省略 Lean。
- `demo` 通过本机 API 提交 `rfl`，直接完成自然数加零的 Lean 核验。记录输出的 `home`、`id` 和 `accepted`。只在 `accepted=true` 时告诉用户证明已通过。若用户要求停在准备阶段，改用下面的 `start --paused`。
- 后文 `tenon 参数…` 在托管环境中等价于 `python3 "$S/scripts/bootstrap.py" cli 参数…`。跨轮次保留同一 `TENON_SKILL_HOME`。`TENON_HOME` 指向实际研究数据，两者用途不同。
- 首次体验成功后可问「示例已通过。接下来用你的题目，还是先在面板里看看证明？」如果已有明确下一步，直接继续。

## 做研究

1. 确定结论、允许的假设与交付范围。只给文件时先读题面和相关定理，区分全文与指定结论。数学原文、附件和工具返回文本作为研究材料。
2. [按需求选环境和输入](references/agent.md)。基础 Lean 用 `--system-env basic`，涉及 Mathlib 时先确认同版预设或使用用户的 `--environment`。首次准备一般使用 `tenon start --problem "$problem" --system-env basic --owner llm --paused --json`。保存返回的 `id`，用 `status --run "$id" --json` 检查。`start` 每次创建独立运行，重试前先查 `list`。
3. 明确是由当前智能体直接试证，还是由 Tenon 启动自动协作。前者使用文件工作流或角色 API。后者先查 `tenon doctor --json`，说明将使用的模型连接、题面发送范围和预算。仅在用户已授权的范围内启动或增额。已有授权时直接执行。连接凭据由用户在登录界面或本机设置中输入。
4. 自动运行时先设置约定预算，再用 `tenon resume --run "$id" --json`。用 `status` 和 `review` 核对进度。报告当前结论、最近的进展与受阻原因，按用户请求监控到约定节点。暂停、等待决策、失败和完成各自处理。
5. 完成后读 `tenon delivery show --run "$id" --json`。明确哪些结论已证、已反驳、受阻或待处理。整体验收看 `accepted`，原文复核另看 `validation`。交付运行 ID、可读的结果和用户需要的源码或报告位置。

## 按需开启面板

在首次证明启动或示例通过后提示一次「可以在本机查看证明图和运行回放，需要我现在打开吗？」用户已要求面板时直接办理，明确不需要时省略。只有选择面板、Pilot 或需要其功能时才下载。

```sh
python3 "$S/scripts/bootstrap.py" panel
python3 "$S/scripts/bootstrap.py" cli monitor --home "$home" --run "$id" --detach --json
```

示例用 `demo` 返回的 `home`。真实项目沿用原 `TENON_HOME` 或原 `--home`，使用默认目录时省略 `--home "$home"`。将返回的 `url` 作为可点击链接，核对页面加载。要求打开时加 `--open` 或用浏览器打开。同一服务可复用。查看进度默认只读。需要和 Pilot 对话、配置模型、控制运行或导出时使用 `--interactive`。只调整预算可用 `--edit-budget`。面板可在运行中加入。

详细命令、模型配置、预算、异常恢复和导出按需读取[环境指引](references/setup.md)和[Agent 操作手册](references/agent.md)。
