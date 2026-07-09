# VLM / 自回归物理初始参数修正实验报告

生成时间：`2026-07-04 00:32:17`
输出目录：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12`

## 实验目的

本实验尝试在已有 20 个 MPM JSON DSL 视频结果上增加一个自回归修正环节：先看输出结果，再反过来修改下一轮 JSON 的初始物理参数、相机和视频设置。

目标不是改 Genesis runner 的物理核心，而是判断 LLM 生成的初始设定是否足够好，并给出下一轮可执行的 JSON 候选。

## 模型接入状态

当前 Python 环境未安装 `openai` 包，也没有本地 VLM mp4/image 推理后端；因此本轮没有直接调用外部 VLM。脚本已导出 VLM prompt，可在有 Qwen-VL / GPT vision / 其他 VLM API 时接入。

本轮实际运行的是一个轻量级视觉/物理规则评审器：读取 final RGB、视频文件大小和 JSON 参数，生成修正建议。同时为每个场景导出了可直接给 VLM 使用的 prompt 文件。

## 判定指标

- `foreground_fraction`：final RGB 中与边界背景颜色差异较大的像素比例，粗略衡量主体是否可见。
- `bbox_area_fraction`：前景包围盒占画面比例，粗略衡量主体是否太小。
- `video_size_kb`：mp4 文件大小，作为运动量/粒子可见性的弱代理。
- `expected_frames` 和 `expected_duration_sec`：由 `horizon/render_every/fps` 推算出的视频帧数和播放时间。

## 结果总表

| # | 场景 | 前景占比 | bbox占比 | 帧数 | 时长 | mp4 KB | 结论 | 候选 JSON | VLM prompt |
|---:|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `01_soft_ball_drop` | 0.28701 | 0.54375 | 50 | 4.167 | 305.8 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/01_soft_ball_drop_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/01_soft_ball_drop_vlm_prompt.txt` |
| 2 | `02_tennis_ball_throw` | 0.28292 | 0.50156 | 50 | 4.167 | 238.6 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/02_tennis_ball_throw_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/02_tennis_ball_throw_vlm_prompt.txt` |
| 3 | `03_two_soft_balls_collide` | 0.29513 | 0.63906 | 50 | 4.167 | 449.6 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/03_two_soft_balls_collide_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/03_two_soft_balls_collide_vlm_prompt.txt` |
| 4 | `04_water_pour_box` | 0.28965 | 0.84688 | 60 | 5.0 | 283.9 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/04_water_pour_box_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/04_water_pour_box_vlm_prompt.txt` |
| 5 | `05_sand_pile` | 0.22192 | 0.92778 | 70 | 5.833 | 143.7 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/05_sand_pile_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/05_sand_pile_vlm_prompt.txt` |
| 6 | `06_snowball_fall` | 0.28316 | 0.64219 | 40 | 3.333 | 204.0 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/06_snowball_fall_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/06_snowball_fall_vlm_prompt.txt` |
| 7 | `07_clay_cube_drop` | 0.28834 | 0.66875 | 50 | 4.167 | 293.5 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/07_clay_cube_drop_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/07_clay_cube_drop_vlm_prompt.txt` |
| 8 | `08_jelly_cube_slide` | 0.2892 | 0.70156 | 50 | 4.167 | 326.8 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/08_jelly_cube_slide_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/08_jelly_cube_slide_vlm_prompt.txt` |
| 9 | `09_liquid_splash_ball` | 0.57607 | 0.98333 | 50 | 4.167 | 430.1 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/09_liquid_splash_ball_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/09_liquid_splash_ball_vlm_prompt.txt` |
| 10 | `10_sand_on_soft_cube` | 0.312 | 1.0 | 70 | 5.833 | 254.4 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/10_sand_on_soft_cube_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/10_sand_on_soft_cube_vlm_prompt.txt` |
| 11 | `11_water_stream_plate` | 0.35716 | 0.85 | 70 | 5.833 | 1670.7 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/11_water_stream_plate_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/11_water_stream_plate_vlm_prompt.txt` |
| 12 | `12_three_colored_balls` | 0.29185 | 0.61562 | 50 | 4.167 | 407.7 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/12_three_colored_balls_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/12_three_colored_balls_vlm_prompt.txt` |
| 13 | `13_soft_cylinder_roll` | 0.28758 | 0.70781 | 50 | 4.167 | 287.1 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/13_soft_cylinder_roll_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/13_soft_cylinder_roll_vlm_prompt.txt` |
| 14 | `14_liquid_into_bowl` | 0.0264 | 0.18015 | 60 | 5.0 | 227.9 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/14_liquid_into_bowl_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/14_liquid_into_bowl_vlm_prompt.txt` |
| 15 | `15_snow_pile_obstacle` | 0.30237 | 0.67031 | 60 | 5.0 | 263.1 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/15_snow_pile_obstacle_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/15_snow_pile_obstacle_vlm_prompt.txt` |
| 16 | `16_elastic_block_wall` | 0.30953 | 0.69688 | 50 | 4.167 | 289.1 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/16_elastic_block_wall_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/16_elastic_block_wall_vlm_prompt.txt` |
| 17 | `17_viscous_drop` | 0.28038 | 0.81944 | 50 | 4.167 | 418.7 | 可保持 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/17_viscous_drop_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/17_viscous_drop_vlm_prompt.txt` |
| 18 | `18_sand_hourglass` | 0.04674 | 0.3342 | 60 | 5.0 | 63.4 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/18_sand_hourglass_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/18_sand_hourglass_vlm_prompt.txt` |
| 19 | `19_bouncy_pair` | 0.17054 | 0.71667 | 50 | 4.167 | 107.6 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/19_bouncy_pair_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/19_bouncy_pair_vlm_prompt.txt` |
| 20 | `20_mixed_material_demo` | 0.33172 | 0.85 | 50 | 4.167 | 190.6 | 建议修正 | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/20_mixed_material_demo_candidate.json` | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts/20_mixed_material_demo_vlm_prompt.txt` |

