# MPM 12fps 顺滑长视频报告

生成时间：`2026-07-03 20:23:33`
运行目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12`
视频目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos`
最终帧拼图：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/smooth_f12_contact_sheet.jpg`

## 为什么上一版帧数低

- 上一版使用 `output.fps=4`、`render_every=25`，是为了在 CPU/软件渲染环境下尽快跑完 20 个长视频。
- `fps` 是导出视频播放帧率；`render_every` 决定每隔多少 simulation step 渲染/录一帧。
- 如果只提高 `fps` 而不降低 `render_every`，视频会变短但不会更顺滑；所以本轮同时把 `render_every` 从 25 降到 10。

## 本轮参数

| 参数 | 上一版 | 本轮 | 影响 |
|---|---:|---:|---|
| output.fps | 4 | 12 | 播放更顺滑 |
| run.render_every / output.render_every | 25 | 10 | 渲染帧数约提升 2.5 倍 |
| 每个视频帧数 | 16-28 | 40-70 | 运动更连续 |
| 播放时长 | 4-7 秒 | 3.3-5.8 秒 | 仍由 raw JSON horizon 控制，不固定统一时长 |
| grid_density | 32 | 32 | 保持 CPU 可跑 |
| camera res | 480x360 | 480x360 | 控制软件渲染成本 |

## 20 个视频结果

| # | 场景 | 状态 | horizon | 帧数 | 预计播放时间 | MP4 | 备注 |
|---:|---|---|---:|---:|---:|---|---|
| 1 | `01_soft_ball_drop` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/01_soft_ball_drop.mp4` (306 KB) | 已有 12fps 视频，跳过重跑。 |
| 2 | `02_tennis_ball_throw` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/02_tennis_ball_throw.mp4` (239 KB) | 生成 12fps 顺滑视频。 移除了 1 个 render action。 |
| 3 | `03_two_soft_balls_collide` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/03_two_soft_balls_collide.mp4` (450 KB) | 生成 12fps 顺滑视频。 |
| 4 | `04_water_pour_box` | 通过 | 600 | 60 | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/04_water_pour_box.mp4` (284 KB) | 生成 12fps 顺滑视频。 |
| 5 | `05_sand_pile` | 通过 | 700 | 70 | 5.83s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/05_sand_pile.mp4` (144 KB) | 生成 12fps 顺滑视频。 移除了 1 个 render action。 |
| 6 | `06_snowball_fall` | 通过 | 400 | 40 | 3.33s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/06_snowball_fall.mp4` (204 KB) | 生成 12fps 顺滑视频。 |
| 7 | `07_clay_cube_drop` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/07_clay_cube_drop.mp4` (293 KB) | 生成 12fps 顺滑视频。 |
| 8 | `08_jelly_cube_slide` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/08_jelly_cube_slide.mp4` (327 KB) | 生成 12fps 顺滑视频。 |
| 9 | `09_liquid_splash_ball` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/09_liquid_splash_ball.mp4` (430 KB) | 生成 12fps 顺滑视频。 移除了 1 个 render action。 |
| 10 | `10_sand_on_soft_cube` | 通过 | 700 | 70 | 5.83s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/10_sand_on_soft_cube.mp4` (254 KB) | 生成 12fps 顺滑视频。 移除了 1 个 render action。 |
| 11 | `11_water_stream_plate` | 通过 | 700 | 70 | 5.83s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/11_water_stream_plate.mp4` (1671 KB) | 生成 12fps 顺滑视频。 |
| 12 | `12_three_colored_balls` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/12_three_colored_balls.mp4` (408 KB) | 生成 12fps 顺滑视频。 |
| 13 | `13_soft_cylinder_roll` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/13_soft_cylinder_roll.mp4` (287 KB) | 生成 12fps 顺滑视频。 |
| 14 | `14_liquid_into_bowl` | 通过 | 600 | 60 | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/14_liquid_into_bowl.mp4` (228 KB) | 生成 12fps 顺滑视频。 |
| 15 | `15_snow_pile_obstacle` | 通过 | 600 | 60 | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/15_snow_pile_obstacle.mp4` (263 KB) | 生成 12fps 顺滑视频。 |
| 16 | `16_elastic_block_wall` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/16_elastic_block_wall.mp4` (289 KB) | 生成 12fps 顺滑视频。 |
| 17 | `17_viscous_drop` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/17_viscous_drop.mp4` (419 KB) | 生成 12fps 顺滑视频。 |
| 18 | `18_sand_hourglass` | 通过 | 600 | 60 | 5.00s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/18_sand_hourglass.mp4` (63 KB) | 生成 12fps 顺滑视频。 移除了 1 个 render action。 |
| 19 | `19_bouncy_pair` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/19_bouncy_pair.mp4` (108 KB) | 生成 12fps 顺滑视频。 移除了 1 个 render action。 |
| 20 | `20_mixed_material_demo` | 通过 | 500 | 50 | 4.17s | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/20_mixed_material_demo.mp4` (191 KB) | 生成 12fps 顺滑视频。 |

## 结论

- 12fps 版本 20/20 全部生成成功。
- 这版比 4fps 长视频更顺滑，但生成耗时更高，尤其 `11_water_stream_plate` 和 `15_snow_pile_obstacle`。
- 如果机器有可用 GPU，可以进一步尝试 `fps=24`、`render_every=5`、`grid_density=64`；在当前 CPU/软件渲染环境下，12fps 是比较稳的折中。