# MPM JSON-Controlled 长视频生成报告

生成时间：`2026-07-03 12:24:14`
运行目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled`
视频目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos`
最终帧拼图：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/long_final_rgb_contact_sheet.jpg`

## 时间控制说明

JSON 可以控制两种时间：

- 物理模拟时间：`scene.sim_options.dt * run.horizon`。
- 视频播放时间：`ceil(run.horizon / render_every) / output.fps`。

本轮没有把所有视频固定成同一时长，而是保留 raw LLM JSON 中各自的 `run.horizon`：400 到 700 step。为了让当前 CPU/软件渲染环境能跑完，录制参数统一为 `render_every=25`、`fps=4`，所以播放时长由各自 horizon 决定，大约 4 到 7 秒。

## 生成参数

| 参数 | 值 | 说明 |
|---|---|---|
| run.horizon | 保留 raw JSON | 由 LLM JSON 控制每个场景模拟长短 |
| scene.sim_options.dt | 保留 raw JSON，多数为 0.004 | 控制物理时间尺度 |
| run.render_every / output.render_every | 25 | 降低软件渲染压力 |
| output.fps | 4 | 用较低 fps 拉长播放时间，同时减少需要渲染的帧数 |
| mpm_options.grid_density | 32 | 长视频/CPU debug 模式下降低粒子量 |
| emitter.max_particles | cap 到 30000 | 避免长视频里 emitter 过重 |
| camera res | [480, 360] | 当前环境软件渲染更稳 |

## 20 个长视频结果

| # | 场景 | 状态 | horizon | 物理时间 | 预计播放时间 | MP4 | 备注 |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `01_soft_ball_drop` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/01_soft_ball_drop.mp4` (203 KB) | 已有长视频，跳过重跑。 |
| 2 | `02_tennis_ball_throw` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/02_tennis_ball_throw.mp4` (179 KB) | 生成长视频。 移除了 1 个 render action。 |
| 3 | `03_two_soft_balls_collide` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/03_two_soft_balls_collide.mp4` (295 KB) | 生成长视频。 |
| 4 | `04_water_pour_box` | 通过 | 600 | 2.40s | 6.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/04_water_pour_box.mp4` (227 KB) | 生成长视频。 |
| 5 | `05_sand_pile` | 通过 | 700 | 2.80s | 7.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/05_sand_pile.mp4` (80 KB) | 生成长视频。 移除了 1 个 render action。 |
| 6 | `06_snowball_fall` | 通过 | 400 | 1.60s | 4.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/06_snowball_fall.mp4` (156 KB) | 生成长视频。 |
| 7 | `07_clay_cube_drop` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/07_clay_cube_drop.mp4` (216 KB) | 生成长视频。 |
| 8 | `08_jelly_cube_slide` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/08_jelly_cube_slide.mp4` (213 KB) | 生成长视频。 |
| 9 | `09_liquid_splash_ball` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/09_liquid_splash_ball.mp4` (240 KB) | 生成长视频。 移除了 1 个 render action。 |
| 10 | `10_sand_on_soft_cube` | 通过 | 700 | 2.80s | 7.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/10_sand_on_soft_cube.mp4` (158 KB) | 扩大 MPM z 边界后生成长视频。 移除了 1 个 render action。 |
| 11 | `11_water_stream_plate` | 通过 | 700 | 2.80s | 7.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/11_water_stream_plate.mp4` (981 KB) | 生成长视频。 |
| 12 | `12_three_colored_balls` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/12_three_colored_balls.mp4` (284 KB) | 扩大 MPM z 边界后生成长视频。 |
| 13 | `13_soft_cylinder_roll` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/13_soft_cylinder_roll.mp4` (183 KB) | 生成长视频。 |
| 14 | `14_liquid_into_bowl` | 通过 | 600 | 2.40s | 6.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/14_liquid_into_bowl.mp4` (134 KB) | 生成长视频。 |
| 15 | `15_snow_pile_obstacle` | 通过 | 600 | 2.40s | 6.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/15_snow_pile_obstacle.mp4` (167 KB) | 生成长视频。 |
| 16 | `16_elastic_block_wall` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/16_elastic_block_wall.mp4` (186 KB) | 生成长视频。 |
| 17 | `17_viscous_drop` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/17_viscous_drop.mp4` (236 KB) | 生成长视频。 |
| 18 | `18_sand_hourglass` | 通过 | 600 | 2.40s | 6.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/18_sand_hourglass.mp4` (42 KB) | 生成长视频。 移除了 1 个 render action。 |
| 19 | `19_bouncy_pair` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/19_bouncy_pair.mp4` (52 KB) | 生成长视频。 移除了 1 个 render action。 |
| 20 | `20_mixed_material_demo` | 通过 | 500 | 2.00s | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_json_controlled/videos/20_mixed_material_demo.mp4` (113 KB) | 生成长视频。 |

## 本轮修正

- 第 10、12 个场景初次失败，因为 `grid_density=32` 后 MPM padding 变大，原本 `z=[0,2]` 的 domain 不再容纳近地面 soft cube 或高处 falling balls。
- 修正方式：仅改 JSON 参数，把这两个场景的 `mpm_options.lower_bound.z` 扩到 `-0.2`，`upper_bound.z` 扩到 `2.2`。
- 第 15 个场景沿用上一轮修正：static rigid cylinder 使用 `fixed=true`，并让底部略高于 ground plane，避免 rigid solver NaN。

## Prompt 对应更新

- 已在 prompt 中明确：JSON 控制时间，`horizon/render_every/fps` 必须一起选择。
- 已在 prompt 中明确：当使用 `grid_density=32`、近地面物体、或高处 falling objects 时，优先使用更大的 z domain，例如 `lower_bound=[-1,-1,-0.2]`、`upper_bound=[1,1,2.2]`。
- 已在 prompt 中明确：普通录制不要生成 `run.actions.type=render`，避免重复渲染。

## 剩余视觉问题

- `05_sand_pile` 和 `19_bouncy_pair` 仍然有地面/灰色区域占比过大的问题，说明相机 framing 还可以继续根据场景类型细化。
- `18_sand_hourglass` 仍略偏近，但比短视频版更能看到粒子状态。
- 由于本轮用 `grid_density=32`，视觉细节比 64 网格少；如果机器有 GPU，可以把 grid_density 提回 64，同时保留 JSON-controlled horizon。