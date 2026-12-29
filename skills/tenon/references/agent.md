# Agent 操作手册

下列示例把 `tenon` 当作已安装命令。使用托管环境时，以 `python3 "$S/scripts/bootstrap.py" cli` 替代命令名。使用子进程参数数组传入题面、路径和用户值，保留原始引号、换行和 TeX 内容。

## 输入和首次运行

| 任务 | 命令 |
| --- | --- |
| 查看已有任务 | `tenon list --json` |
| 基础问题 | `tenon start --problem "$problem" --system-env basic --owner llm --paused --json` |
| TeX 指定结论 | `tenon start --paper "$tex" --problem "$scope" --system-env mathlib --paused --json` |
| 用户已有 Lean 背景 | `tenon start --problem "$problem" --environment "$lake_root" --paused --json` |
| 已有计划 | `tenon start --plan "$plan" --paused --json` |
| 查看运行和清单 | `tenon status --run "$id" --json`、`tenon scope show --run "$id" --json` |

使用返回对象中的 `id`。新问题刚创建时 `scope show` 可以为空，Owner 接手后再核对。对原始 TeX 和已有工程使用独立副本。PDF 可用 `tenon reference upload --run "$id" --file "$pdf" --json` 作为参考资料导入。委托新项目时使用 `tenon project create --problem "$scope" --file "$pdf" --json`，省略 `--start` 保持暂停。CLI 的 `--paper` 接受 TeX。

## 文献、预设与依赖

- 工作区文献用 `tenon reference shelf --json` 查询，项目资料用 `tenon reference list --run "$id" --json`。只查询材料时不要调用模型。批量操作通过 `tenon reference batch --run "$id" --input - --json` 提交，例如 `{"request_id":"import-1","items":[{"action":"parse","id":"文献 ID"}]}`。用新编号表示新批次，重复请求沿用相同编号和内容。根据返回的 job 调用 `tenon reference batch_status --run "$id" --job "$job" --json` 查询逐项状态。`deep` 会消耗模型额度，重试前检查已完成项及上次的执行结果。
- 用 `tenon preset list --json` 查看预设，`tenon preset audit --id "$preset" --version "$version" --wait --json` 核验指定快照。核验失败或无法完成隔离检查时保留原结果状态。
- 用 `tenon graph --run "$id" --node "$goal" --dependencies --json` 查询依赖，用 `tenon library list --run "$id" --json` 查询 Lean 工程声明。

## 授权和调度

默认用 `--strategy auto` 和 `--mode economy`。用户关心用时时，可选 `fast`。小型固定声明可整组直证，共享依赖较多时可按组派工。`--max-agents` 控制在途模型请求，`--lean-slots auto` 根据负载安排 Lean，先观察队列再调整。`--max-responses` 是累计响应数，`--max-turns` 是自动请求上限，`--max-tokens` 依实际回报计量，在途请求可能产生额外用量。已配置本地 API 价格时，`--max-api-cents` 按人民币分限制预估费用。计量缺失时如实报告。

已有明确预算和运行授权后可执行下列步骤。`responses` 来自用户选择。

```sh
tenon budget --run "$id" --max-responses "$responses" --json
tenon concurrency --run "$id" --json
tenon resume --run "$id" --json
tenon status --run "$id" --json
tenon review --run "$id" --json
```

`resume` 默认后台运行。等待到阶段结束可用 `tenon wait --run "$id" --json`。退出码 0 表示已完成，1 表示受阻、失败或中断，2 表示输入或命令错误，3 表示暂停或待决定。长任务按用户要求持续跟进。报告上次之后的变化，避免把完整事件或私有材料输出到对话。

## 接管、恢复和交付

- **人工决策**。查看 `tenon decisions --run "$id" --json` 与运行状态，先说明待决问题和影响。预算耗尽时报告累计量与剩余目标，沿用用户批准的范围。
- **安全暂停**。`tenon pause --run "$id" --after-step --wait` 等待在途步骤结束。继续同一任务使用 `resume`。
- **异常诊断**。先执行 `tenon doctor --run "$id" --json`。核对 `issues`、`warnings` 和可恢复项。检查点由 `tenon checkpoint --run "$id"` 保存。`tenon restore --run "$id" --json` 会创建新的暂停副本。仅对用户希望修复的原运行使用 `repair`。
- **验收**。`tenon delivery show --run "$id" --json` 中 `all_answered` 可包含反驳，`accepted` 表示原目标整体验收。对照 `items`、`counts`、`evidence` 和 `validation` 区分形式核验和原文语义复核。导出已核对的工程用 `tenon export --run "$id" --format project --output "$zip" --json`。将格式设为 `tex` 或 `pdf` 并指定新路径可导出报告。

## 外部 Agent

- `tenon tools --all --json` 列出工具模式。`tenon tools --run "$id" --role prover --task "$goal" --json` 列出当前身份可用的工具。按 `required`、`parameters`、`requires_task` 与 `writes` 构造调用。不能通过更换角色名获得未授予的权限。
- [本地示例](../scripts/demo.py)展示独立新项目里的角色授权、声明、读取、试检和提交。`proof.edit` 和 `proof.submit` 携带最新 `revision`、`base`。冲突先重读，不覆盖并发修改。写入超时先查最新状态，再决定能否重试。
- **直接编辑证明文件**。从计划根的 `tenon plan next "$plan" --json` 开始。按动作拆分、绑定、试证或合成。先用 `check` 试检，再做 `verify --plan` 与 `plan check`。单份计划保持一个写入者，不同分支可分工作区推进。

[完整 CLI](https://github.com/Shealizon/Tenon/blob/main/docs/CLI.md) · [Python 与角色 API](https://github.com/Shealizon/Tenon/blob/main/docs/API.md) · [面板 HTTP API](https://github.com/Shealizon/Tenon-Panel/blob/main/docs/API.md)
