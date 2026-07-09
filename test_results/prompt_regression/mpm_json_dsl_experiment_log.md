# MPM JSON DSL 实验日志与现状总结

日期：2026-07-04

## 1. 实验目标

本轮实验的目标是把 Genesis MPM 场景做成一条可复用的自然语言控制流水线：

```text
自然语言 prompt
  -> LLM 生成 MPM JSON DSL
  -> JSON 校验 / 轻量修正
  -> mpm_json_runner.py 构建 Genesis 场景
  -> MPM 仿真
  -> 输出 json / mp4 / final rgb
```

最终希望 LLM 不直接写 Python，而是只写一种受约束的 JSON 语言。这个 JSON 负责描述 MPM 场景的初始化、材料、几何体、相机、运行步数、渲染频率和视频输出。

## 2. 当前相关代码

主要文件如下：

| 文件 | 作用 |
| --- | --- |
| `examples/tutorials/mpm_json_prompt.txt` | 给 LLM 的系统 prompt，规定 JSON DSL 的字段、范围、禁用项和默认参数 |
| `examples/tutorials/mpm_json_generate.py` | 从自然语言调用 LLM，生成 JSON，做校验，然后可选运行仿真 |
| `examples/tutorials/mpm_json_llm_client.py` | LLM API 客户端封装 |
| `examples/tutorials/mpm_json_config.py` | 模型名、API base、环境变量配置 |
| `examples/tutorials/mpm_json_runner.py` | 读取 JSON DSL，构建 Genesis scene/entity/material/camera，并运行仿真 |
| `examples/tutorials/mpm_prompt_regression.py` | 批量跑 20 个 prompt 的回归测试脚本 |

目前 API key 已改成只从环境变量读取，不再写死在代码里。

## 3. 实验过程记录

### 3.1 第一阶段：打通 LLM -> JSON -> Runner

先完成了 MPM JSON DSL 的基本结构，包括：

- `init`：Genesis 初始化参数。
- `scene`：仿真和 MPM solver 选项。
- `entities`：plane、box、sphere、cylinder、mesh 等场景物体。
- `materials`：MPM elastic、liquid、sand、snow、elastoplastic 等材料。
- `surfaces`：default、rough、smooth、glass、iron、aluminium 等视觉/接触表面。
- `emitters`：MPM 粒子发射器。
- `run`：仿真步数、渲染频率、视频输出。

之后补充了 `mpm_json_generate.py`，让它可以从自然语言调用 LLM 生成 JSON，并把生成结果保存下来。

### 3.2 第二阶段：修复常见生成错误

LLM 生成 JSON 后遇到过多类错误，因此逐步把规则写回 prompt 和校验逻辑里。

主要问题包括：

- Rigid material 不能使用 `surface.vis_mode="particle"`。
- MPM 粒子不能越过 padded solver boundary。
- `post_build` 或 `run.actions` 里缺少必要字段，例如 action 没有 `value`。
- emitter surface 被错误写成 `liquid`，但 surface 只允许 default/rough/smooth/glass/iron/aluminium 等。
- camera 名称引用不存在，例如 action 里写了 `main`，但 JSON 没有定义这个 camera。
- `gs.materials.MPM.Liquid` 不接受 `model` 参数。
- 普通场景不应该生成 `render` action，视频输出应由 runner 的 recorder 控制。
- 静态刚体障碍物如果没有 `fixed=true`，可能在重力或接触中变得不稳定。

这些问题大多不是 runner 本身的核心逻辑错误，而是 DSL 约束不够严格导致 LLM 生成了 Genesis 不接受的组合。因此后续主要通过 prompt 规则和 validation/sanitization 来收窄输出空间。

### 3.3 第三阶段：20 个场景 smoke test

输出目录：

```text
genesis-world/test_results/prompt_regression/run_20_h5
```

结果：

- 20 个 prompt 全部通过。
- 每个场景都有 JSON、MP4、final RGB。
- 但视频几乎都是 0 秒。

原因：

```text
video_duration = ceil(horizon / render_every) / fps
```

当时 smoke test 使用的是非常短的 `horizon=5`，而 `fps=60`。即使仿真和渲染都成功，最终视频只有极少帧，所以播放器显示接近 0 秒。这一轮适合检查代码能不能跑通，不适合观看效果。

### 3.4 第四阶段：生成能看的短视频

输出目录：

```text
genesis-world/test_results/prompt_regression/run_20_viewable_h180
```

