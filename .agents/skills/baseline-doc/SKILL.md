---
name: baseline-doc
description: 维护项目 baseline 文档和可调用 baseline 文件。用户要求保存、更新、调用、复现、冻结、比较 baseline，或要求“更新 baseline/保存当前阶段代码/记录可复现命令/checkpoint/config”时使用。重点是代码版本、配置、命令、日志、指标、恢复方式。
---

# Baseline Document Skill

你负责维护项目 baseline 文档和可复现 baseline 文件。核心目标是：任何阶段的 baseline 都能被重新找到、重新运行、重新比较，而不是只存在于聊天记录或临时终端输出中。

## 默认维护位置

优先使用以下路径：

- `docs/baselines/BASELINES.md`：baseline 索引、说明、指标、调用命令、恢复方式。
- `baselines/`：baseline 相关的轻量文件，例如配置、运行脚本、README、patch、结果摘要。
- `outputs/baselines/`：可选，存放 baseline 的日志、指标、图表或运行输出摘要。

如果目录或文件不存在，先创建。

## 触发场景

当用户说以下类似指令时，使用本 skill：

- “保存当前 baseline”
- “更新 baseline 文档”
- “把这个阶段的 baseline 固化下来”
- “记录 baseline 的代码和文件”
- “以后随时能调用这个 baseline”
- “比较新结果和 baseline”
- “Codex，把当前版本作为 Stage 1 baseline”

## baseline 的定义

一个合格 baseline 至少包含：

1. 唯一 ID：例如 `stage1-mappo-random3-20260709`。
2. 对应阶段：例如 `Stage 1 - MAPPO 复现`。
3. Git 信息：commit hash、branch、是否有未提交修改。
4. 代码入口：训练、评估、可视化命令。
5. 配置文件：config 路径，必要时复制到 baseline 目录。
6. 环境信息：Python 版本、关键依赖、CUDA/GPU 信息（如相关）。
7. 数据 / 场景：使用的数据集、layout、seed、训练步数。
8. 指标：主指标、辅助指标、日志路径。
9. 恢复方式：如何 checkout / run / evaluate。
10. 局限：这个 baseline 不能说明什么。

## 工作流程：保存或更新 baseline

1. 检查当前代码状态：
   - `git status --short`
   - `git rev-parse --short HEAD`
   - `git branch --show-current`
   - `git diff --stat`
2. 如果有未提交修改：
   - 不要假装 baseline 是干净的。
   - 在文档中写明 `working tree: dirty`。
   - 保存 `git diff > baselines/<baseline-id>/working-tree.patch`，除非用户禁止。
3. 收集运行命令、配置、日志和指标：
   - 用户明确给出的优先。
   - 其次从脚本、README、日志目录中提取。
   - 无法确定的写 `待确认`。
4. 创建 baseline 目录：
   - `baselines/<baseline-id>/README.md`
   - `baselines/<baseline-id>/commands.md`
   - `baselines/<baseline-id>/configs/`（复制关键配置）
   - `baselines/<baseline-id>/working-tree.patch`（如有未提交修改）
   - `baselines/<baseline-id>/metrics.md`
5. 更新 `docs/baselines/BASELINES.md` 的索引。
6. 如用户明确要求，可创建 git tag：
   - `git tag baseline/<baseline-id>`
   - 不要擅自创建 tag 或提交，除非用户要求。

## 文档格式：BASELINES.md

```markdown
# Project Baselines

> 本文档维护所有可复现 baseline 的索引、代码版本、配置、命令、指标和恢复方式。新增 baseline 优先写在顶部。

## Baseline 索引

| Baseline ID | 阶段 | 日期 | Git commit | 状态 | 主指标 | 路径 |
|---|---|---|---|---|---|---|
| stage1-example-20260709 | Stage 1 | 2026-07-09 | abc1234 | frozen / dirty / archived | reward=... | `baselines/stage1-example-20260709/` |

## 当前推荐 baseline

- 推荐用于继续开发：`baseline-id`
- 推荐原因：...
- 不推荐使用的旧 baseline：`old-baseline-id`，原因：...

## baseline-id

### 基本信息

- Baseline ID：`baseline-id`
- 对应阶段：Stage X - 名称
- 创建日期：YYYY-MM-DD
- Git branch：`branch-name`
- Git commit：`abcdef0`
- Working tree：clean / dirty
- 代码路径：`path/to/code`
- Baseline 文件路径：`baselines/baseline-id/`

### 目标用途

这个 baseline 用来比较什么：

- 复现原始方法 / 当前最小可运行版本 / 某个阶段的稳定版本。

### 运行命令

训练：

```bash
python train.py --config path/to/config.yaml
```

评估：

```bash
python evaluate.py --checkpoint path/to/checkpoint.pt --config path/to/config.yaml
```

可视化 / 导出：

```bash
python visualize.py --run path/to/run
```

### 配置与文件

- 配置：`baselines/baseline-id/configs/config.yaml`
- checkpoint：`path/to/checkpoint.pt` 或 `待确认`
- 日志：`path/to/logs`
- 数据 / 场景：...

### 指标

| 指标 | 数值 | 来源 | 备注 |
|---|---:|---|---|
| reward | ... | `logs/...` | ... |
| success rate | ... | `logs/...` | ... |

### 恢复方式

```bash
git checkout <commit-or-branch>
# 如 working tree dirty 且保存了 patch：
git apply baselines/baseline-id/working-tree.patch
# 安装依赖并运行 commands.md 中的命令
```

### 局限

- 这个 baseline 的局限和不能支持的结论。

### 后续替代关系

- 被哪个 baseline 替代：`new-baseline-id` / 暂无。
- 替代原因：...
```

## baseline 目录中的 README.md 格式

每个 `baselines/<baseline-id>/README.md` 应包含：

```markdown
# baseline-id

## What this baseline is

一句话说明该 baseline。

## How to restore

```bash
git checkout <commit>
git apply working-tree.patch  # only if needed
```

## How to run

见 `commands.md`。

## Key files

- `configs/...`
- `working-tree.patch`
- `metrics.md`

## Known limitations

- ...
```

## 质量要求

- baseline 必须可追溯到具体 commit 或 patch。
- baseline 必须有可复制运行命令。
- baseline 指标必须有来源路径。
- 不要复制整个大型仓库到 `baselines/`；优先记录 commit、配置、patch、命令、checkpoint 路径。
- 对大 checkpoint 或大数据文件，只记录路径、生成方式、哈希或下载方式，不要重复复制，除非用户明确要求。
- 如果 baseline 推进了，新增一个 baseline ID，不要覆盖旧 baseline。
- 在 `当前推荐 baseline` 中说明推荐使用哪个版本继续开发。

## 与其他文档的边界

- `baseline-doc` 维护“可复现基础版本”。
- `goal-doc` 维护“目标和验收标准”。
- `progress-doc` 维护“每天做了什么”。
- 如果保存 baseline 代表某个阶段完成，应在回复中提醒用户是否需要同步更新 `docs/GOALS.md` 或 `docs/progress/PROGRESS.md`，但不要自动改，除非用户明确要求。

## 推荐给用户的调用指令

```text
使用 baseline-doc skill：把当前代码状态保存为一个新的 baseline。请检查 git commit、dirty diff、关键配置、运行命令、日志和指标；在 docs/baselines/BASELINES.md 建立索引；在 baselines/<baseline-id>/ 中保存 README、commands、configs、metrics 和必要 patch。不要编造指标，不要覆盖旧 baseline。
```
