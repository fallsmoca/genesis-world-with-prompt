# MPM Prompt 回归测试报告

运行目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5`
生成时间：`2026-07-03 00:41:15`

## 汇总

| # | 场景 | 状态 | Prompt（原始场景描述） | JSON | 视频 | 最终 RGB | 备注 |
|---:|---|---|---|---|---|---|---|
| 1 | `soft_ball_drop` | 通过 | a red soft elastic ball drops onto a rigid ground plane and bounces | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/01_soft_ball_drop.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/01_soft_ball_drop.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/01_soft_ball_drop_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 2 | `tennis_ball_throw` | 通过 | a yellow MPM elastic tennis ball is thrown forward and upward, then bounces on the ground | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/02_tennis_ball_throw.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/02_tennis_ball_throw.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/02_tennis_ball_throw_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 3 | `two_soft_balls_collide` | 通过 | two soft rubber balls move toward each other and collide above a flat floor | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/03_two_soft_balls_collide.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/03_two_soft_balls_collide.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/03_two_soft_balls_collide_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 4 | `water_pour_box` | 通过 | blue MPM liquid pours from above into a small rigid open box | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/04_water_pour_box.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/04_water_pour_box.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/04_water_pour_box_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 5 | `sand_pile` | 通过 | a stream of tan MPM sand pours onto the ground and forms a small pile | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/05_sand_pile.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/05_sand_pile.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/05_sand_pile_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 6 | `snowball_fall` | 通过 | a white MPM snowball falls onto a rigid plane and deforms slightly | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/06_snowball_fall.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/06_snowball_fall.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/06_snowball_fall_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 7 | `clay_cube_drop` | 通过 | a red elastoplastic clay cube falls onto the floor and dents | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/07_clay_cube_drop.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/07_clay_cube_drop.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/07_clay_cube_drop_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 8 | `jelly_cube_slide` | 通过 | a green soft jelly cube starts with horizontal velocity and slides across a smooth floor | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/08_jelly_cube_slide.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/08_jelly_cube_slide.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/08_jelly_cube_slide_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 9 | `liquid_splash_ball` | 通过 | a small blue MPM liquid sphere falls and splashes near a rigid obstacle | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/09_liquid_splash_ball.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/09_liquid_splash_ball.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/09_liquid_splash_ball_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 10 | `sand_on_soft_cube` | 通过 | sand pours onto a soft elastic cube resting on the ground | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/10_sand_on_soft_cube.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/10_sand_on_soft_cube.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/10_sand_on_soft_cube_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 11 | `water_stream_plate` | 通过 | a narrow water stream hits a tilted rigid plate and deflects downward | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/11_water_stream_plate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/11_water_stream_plate.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/11_water_stream_plate_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 12 | `three_colored_balls` | 通过 | three small colored MPM elastic balls fall from different heights onto a plane | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/12_three_colored_balls.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/12_three_colored_balls.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/12_three_colored_balls_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 13 | `soft_cylinder_roll` | 通过 | a soft elastic cylinder starts with horizontal velocity and rolls across a floor | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/13_soft_cylinder_roll.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/13_soft_cylinder_roll.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/13_soft_cylinder_roll_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 14 | `liquid_into_bowl` | 通过 | MPM liquid pours into a simple rigid bowl represented by a box container | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/14_liquid_into_bowl.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/14_liquid_into_bowl.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/14_liquid_into_bowl_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 15 | `snow_pile_obstacle` | 通过 | snow particles fall around a central rigid cylinder obstacle | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/15_snow_pile_obstacle.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/15_snow_pile_obstacle.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/15_snow_pile_obstacle_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 16 | `elastic_block_wall` | 通过 | a soft elastic block is launched sideways into a rigid wall | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/16_elastic_block_wall.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/16_elastic_block_wall.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/16_elastic_block_wall_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 17 | `viscous_drop` | 通过 | a viscous MPM liquid droplet slowly falls onto the floor | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/17_viscous_drop.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/17_viscous_drop.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/17_viscous_drop_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 18 | `sand_hourglass` | 通过 | a thin stream of sand falls through a small opening between two rigid boxes | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/18_sand_hourglass.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/18_sand_hourglass.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/18_sand_hourglass_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 19 | `bouncy_pair` | 通过 | two bouncy elastic balls with initial velocities bounce and separate | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/19_bouncy_pair.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/19_bouncy_pair.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/19_bouncy_pair_final.png` | 已完成生成、验证、模拟，并保存视频。 |
| 20 | `mixed_material_demo` | 通过 | a soft elastic ball, a clay cube, and a sand stream interact in one simple scene | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/20_mixed_material_demo.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/20_mixed_material_demo.mp4` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/20_mixed_material_demo_final.png` | 丢弃依赖特定渲染器的普通灯光后，已完成生成、验证、模拟，并保存视频。 |

