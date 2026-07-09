# MPM JSON DSL 实验总览

日期：2026-07-04

这份文件是 `prompt_regression/` 下所有 MPM JSON DSL 实验报告的总入口。它把前面的 smoke test、长视频、12fps 顺滑视频、VLM/规则自回归修正实验合在一起，方便快速判断当前代码能做什么、最好看哪一版、下一步该改哪里。

## 一句话结论

MPM JSON DSL 流水线已经可以稳定完成：

```text
自然语言 prompt -> LLM JSON -> DSL validation -> Genesis MPM simulation -> json/mp4/final rgb 输出
```

当前最推荐展示的版本是：

```text
run_20_long_smooth_f12
```

当前最值得继续推进的方向是：

```text
用 VLM 或规则评审器看视频/图像结果，再反向生成局部 JSON patch，修正相机、速度、发射器和几何结构。
```

## 当前状态卡片

| 项目 | 状态 |
| --- | --- |
| MPM JSON DSL | 已能覆盖常见 MPM 场景初始化、材料、实体、发射器、相机、运行和输出 |
| LLM 生成 JSON | 已接入 OpenAI-compatible API 流程，也支持 web prompt 手动生成 |
| JSON validation | 已覆盖 material/surface/action/camera/boundary/time step 等常见错误 |
| 20 场景批量测试 | 已多轮通过 |
| 可观看视频 | 已有 12fps 顺滑长视频版本 |
| 自动/自回归修正 | 已有规则基线和 VLM prompt 导出 |
| 真正 VLM 接入 | 还未接入，当前环境缺少可用 VLM runtime/API 包 |
| 主要短板 | 部分场景视觉语义不够好，尤其 hourglass、sand pile、bowl/container 类结构场景 |

## 推荐阅读路径

如果只想看最终结果：

1. 看 `run_20_long_smooth_f12/smooth_f12_report.md`
2. 看 `run_20_long_smooth_f12/smooth_f12_contact_sheet.jpg`
3. 打开 `run_20_long_smooth_f12/videos/` 里的 mp4

如果想理解整个实验过程：

1. 看 `mpm_json_dsl_experiment_log.md`
2. 再看下面的“实验阶段表”

如果想继续做 VLM 自回归修正：

1. 看 `vlm_autoreg_smooth_f12/autoreg_rerun_report.md`
2. 看 `vlm_autoreg_smooth_f12/rerun_comparison_contact_sheet.jpg`
3. 用 `vlm_autoreg_smooth_f12/vlm_prompts/` 接入真正 VLM

## 实验阶段表

| 阶段 | 目录 / 报告 | 目的 | 关键参数 | 结果 | 备注 |
| --- | --- | --- | --- | --- | --- |
| 0 | `smoke/`, `smoke_net/`, `smoke_video_5/` | 早期连通性测试 | 小规模运行 | 用于调试 | 不是最终展示版本 |
| 1 | `run_20_h5/regression_report.md` | 20 场景 smoke test | `horizon=5`, `fps=60` | 20/20 通过 | 视频接近 0 秒，只验证代码通路 |
| 2 | `run_20_viewable_h180/viewable_video_prompt_report.md` | 生成能看的短视频 | `horizon=180`, `render_every=18`, `fps=5` | 20/20 通过 | 每个约 2 秒 |
| 3 | `run_20_long_json_controlled/long_video_report.md` | 让 JSON 控制长视频 | `horizon≈400-700`, `render_every=25`, `fps=4` | 20/20 通过 | 4-7 秒，但帧率低 |
| 4 | `run_20_long_smooth_f12/smooth_f12_report.md` | 当前最佳可观看版本 | `render_every=10`, `fps=12` | 20/20 通过 | 40-70 帧，3.3-5.8 秒 |
| 5 | `vlm_autoreg_smooth_f12/autoreg_physics_report.md` | 20 场景自动评审 | final RGB + mp4 size + JSON | 9/20 建议修正 | 规则模型基线 |
| 6 | `vlm_autoreg_smooth_f12/autoreg_rerun_report.md` | 重跑 3 个候选修正 | 05/18/19 | 3 个候选视频成功 | 19 改善明显，18 未改善 |

## 最重要的输出目录

| 目录 | 内容 |
| --- | --- |
| `run_20_long_smooth_f12/videos/` | 当前最佳 20 个 MPM 视频、JSON 和 final RGB |
| `run_20_long_smooth_f12/smooth_f12_contact_sheet.jpg` | 20 个最终帧拼图 |
| `vlm_autoreg_smooth_f12/candidate_json/` | 20 个下一轮候选 JSON |
| `vlm_autoreg_smooth_f12/vlm_prompts/` | 20 个给 VLM 使用的评审 prompt |
| `vlm_autoreg_smooth_f12/candidate_videos/` | 已实际重跑的 3 个候选视频 |
| `vlm_autoreg_smooth_f12/rerun_comparison_contact_sheet.jpg` | 原版/候选版 final RGB 对照图 |