## 场景级分析

### 01. 01_soft_ball_drop

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/01_soft_ball_drop.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/01_soft_ball_drop_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/01_soft_ball_drop_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.28701,
    "bbox_area_fraction": 0.54375,
    "brightness": 0.16774,
    "contrast": 0.07785,
    "foreground_center": [
      0.4995,
      0.1905
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      347
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 305.8
  }
}
```

### 02. 02_tennis_ball_throw

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/02_tennis_ball_throw.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/02_tennis_ball_throw_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/02_tennis_ball_throw_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.28292,
    "bbox_area_fraction": 0.50156,
    "brightness": 0.16778,
    "contrast": 0.07587,
    "foreground_center": [
      0.5003,
      0.1861
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      320
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 238.6
  }
}
```

### 03. 03_two_soft_balls_collide

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/03_two_soft_balls_collide.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/03_two_soft_balls_collide_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/03_two_soft_balls_collide_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.29513,
    "bbox_area_fraction": 0.63906,
    "brightness": 0.17124,
    "contrast": 0.08669,
    "foreground_center": [
      0.4987,
      0.2016
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      408
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 449.6
  }
}
```

### 04. 04_water_pour_box

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/04_water_pour_box.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/04_water_pour_box_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/04_water_pour_box_candidate.json`

自动发现的问题：

- 发射器场景的视频体积偏低，粒子流可能不够明显

建议方向：

- 提高 droplet_size/speed/stop，保证有足够粒子进入画面

已写入候选 JSON 的 patch：

- liquid_spout: droplet_size 0.04 -> 0.0500
- liquid_spout: speed 1.0 -> 1.2000
- liquid_spout: stop 200 -> 300

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.28965,
    "bbox_area_fraction": 0.84688,
    "brightness": 0.16959,
    "contrast": 0.07845,
    "foreground_center": [
      0.4994,
      0.1982
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      541
    ]
  },
  "video": {
    "horizon": 600,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 60,
    "expected_duration_sec": 5.0,
    "video_size_kb": 283.9
  }
}
```

### 05. 05_sand_pile

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/05_sand_pile.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/05_sand_pile_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/05_sand_pile_candidate.json`

自动发现的问题：

- 前景中心偏离画面中心：[0.4988, 0.1154]
- mp4 文件较小：143.7 KB，可能运动量/可见粒子较少
- 发射器场景的视频体积偏低，粒子流可能不够明显

建议方向：

- 调整 camera lookat 到主要交互区域
- 增加初始速度、发射速度、发射持续时间，或拉近相机
- 提高 droplet_size/speed/stop，保证有足够粒子进入画面

已写入候选 JSON 的 patch：