## 详细日志

### 01. soft_ball_drop

Prompt（原始场景描述）：a red soft elastic ball drops onto a rigid ground plane and bounces

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/01_soft_ball_drop.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/01_soft_ball_drop.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/01_soft_ball_drop.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/01_soft_ball_drop_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/01_soft_ball_drop.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 02. tennis_ball_throw

Prompt（原始场景描述）：a yellow MPM elastic tennis ball is thrown forward and upward, then bounces on the ground

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/02_tennis_ball_throw.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/02_tennis_ball_throw.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/02_tennis_ball_throw.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/02_tennis_ball_throw_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/02_tennis_ball_throw.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 03. two_soft_balls_collide

Prompt（原始场景描述）：two soft rubber balls move toward each other and collide above a flat floor

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/03_two_soft_balls_collide.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/03_two_soft_balls_collide.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/03_two_soft_balls_collide.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/03_two_soft_balls_collide_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/03_two_soft_balls_collide.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 04. water_pour_box

Prompt（原始场景描述）：blue MPM liquid pours from above into a small rigid open box

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/04_water_pour_box.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/04_water_pour_box.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/04_water_pour_box.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/04_water_pour_box_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/04_water_pour_box.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 05. sand_pile

Prompt（原始场景描述）：a stream of tan MPM sand pours onto the ground and forms a small pile

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/05_sand_pile.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/05_sand_pile.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/05_sand_pile.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/05_sand_pile_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/05_sand_pile.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 06. snowball_fall

Prompt（原始场景描述）：a white MPM snowball falls onto a rigid plane and deforms slightly

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/06_snowball_fall.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/06_snowball_fall.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/06_snowball_fall.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/06_snowball_fall_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/06_snowball_fall.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 07. clay_cube_drop

Prompt（原始场景描述）：a red elastoplastic clay cube falls onto the floor and dents

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/07_clay_cube_drop.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/07_clay_cube_drop.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/07_clay_cube_drop.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/07_clay_cube_drop_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/07_clay_cube_drop.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 08. jelly_cube_slide

Prompt（原始场景描述）：a green soft jelly cube starts with horizontal velocity and slides across a smooth floor

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/08_jelly_cube_slide.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/08_jelly_cube_slide.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/08_jelly_cube_slide.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/08_jelly_cube_slide_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/08_jelly_cube_slide.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 09. liquid_splash_ball

Prompt（原始场景描述）：a small blue MPM liquid sphere falls and splashes near a rigid obstacle

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/09_liquid_splash_ball.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/09_liquid_splash_ball.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/09_liquid_splash_ball.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/09_liquid_splash_ball_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/09_liquid_splash_ball.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 10. sand_on_soft_cube

Prompt（原始场景描述）：sand pours onto a soft elastic cube resting on the ground

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/10_sand_on_soft_cube.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/10_sand_on_soft_cube.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/10_sand_on_soft_cube.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/10_sand_on_soft_cube_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/10_sand_on_soft_cube.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 11. water_stream_plate

