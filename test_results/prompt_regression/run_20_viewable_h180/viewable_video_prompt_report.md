# MPM 可观看视频调试与 Prompt 改进报告

生成时间：`2026-07-03 01:46:50`
运行目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180`
视频目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos`
最终帧拼图：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/final_rgb_contact_sheet.jpg`

## 结论

- 原来的 `run_20_h5` 视频显示 0 秒，是因为 `horizon=5` 且 `fps=60`，理论时长只有 0.083 秒。
- 本轮生成了可观看版本：`horizon=180`、`render_every=18`、`fps=5`、相机分辨率 `[480, 360]`，每个视频约 10 帧、2 秒。
- 20 个场景最终全部生成成功：20/20。
- 只把改进沉淀到 prompt 中，没有修改 runner 的物理/渲染逻辑。

## 可观看视频参数

| 参数 | 原 smoke-test | 本轮可观看版 | 原因 |
|---|---:|---:|---|
| run.horizon | 5 | 180 | 给物体下落、碰撞、流体发射留出足够物理时间 |
| run.render_every / output.render_every | 1 | 18 | 降低软件渲染负担，同时保留关键运动帧 |
| output.fps | 60 | 5 | 10 帧可形成约 2 秒视频，不再显示 0 秒 |
| camera res | 多为 960x640 | 480x360 | 当前环境是 CPU/软件渲染，低分辨率更稳 |
| visualize_mpm_boundary | true/不稳定 | false | 普通展示视频里边界线会干扰画面 |
| render action | 部分场景有 | 移除 | 普通录制不需要 action=render，会重复渲染 |

## 20 个视频结果

| # | 场景 | 状态 | 预计时长 | MP4 | Final RGB | 备注 |
|---:|---|---|---:|---|---|---|
| 1 | `01_soft_ball_drop` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/01_soft_ball_drop.mp4` (142 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/01_soft_ball_drop_final.png` | 生成可观看视频。 |
| 2 | `02_tennis_ball_throw` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/02_tennis_ball_throw.mp4` (131 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/02_tennis_ball_throw_final.png` | 生成可观看视频。 移除了 1 个 render action。 |
| 3 | `03_two_soft_balls_collide` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/03_two_soft_balls_collide.mp4` (156 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/03_two_soft_balls_collide_final.png` | 生成可观看视频。 |
| 4 | `04_water_pour_box` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/04_water_pour_box.mp4` (130 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/04_water_pour_box_final.png` | 生成可观看视频。 |
| 5 | `05_sand_pile` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/05_sand_pile.mp4` (11 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/05_sand_pile_final.png` | 已有可观看视频，跳过重跑。 移除了 1 个 render action。 |
| 6 | `06_snowball_fall` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/06_snowball_fall.mp4` (122 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/06_snowball_fall_final.png` | 生成可观看视频。 |
| 7 | `07_clay_cube_drop` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/07_clay_cube_drop.mp4` (139 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/07_clay_cube_drop_final.png` | 生成可观看视频。 |
| 8 | `08_jelly_cube_slide` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/08_jelly_cube_slide.mp4` (140 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/08_jelly_cube_slide_final.png` | 生成可观看视频。 |
| 9 | `09_liquid_splash_ball` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/09_liquid_splash_ball.mp4` (65 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/09_liquid_splash_ball_final.png` | 生成可观看视频。 移除了 1 个 render action。 |
| 10 | `10_sand_on_soft_cube` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/10_sand_on_soft_cube.mp4` (54 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/10_sand_on_soft_cube_final.png` | 生成可观看视频。 移除了 1 个 render action。 |
| 11 | `11_water_stream_plate` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/11_water_stream_plate.mp4` (126 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/11_water_stream_plate_final.png` | 生成可观看视频。 |
| 12 | `12_three_colored_balls` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/12_three_colored_balls.mp4` (156 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/12_three_colored_balls_final.png` | 生成可观看视频。 |
| 13 | `13_soft_cylinder_roll` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/13_soft_cylinder_roll.mp4` (131 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/13_soft_cylinder_roll_final.png` | 生成可观看视频。 |
| 14 | `14_liquid_into_bowl` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/14_liquid_into_bowl.mp4` (21 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/14_liquid_into_bowl_final.png` | 生成可观看视频。 |
| 15 | `15_snow_pile_obstacle` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/15_snow_pile_obstacle.mp4` (105 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/15_snow_pile_obstacle_final.png` | 修复 obstacle fixed=true 且底部略高于地面后生成可观看视频。 |
| 16 | `16_elastic_block_wall` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/16_elastic_block_wall.mp4` (138 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/16_elastic_block_wall_final.png` | 生成可观看视频。 |
| 17 | `17_viscous_drop` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/17_viscous_drop.mp4` (54 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/17_viscous_drop_final.png` | 生成可观看视频。 |
| 18 | `18_sand_hourglass` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/18_sand_hourglass.mp4` (18 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/18_sand_hourglass_final.png` | 生成可观看视频。 移除了 1 个 render action。 |
| 19 | `19_bouncy_pair` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/19_bouncy_pair.mp4` (22 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/19_bouncy_pair_final.png` | 生成可观看视频。 移除了 1 个 render action。 |
| 20 | `20_mixed_material_demo` | 通过 | 2.0s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/20_mixed_material_demo.mp4` (59 KB) | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos/20_mixed_material_demo_final.png` | 生成可观看视频。 |

## 视频问题分析

1. 原始视频时长不可见：`horizon=5` 与 `fps=60` 组合导致播放器显示 0 秒。Prompt 需要把 `horizon`、`render_every`、`fps` 作为一组参数约束，而不能只给 fps。
2. 软件渲染过慢：如果 `render_every=1` 或 LLM 额外生成 `run.actions.type=render`，会每步重复渲染，长视频会非常慢。Prompt 已要求普通录制不要生成 render action。
3. 相机画面不稳定：拼图中 `05_sand_pile`、`19_bouncy_pair` 的最终帧地面占比较大，`18_sand_hourglass` 偏近/裁切，说明 prompt 需要更明确的相机距离、lookat 和 fov 默认值。
4. 发射流可见性不足：部分 sand/liquid/snow 流在 final frame 中较细或较暗。Prompt 已提高 debug 视频中 `droplet_size` 的推荐下限，并给出更合适的 speed/max_particles 范围。
5. 静态刚体稳定性：`15_snow_pile_obstacle` 初次失败，原因是 rigid cylinder 障碍物未 `fixed=true`，且底部与 ground plane 共面，最终 rigid solver 报 NaN。修正为 `fixed=true` 且底部高于地面 0.01 后通过。

## Prompt 改进内容

- `output.fps` 默认从 60 改为普通 demo 使用 12；debug 视频推荐 5 到 12。
- 新增可观看视频判据：`ceil(horizon / render_every) / fps >= 2.0`，禁止 `horizon=5, fps=60` 这种 0 秒组合。
- 新增 debug 默认参数：`horizon=180, render_every=18, fps=5, res=[480,360]`。
- 新增 normal demo 默认参数：`horizon=300, render_every=10, fps=12, res=[640,480]`。
- 明确普通录制不要输出 `run.actions.type=render`，使用 `output.record_video` 和 `render_every`。
- 相机规则改进：推荐 `pos=[2.5,2.5,1.6]` 到 `[3,3,2]`，`lookat=[0,0,0.4]` 到 `[0,0,0.8]`，避免低角度、过近、俯视、地面占满。
- 静态 rigid box/cylinder/mesh 必须 `fixed=true`；圆柱站在地面时 `pos.z >= height/2 + 0.01`。
- emitter 参数改进：debug 视频推荐 `max_particles=5000..30000`，`droplet_size=0.03..0.08`，短视频流速推荐 `0.6..1.5`。

## 修改文件

- Prompt 源文件：`/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_prompt.txt`
- Prompt 同步副本：`/mnt/hdd/gs_dev/genesis-world/test_results/prompts/mpm_json_prompt.txt`
- 可观看 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/json`
- 可观看视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_viewable_h180/videos`