- output_cam: camera pos [2.5, 2.5, 1.5] -> [1.8, 1.8, 1.22]
- output_cam: camera fov 40 -> 35.0
- sand_stream: droplet_size 0.04 -> 0.0500
- sand_stream: speed 0.8 -> 0.9600
- sand_stream: stop 400 -> 500

指标：

```json
{
  "image": {
    "exists": true,
    "width": 480,
    "height": 360,
    "foreground_fraction": 0.22192,
    "bbox_area_fraction": 0.92778,
    "brightness": 0.44208,
    "contrast": 0.19222,
    "foreground_center": [
      0.4988,
      0.1154
    ],
    "foreground_bbox": [
      0,
      0,
      479,
      333
    ]
  },
  "video": {
    "horizon": 700,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 70,
    "expected_duration_sec": 5.833,
    "video_size_kb": 143.7
  }
}
```

### 06. 06_snowball_fall

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/06_snowball_fall.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/06_snowball_fall_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/06_snowball_fall_candidate.json`

自动发现的问题：

- 视频帧数/时长偏低：40 frames, 3.33s

建议方向：

- 增加 horizon 或降低 render_every，保持 fps=12

已写入候选 JSON 的 patch：

- run.horizon 400 -> 600

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.28316,
    "bbox_area_fraction": 0.64219,
    "brightness": 0.16851,
    "contrast": 0.08012,
    "foreground_center": [
      0.4995,
      0.188
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      410
    ]
  },
  "video": {
    "horizon": 400,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 40,
    "expected_duration_sec": 3.333,
    "video_size_kb": 204.0
  }
}
```

### 07. 07_clay_cube_drop

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/07_clay_cube_drop.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/07_clay_cube_drop_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/07_clay_cube_drop_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.28834,
    "bbox_area_fraction": 0.66875,
    "brightness": 0.1686,
    "contrast": 0.07922,
    "foreground_center": [
      0.4995,
      0.1958
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      427
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 293.5
  }
}
```

### 08. 08_jelly_cube_slide

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/08_jelly_cube_slide.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/08_jelly_cube_slide_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/08_jelly_cube_slide_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.2892,
    "bbox_area_fraction": 0.70156,
    "brightness": 0.16857,
    "contrast": 0.07667,
    "foreground_center": [
      0.4974,
      0.1975
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      448
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 326.8
  }
}
```

### 09. 09_liquid_splash_ball

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/09_liquid_splash_ball.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/09_liquid_splash_ball_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/09_liquid_splash_ball_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 480,
    "height": 360,
    "foreground_fraction": 0.57607,
    "bbox_area_fraction": 0.98333,
    "brightness": 0.1788,
    "contrast": 0.12695,
    "foreground_center": [
      0.4986,
      0.4249
    ],
    "foreground_bbox": [
      0,
      0,
      479,
      353
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 430.1
  }
}
```

### 10. 10_sand_on_soft_cube

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/10_sand_on_soft_cube.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/10_sand_on_soft_cube_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/10_sand_on_soft_cube_candidate.json`

自动发现的问题：

- 发射器场景的视频体积偏低，粒子流可能不够明显

建议方向：

- 提高 droplet_size/speed/stop，保证有足够粒子进入画面

已写入候选 JSON 的 patch：

- sand_stream: droplet_size 0.04 -> 0.0500
- sand_stream: speed 1.0 -> 1.2000
- sand_stream: stop 300 -> 400

指标：

```json
{
  "image": {
    "exists": true,
    "width": 480,
    "height": 360,
    "foreground_fraction": 0.312,
    "bbox_area_fraction": 1.0,
    "brightness": 0.172,
    "contrast": 0.08219,
    "foreground_center": [
      0.5742,
      0.2272
    ],
    "foreground_bbox": [
      0,
      0,
      479,
      359
    ]
  },
  "video": {
    "horizon": 700,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 70,
    "expected_duration_sec": 5.833,
    "video_size_kb": 254.4
  }
}
```

### 11. 11_water_stream_plate

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/11_water_stream_plate.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/11_water_stream_plate_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/11_water_stream_plate_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.35716,
    "bbox_area_fraction": 0.85,
    "brightness": 0.18943,
    "contrast": 0.1278,
    "foreground_center": [
      0.4994,
      0.2843
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      543
    ]
  },
  "video": {
    "horizon": 700,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 70,
    "expected_duration_sec": 5.833,
    "video_size_kb": 1670.7
  }
}
```

### 12. 12_three_colored_balls

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/12_three_colored_balls.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/12_three_colored_balls_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/12_three_colored_balls_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.29185,
    "bbox_area_fraction": 0.61562,
    "brightness": 0.16968,
    "contrast": 0.08312,
    "foreground_center": [
      0.4992,
      0.196
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      393
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 407.7
  }
}
```