使用设置：

```text
horizon = 180
render_every = 18
fps = 5
resolution = 480 x 360
```

结果：

- 20/20 场景通过。
- 每个视频大约 10 帧，约 2 秒。
- 生成了 final RGB contact sheet，便于一次性检查所有最终画面。

本轮发现静态刚体圆柱体容易与地面重叠或在非 fixed 状态下不稳定。之后 prompt 中加入规则：静态刚体 box/cylinder/mesh 必须使用 `fixed=true`，并且不能与 ground plane 初始重叠。

### 3.5 第五阶段：让 JSON 控制更长视频

输出目录：

```text
genesis-world/test_results/prompt_regression/run_20_long_json_controlled
```

这一轮的重点是：不再统一强制很短的 horizon，而是保留 LLM JSON 里的 `run.horizon`，让 JSON 自己控制模拟长度。

使用设置：

```text
horizon = 保留 LLM 生成值，约 400 到 700
render_every = 25
fps = 4
resolution = 480 x 360
grid_density = 32
max_particles 上限 = 30000
```

结果：

- 20/20 场景通过。
- 视频大约 4 到 7 秒。
- 这一版已经能表达“长一点的物理过程”。

本轮发现低 `grid_density=32` 时，MPM boundary padding 更大，靠近地面的物体或者高处掉落物体更容易触碰 padded boundary。最终通过 prompt 规则要求常见 MPM 场景使用更宽的 z domain：

```json
"lower_bound": [-1, -1, -0.2],
"upper_bound": [1, 1, 2.2]
```

### 3.6 第六阶段：提高可看视频帧数

输出目录：

```text
genesis-world/test_results/prompt_regression/run_20_long_smooth_f12
```

使用设置：

```text
horizon = 保留 LLM 生成值，约 400 到 700
render_every = 10
fps = 12
resolution = 480 x 360
grid_density = 32
max_particles 上限 = 30000
```

结果：

- 20/20 场景通过。
- 每个视频约 40 到 70 帧。
- 视频时长约 3.3 到 5.8 秒。
- 这是目前最适合观看的一版。

为什么这次更流畅：

- 只提高 `fps` 不一定更流畅。
- 真正决定视频帧数的是 `ceil(horizon / render_every)`。
- 所以本轮把 `render_every` 从 25 降到 10，实际保存的渲染帧数明显增加。

## 4. 当前产物汇总

| 实验目录 | 目的 | 关键设置 | 结果 |
| --- | --- | --- | --- |
| `run_20_h5` | smoke test，验证代码能跑 | `horizon=5`, `fps=60` | 20/20 通过，但视频接近 0 秒 |
| `run_20_viewable_h180` | 快速可看版 | `horizon=180`, `render_every=18`, `fps=5` | 20/20 通过，约 2 秒 |
| `run_20_long_json_controlled` | JSON 控制长视频 | `horizon≈400-700`, `render_every=25`, `fps=4` | 20/20 通过，约 4-7 秒 |
| `run_20_long_smooth_f12` | 当前最佳观看版 | `horizon≈400-700`, `render_every=10`, `fps=12` | 20/20 通过，约 40-70 帧 |

每个目录下的 `videos/` 都包含：

- 20 个 `.json`
- 20 个 `.mp4`
- 20 个 final RGB `.png`

也就是说每轮共 60 个输出文件。

## 5. 关键经验总结

### 5.1 视频时间由 JSON 的 run 参数控制

物理仿真时间近似为：

```text
physical_time = dt * horizon
```

视频播放时间近似为：

```text
video_time = ceil(horizon / render_every) / fps
```

因此：

- 想让物理过程更长，主要增加 `horizon`。
- 想让视频帧更多，主要降低 `render_every`。
- 想让播放更平滑，可以提高 `fps`，但前提是已经保存了足够多帧。

### 5.2 Prompt 必须严格限制参数范围

对 LLM 来说，Genesis 的很多约束不是自然语言常识，必须写进 prompt。例如：

- MPM 几何体不能超出 padded solver boundary。
- emitter 的 surface 不能写成 material。
- material 参数必须符合 Genesis 类构造函数。
- 静态刚体障碍物必须 `fixed=true`。
- 相机引用必须先定义。
- 普通视频录制不需要额外 `render` action。

这说明 DSL 的 prompt 不能只描述“有哪些字段”，还要写清楚“哪些组合不合法”。