## 当前最佳版本

最佳可观看版本：

```text
run_20_long_smooth_f12
```

参数：

```text
horizon = LLM JSON 原始值，约 400 到 700
render_every = 10
fps = 12
resolution = 480 x 360
grid_density = 32
max_particles <= 30000
```

效果：

- 20/20 通过。
- 每个视频约 40-70 帧。
- 播放时长约 3.3-5.8 秒。
- 比 4fps 长视频更顺滑。
- 在当前 CPU/软件渲染环境下，这是比较稳的折中。

## 关键问题与修正经验

### 1. 为什么之前视频是 0 秒

不是仿真失败，而是保存帧太少。

```text
video_duration = ceil(horizon / render_every) / fps
```

`horizon=5` 时，即使 `fps=60`，最终也只有极少帧，所以播放器显示接近 0 秒。

### 2. 为什么只提高 fps 不够

`fps` 只决定播放速度，不决定保存了多少帧。真正决定帧数的是：

```text
frames = ceil(horizon / render_every)
```

要更顺滑，应该降低 `render_every`，例如从 25 降到 10 或 5。

### 3. MPM boundary 要留 padding

MPM solver 的可用边界比 `lower_bound/upper_bound` 更小。尤其 `grid_density=32` 时，需要给 z 方向留余量。

当前更稳的范围：

```json
"lower_bound": [-1, -1, -0.2],
"upper_bound": [1, 1, 2.2]
```

### 4. Prompt 必须限制 Genesis 不支持的组合

已经遇到并修过的典型问题：

- rigid material 不能用 `surface.vis_mode="particle"`。
- `mpm.liquid` 不接受 `model` 参数。
- emitter surface 不能写成 `liquid`。
- action 必须有必要字段，例如 `set_velocity` 要有 `value` 或 `vel/ang`。
- camera 引用必须存在。
- 静态刚体障碍物要 `fixed=true`。
- 普通视频输出不需要 `render` action。

### 5. VLM/规则自回归有帮助，但不能万能

已验证：

- `19_bouncy_pair` 通过拉近相机、提高初速度，视频可见性明显提升。
- `05_sand_pile` 粒子/运动量提升，但材质和地面对比问题仍在。
- `18_sand_hourglass` 基本没有改善，说明几何语义不对时，简单调发射器参数不够。

结论：

```text
VLM 最适合输出局部 JSON patch，而不是重写整个 JSON。
```

## 当前代码入口

| 文件 | 作用 |
| --- | --- |
| `../../examples/tutorials/mpm_json_prompt.txt` | LLM 生成 JSON 的系统 prompt |
| `../../examples/tutorials/mpm_json_generate.py` | 自然语言 -> LLM JSON -> validation -> 可选运行 |
| `../../examples/tutorials/mpm_json_runner.py` | 读取 JSON 并运行 Genesis MPM |
| `../../examples/tutorials/mpm_prompt_regression.py` | 20 prompt 批量回归 |
| `../../examples/tutorials/mpm_autoregressive_physics_tuner.py` | 视觉/物理规则评审器，生成候选 JSON 和 VLM prompt |

## 当前推荐工作流

```text
1. 用 mpm_json_generate.py 从自然语言生成 JSON
2. validate + sanitize JSON
3. 用 mpm_json_runner.py 跑出 mp4/final RGB
4. 用 mpm_autoregressive_physics_tuner.py 评审结果
5. 让 VLM 或规则模型输出 JSON patch
6. validation 通过后重跑候选 JSON
7. 对比原版和候选版
8. 把稳定规则写回 mpm_json_prompt.txt
```

## 下一步最值得做的 5 件事

1. 接入真正 VLM，让它读取 `rerun_comparison_contact_sheet.jpg` 和对应 JSON。
2. 对每个视频保存 25%、50%、75% 中间帧，避免只看 final RGB。
3. 针对 `hourglass/bowl/container` 加几何结构规则，不能只用两个 box 暗示。
4. 针对发射器场景增加视觉对比规则：粒子颜色、地面颜色、相机落点必须明确。
5. 在性能允许时尝试 `grid_density=64`, `render_every=5`, `fps=24` 的高质量版本。

## 报告索引

| 报告 | 内容 |
| --- | --- |
| `mpm_json_dsl_experiment_log.md` | 总体实验日志和现状总结 |
| `run_20_h5/regression_report.md` | h5 smoke test 结果 |
| `run_20_viewable_h180/viewable_video_prompt_report.md` | 短视频可看版报告 |
| `run_20_long_json_controlled/long_video_report.md` | JSON 控制长视频报告 |
| `run_20_long_smooth_f12/smooth_f12_report.md` | 当前最佳 12fps 顺滑版本报告 |
| `vlm_autoreg_smooth_f12/autoreg_physics_report.md` | 20 场景自动评审报告 |
| `vlm_autoreg_smooth_f12/autoreg_rerun_report.md` | VLM/规则自回归候选重跑报告 |