### 13. 13_soft_cylinder_roll

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/13_soft_cylinder_roll.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/13_soft_cylinder_roll_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/13_soft_cylinder_roll_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.28758,
    "bbox_area_fraction": 0.70781,
    "brightness": 0.16927,
    "contrast": 0.08077,
    "foreground_center": [
      0.4968,
      0.1955
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      452
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 287.1
  }
}
```

### 14. 14_liquid_into_bowl

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/14_liquid_into_bowl.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/14_liquid_into_bowl_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/14_liquid_into_bowl_candidate.json`

自动发现的问题：

- 发射器场景的视频体积偏低，粒子流可能不够明显

建议方向：

- 提高 droplet_size/speed/stop，保证有足够粒子进入画面

已写入候选 JSON 的 patch：

- liquid_spout: droplet_size 0.04 -> 0.0500
- liquid_spout: speed 1.0 -> 1.2000
- liquid_spout: stop 400 -> 500

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.0264,
    "bbox_area_fraction": 0.18015,
    "brightness": 0.09145,
    "contrast": 0.08052,
    "foreground_center": [
      0.4969,
      0.6199
    ],
    "foreground_bbox": [
      244,
      328,
      714,
      562
    ]
  },
  "video": {
    "horizon": 600,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 60,
    "expected_duration_sec": 5.0,
    "video_size_kb": 227.9
  }
}
```

### 15. 15_snow_pile_obstacle

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/15_snow_pile_obstacle.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/15_snow_pile_obstacle_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/15_snow_pile_obstacle_candidate.json`

自动发现的问题：

- 发射器场景的视频体积偏低，粒子流可能不够明显

建议方向：

- 提高 droplet_size/speed/stop，保证有足够粒子进入画面

已写入候选 JSON 的 patch：

- snow_emitter: droplet_size 0.03 -> 0.0375
- snow_emitter: speed 1.2 -> 1.4400

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.30237,
    "bbox_area_fraction": 0.67031,
    "brightness": 0.18285,
    "contrast": 0.12907,
    "foreground_center": [
      0.4994,
      0.2095
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      428
    ]
  },
  "video": {
    "horizon": 600,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 60,
    "expected_duration_sec": 5.0,
    "video_size_kb": 263.1
  }
}
```

### 16. 16_elastic_block_wall

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/16_elastic_block_wall.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/16_elastic_block_wall_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/16_elastic_block_wall_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 960,
    "height": 640,
    "foreground_fraction": 0.30953,
    "bbox_area_fraction": 0.69688,
    "brightness": 0.17727,
    "contrast": 0.09631,
    "foreground_center": [
      0.4912,
      0.2196
    ],
    "foreground_bbox": [
      0,
      0,
      959,
      445
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 289.1
  }
}
```