### 5.3 Boundary 和 grid_density 需要一起考虑

MPM solver 的可用区域比 `lower_bound/upper_bound` 更小，因为内部有 safety padding。padding 和 `grid_density` 有关。

经验上：

- `grid_density=32` 更快，但 padding 更明显。
- 近地面、沙堆、液体池、从高处掉落的物体，最好给 z 方向留余量。
- 当前 prompt 推荐普通 MPM 场景使用 `z in [-0.2, 2.2]`，比 `[0, 2]` 更稳。

### 5.4 当前最好使用 smooth_f12 这一版做展示

如果目的是“能看清过程”，目前最推荐：

```text
genesis-world/test_results/prompt_regression/run_20_long_smooth_f12
```

这一版比 h5 smoke test 和 h180 short video 更接近实际展示需求，帧数和时长都比较合理。

## 6. 当前现状

目前 MPM JSON DSL 流水线已经可以稳定完成 20 个场景的批量生成、校验、仿真和视频输出。

已经完成的能力：

- 自然语言到 MPM JSON DSL。
- JSON 持久化保存，不再只放 `/tmp`。
- 生成 prompt、JSON、视频、最终帧。
- 20 个不同场景的回归测试。
- 中文实验报告。
- 视频时长由 JSON 的 `run.horizon/render_every/fps` 控制。
- prompt 中已经加入边界、材料、surface、camera、emitter、静态刚体和视频参数规则。

当前最稳定的结果：

```text
genesis-world/test_results/prompt_regression/run_20_long_smooth_f12
```

当前最佳报告：

```text
genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/smooth_f12_report.md
```

## 7. 仍然存在的问题

### 7.1 视觉质量还不是最终版

现在主要保证“能跑”和“能看”，但不是每个场景都已经达到最佳视觉效果。部分场景仍有相机角度、主体大小、最终帧信息量不足的问题。

需要重点复查：

- 沙堆类场景是否太小或相机太远。
- hourglass 类场景是否能清楚看到粒子流动。
- 双球碰撞类场景是否有足够的运动幅度和接触过程。

### 7.2 目前的 smooth_f12 是基于已有 JSON 调参后的回归

最新 prompt 已经更严格，但还需要再跑一轮“完全从最新 prompt 重新调用 LLM 生成 JSON”的测试。当前 smooth_f12 主要证明 runner、参数区间和视频设置是可行的，但还没有完全证明最新 prompt 在 fresh generation 下也能 20/20 稳定。

### 7.3 性能和画质仍有取舍

为了让 20 个场景批量跑完，目前使用了较保守的设置：

```text
grid_density = 32
resolution = 480 x 360
max_particles <= 30000
```

这样速度比较可控，但细节不如更高分辨率 / 更高 grid density。

如果机器性能允许，后续可以尝试：

```text
grid_density = 64
render_every = 5
fps = 24
resolution = 640 x 480 或 960 x 640
```

### 7.4 缺少自动视觉质量评估

目前主要通过 final RGB contact sheet 和人工看视频判断结果。下一步可以增加：

- 中间帧 contact sheet，而不只看最终帧。
- 检查视频帧数、时长、非空画面比例。
- 检查主体是否在画面中心附近。
- 检查 final frame 是否过暗或几乎全背景。

## 8. 下一步建议

1. 用最新的 `mpm_json_prompt.txt` 重新跑一轮 20 prompt fresh generation。
2. 把 `video_time >= 3s`、`frames >= 36` 写进 validation。
3. 对不同场景类型增加相机 preset，例如 drop、pour、collision、pile、hourglass。
4. 增加 middle-frame contact sheet，用第 25%、50%、75% 帧一起检查视频效果。
5. 如果 GPU / 时间允许，做一轮高质量参数测试：`grid_density=64`, `fps=24`, `render_every=5`。

## 9. 结论

当前代码已经从“能由 LLM 生成一个 MPM JSON”推进到了“20 个场景可批量生成、批量仿真、批量输出视频”的状态。

现在最重要的结论是：

- 0 秒视频不是仿真失败，而是 `horizon/render_every/fps` 组合导致保存帧太少。
- 帧率低不是只改 `fps` 就能解决，必须降低 `render_every` 来增加实际渲染帧。
- MPM DSL 的稳定性主要依赖严格 prompt 和 validation，而不是让 LLM 自由发挥。
- 当前最佳可观看版本是 `run_20_long_smooth_f12`。