Prompt（原始场景描述）：a narrow water stream hits a tilted rigid plate and deflects downward

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/11_water_stream_plate.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/11_water_stream_plate.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/11_water_stream_plate.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/11_water_stream_plate_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/11_water_stream_plate.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 12. three_colored_balls

Prompt（原始场景描述）：three small colored MPM elastic balls fall from different heights onto a plane

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/12_three_colored_balls.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/12_three_colored_balls.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/12_three_colored_balls.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/12_three_colored_balls_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/12_three_colored_balls.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 13. soft_cylinder_roll

Prompt（原始场景描述）：a soft elastic cylinder starts with horizontal velocity and rolls across a floor

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/13_soft_cylinder_roll.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/13_soft_cylinder_roll.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/13_soft_cylinder_roll.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/13_soft_cylinder_roll_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/13_soft_cylinder_roll.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 14. liquid_into_bowl

Prompt（原始场景描述）：MPM liquid pours into a simple rigid bowl represented by a box container

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/14_liquid_into_bowl.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/14_liquid_into_bowl.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/14_liquid_into_bowl.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/14_liquid_into_bowl_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/14_liquid_into_bowl.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 15. snow_pile_obstacle

Prompt（原始场景描述）：snow particles fall around a central rigid cylinder obstacle

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/15_snow_pile_obstacle.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/15_snow_pile_obstacle.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/15_snow_pile_obstacle.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/15_snow_pile_obstacle_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/15_snow_pile_obstacle.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 16. elastic_block_wall

Prompt（原始场景描述）：a soft elastic block is launched sideways into a rigid wall

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/16_elastic_block_wall.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/16_elastic_block_wall.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/16_elastic_block_wall.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/16_elastic_block_wall_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/16_elastic_block_wall.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 17. viscous_drop

Prompt（原始场景描述）：a viscous MPM liquid droplet slowly falls onto the floor

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/17_viscous_drop.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/17_viscous_drop.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/17_viscous_drop.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/17_viscous_drop_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/17_viscous_drop.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 18. sand_hourglass

Prompt（原始场景描述）：a thin stream of sand falls through a small opening between two rigid boxes

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/18_sand_hourglass.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/18_sand_hourglass.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/18_sand_hourglass.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/18_sand_hourglass_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/18_sand_hourglass.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 19. bouncy_pair

Prompt（原始场景描述）：two bouncy elastic balls with initial velocities bounce and separate

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/19_bouncy_pair.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/19_bouncy_pair.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/19_bouncy_pair.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/19_bouncy_pair_final.png`

备注：

已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/19_bouncy_pair.json

```

模拟阶段 stderr：

```text
/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/quadrants/_test_tools/warnings_helper.py:11: UserWarning: cannot create weak reference to 'tuple' object. Template mapper caching disabled.
  warnings.warn(message)
libEGL warning: failed to open /dev/dri/renderD131: Permission denied

libEGL warning: failed to open /dev/dri/card4: Permission denied

libEGL warning: failed to open /dev/dri/renderD130: Permission denied

libEGL warning: failed to open /dev/dri/card3: Permission denied

libEGL warning: failed to open /dev/dri/renderD129: Permission denied

libEGL warning: failed to open /dev/dri/card2: Permission denied

libEGL warning: failed to open /dev/dri/renderD128: Permission denied

libEGL warning: failed to open /dev/dri/card0: Permission denied


```

### 20. mixed_material_demo

Prompt（原始场景描述）：a soft elastic ball, a clay cube, and a sand stream interact in one simple scene

状态：通过

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/20_mixed_material_demo.json`
运行 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/json/20_mixed_material_demo.json`
视频：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/20_mixed_material_demo.mp4`
最终 RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/20_mixed_material_demo_final.png`

备注：

丢弃依赖特定渲染器的普通灯光后，已完成生成、验证、模拟，并保存视频。

生成阶段 stderr：

```text
Saved MPM JSON config: /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/raw_json/20_mixed_material_demo.json

```