### 17. 17_viscous_drop

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/17_viscous_drop.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/17_viscous_drop_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/17_viscous_drop_candidate.json`

自动发现的问题：

- 自动指标没有发现明显问题

建议方向：

- 保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率

已写入候选 JSON 的 patch：

- no JSON changes proposed

指标：

```json
{
  "image": {
    "exists": true,
    "width": 480,
    "height": 360,
    "foreground_fraction": 0.28038,
    "bbox_area_fraction": 0.81944,
    "brightness": 0.17657,
    "contrast": 0.09828,
    "foreground_center": [
      0.4991,
      0.226
    ],
    "foreground_bbox": [
      0,
      0,
      479,
      294
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 418.7
  }
}
```

### 18. 18_sand_hourglass

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/18_sand_hourglass.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/18_sand_hourglass_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/18_sand_hourglass_candidate.json`

自动发现的问题：

- mp4 文件较小：63.4 KB，可能运动量/可见粒子较少
- 发射器场景的视频体积偏低，粒子流可能不够明显

建议方向：

- 增加初始速度、发射速度、发射持续时间，或拉近相机
- 提高 droplet_size/speed/stop，保证有足够粒子进入画面

已写入候选 JSON 的 patch：

- sand_stream: droplet_size 0.02 -> 0.0250
- sand_stream: speed 0.5 -> 0.6000
- sand_stream: stop 400 -> 500

指标：

```json
{
  "image": {
    "exists": true,
    "width": 480,
    "height": 360,
    "foreground_fraction": 0.04674,
    "bbox_area_fraction": 0.3342,
    "brightness": 0.20737,
    "contrast": 0.15159,
    "foreground_center": [
      0.6779,
      0.3356
    ],
    "foreground_bbox": [
      204,
      57,
      453,
      287
    ]
  },
  "video": {
    "horizon": 600,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 60,
    "expected_duration_sec": 5.0,
    "video_size_kb": 63.4
  }
}
```

### 19. 19_bouncy_pair

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/19_bouncy_pair.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/19_bouncy_pair_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/19_bouncy_pair_candidate.json`

自动发现的问题：

- 前景中心偏离画面中心：[0.4972, 0.1093]
- mp4 文件较小：107.6 KB，可能运动量/可见粒子较少
- 碰撞/弹跳类场景运动可见性偏弱

建议方向：

- 调整 camera lookat 到主要交互区域
- 增加初始速度、发射速度、发射持续时间，或拉近相机
- 提高 set_velocity，降低相机距离，确保碰撞发生在画面中心

已写入候选 JSON 的 patch：

- output_cam: camera pos [3, 3, 2] -> [2.16, 2.16, 1.58]
- output_cam: camera fov 40 -> 35.0
- ball_left: set_velocity [0.6, 0, 0] -> [0.81, 0.0, 0.0]
- ball_right: set_velocity [-0.6, 0, 0] -> [-0.81, 0.0, 0.0]

指标：

```json
{
  "image": {
    "exists": true,
    "width": 480,
    "height": 360,
    "foreground_fraction": 0.17054,
    "bbox_area_fraction": 0.71667,
    "brightness": 0.402,
    "contrast": 0.14351,
    "foreground_center": [
      0.4972,
      0.1093
    ],
    "foreground_bbox": [
      0,
      0,
      479,
      257
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 107.6
  }
}
```

### 20. 20_mixed_material_demo

原始 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/20_mixed_material_demo.json`
final RGB：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_long_smooth_f12/videos/20_mixed_material_demo_final.png`
候选 JSON：`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json/20_mixed_material_demo_candidate.json`

自动发现的问题：

- 发射器场景的视频体积偏低，粒子流可能不够明显
- 碰撞/弹跳类场景运动可见性偏弱

建议方向：

- 提高 droplet_size/speed/stop，保证有足够粒子进入画面
- 提高 set_velocity，降低相机距离，确保碰撞发生在画面中心

已写入候选 JSON 的 patch：

- sand_emitter: droplet_size 0.02 -> 0.0250
- sand_emitter: speed 1.2 -> 1.4400
- sand_emitter: stop 400 -> 480
- soft_ball: set_velocity [0.5, 0, 0] -> [0.675, 0.0, 0.0]

指标：

```json
{
  "image": {
    "exists": true,
    "width": 480,
    "height": 360,
    "foreground_fraction": 0.33172,
    "bbox_area_fraction": 0.85,
    "brightness": 0.17748,
    "contrast": 0.08644,
    "foreground_center": [
      0.4958,
      0.2893
    ],
    "foreground_bbox": [
      0,
      0,
      479,
      305
    ]
  },
  "video": {
    "horizon": 500,
    "render_every": 10,
    "fps": 12.0,
    "expected_frames": 50,
    "expected_duration_sec": 4.167,
    "video_size_kb": 190.6
  }
}
```

## 总结

- 共分析 `20` 个场景。
- 自动规则认为 `9` 个场景值得进入下一轮修正。
- 当前最常见的问题不是 JSON 语法，而是视觉与物理初始设定：主体太小、相机太远、粒子流不够明显、碰撞速度偏弱或视频帧数偏少。
- VLM 最适合接在这个环节：它不需要重新生成整个场景，只需要根据图像和 JSON 输出少量 patch。

## 下一步建议

1. 把 `vlm_prompts/` 里的 prompt 交给 Qwen-VL、GPT-4o/4.1 vision 或其他 VLM，要求只返回 JSON patch。
2. 将 VLM patch 应用到 `candidate_json/`，再重跑一轮 20 个视频。
3. 对比新旧 contact sheet、mp4 大小、前景占比和人工观感，确认哪些规则真的提升了物理可读性。
4. 稳定后把高置信规则写回 `mpm_json_prompt.txt`，低置信规则保留在自回归修正器里。