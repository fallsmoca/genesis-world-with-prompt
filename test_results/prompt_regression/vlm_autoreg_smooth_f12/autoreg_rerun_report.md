# VLM / 规则模型自回归修正实验报告

日期：2026-07-04

## 1. 实验问题

这次实验想验证一件事：

> 能不能在 LLM 已经生成 MPM JSON 并跑出视频之后，再让 VLM 或其他模型根据图像/视频结果反过来修正初始物理参数？

这里的“修正”不是改 `mpm_json_runner.py` 的物理核心，而是修改 JSON DSL 里的初始设定，例如：

- camera `pos/lookat/fov`
- MPM entity 初始位置、半径、速度
- emitter `droplet_size/speed/stop/every`
- `horizon/render_every/fps`
- MPM bounds 和场景尺度

## 2. 本轮实际模型状态

当前环境里没有可直接调用的 VLM：

- Python 环境没有安装 `openai` 包。
- 本地也没有可用的 VLM image/video inference 后端。
- `imageio` 缺少 ffmpeg/pyav，不能直接读 mp4 帧。

所以本轮采用了一个可替换的基线方案：

```text
final RGB + mp4 文件大小 + JSON 参数
  -> 视觉/物理规则评审器
  -> 生成 candidate JSON
  -> 选 3 个典型场景重跑
  -> 对比原版和候选版
```

同时，每个场景都导出了 VLM prompt。后续只要接入 Qwen-VL、GPT vision 或其他 VLM，就可以把规则评审器替换成真正的视觉模型。

## 3. 新增代码与输出

新增脚本：

```text
genesis-world/examples/tutorials/mpm_autoregressive_physics_tuner.py
```

实验输出目录：

```text
genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12
```

主要产物：

| 路径 | 内容 |
| --- | --- |
| `autoreg_physics_report.md` | 20 个场景的自动评审总报告 |
| `autoreg_records.json` | 结构化评审结果 |
| `candidate_json/` | 20 个下一轮候选 JSON |
| `vlm_prompts/` | 20 个给 VLM 使用的 prompt |
| `candidate_videos/` | 本轮实际重跑的 3 个候选视频 |
| `rerun_comparison_contact_sheet.jpg` | 原版/候选版 final RGB 对照图 |

## 4. 自动评审结果

规则模型分析了 `run_20_long_smooth_f12` 的 20 个场景，认为其中 9 个值得进入下一轮修正：

```text
04_water_pour_box
05_sand_pile
06_snowball_fall
10_sand_on_soft_cube
14_liquid_into_bowl
15_snow_pile_obstacle
18_sand_hourglass
19_bouncy_pair
20_mixed_material_demo
```

主要问题类型：

- 发射器场景 mp4 文件偏小，说明粒子流、液体或沙雪的可见变化可能不足。
- 部分场景 final RGB 的主体偏画面上方或主体不够清楚。
- 部分弹跳/碰撞场景运动可见性偏弱。
- `06_snowball_fall` 只有 40 帧、约 3.33 秒，比当前目标略短。

所有 20 个 candidate JSON 都通过了现有 DSL validation，没有发现 JSON schema、action、material 或 MPM boundary 错误。

## 5. 实际重跑验证

本轮选了 3 个最典型场景重跑候选 JSON：

```text
05_sand_pile
18_sand_hourglass
19_bouncy_pair
```

重跑环境：

- Genesis 使用 `agsim` conda 环境。
- 当前机器没有可用 GPU，Genesis 自动 fallback 到 CPU。
- 软件渲染较慢。
- Quadrants cache 需要把 `HOME/XDG_CACHE_HOME/TI_CACHE_HOME` 指到可写目录。

实际输出：

```text
genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_videos
```

## 6. 重跑对比结果

| 场景 | 原版 mp4 | 候选 mp4 | 变化 | 结论 |
| --- | ---: | ---: | ---: | --- |
| `05_sand_pile` | 143.7 KB | 190.7 KB | +32.7% | 粒子/运动量更明显，但画面仍被灰色地面主导，相机/材质还需进一步调 |
| `18_sand_hourglass` | 63.4 KB | 65.0 KB | +2.5% | 基本没有改善，说明只增大发射器不够，需要修改几何开口、挡板结构或相机 lookat |
| `19_bouncy_pair` | 107.6 KB | 208.2 KB | +93.5% | 明显改善，球更大、更居中，运动可见性增强 |

对应 patch：

### 05_sand_pile

```text
camera pos: [2.5, 2.5, 1.5] -> [1.8, 1.8, 1.22]
camera fov: 40 -> 35
droplet_size: 0.04 -> 0.05
speed: 0.8 -> 0.96
stop: 400 -> 500
```

结果：有一定改善，但不是充分改善。final RGB 里地面仍然占主导，沙粒颜色和地面/光照对比不足。下一轮更应该让 VLM 建议 surface color、camera angle、lookat 高度和背景对比，而不仅仅增加粒子流。

### 18_sand_hourglass

```text
droplet_size: 0.02 -> 0.025
speed: 0.5 -> 0.6
stop: 400 -> 500
```

结果：几乎没有改善。这说明沙漏问题不是简单的粒子量问题，而是结构问题。当前画面更像“两块白色挡板 + 少量粒子”，不太像沙漏。下一轮应该让 VLM 判断几何是否表达了 hourglass，并建议：

- 把两个 box 改成上下漏斗或更明确的收口结构。
- 调整开口大小，让沙流穿过中央。
- 相机从斜侧视角观察，而不是接近俯视。
- 增加沙粒颜色和背景对比。

### 19_bouncy_pair

```text
camera pos: [3, 3, 2] -> [2.16, 2.16, 1.58]
camera fov: 40 -> 35
ball_left velocity: [0.6, 0, 0] -> [0.81, 0, 0]
ball_right velocity: [-0.6, 0, 0] -> [-0.81, 0, 0]
```

结果：改善明显。候选版两个球更大、更接近画面中心，mp4 体积接近翻倍，说明画面变化和运动可见性更强。这个场景证明“看结果再调相机 + 初速度”的自回归方式是可行的。

## 7. 对 VLM 自回归的判断

本轮结论是：

```text
VLM / 模型自回归修正是值得做的，但它应该输出小 patch，而不是重写整个 JSON。
```

原因：

- JSON DSL 已经能稳定跑通，没必要让模型重写完整配置。
- 问题主要出在“初始设定是否让物理过程可见”，例如相机、速度、发射器、几何表达。
- 这些问题非常适合由 VLM 观察 final frame / contact sheet 后给出局部修改。

但规则模型的能力有限：

- 对 `19_bouncy_pair` 这种“主体太小、速度偏弱”的问题很有效。
- 对 `05_sand_pile` 这种“可见性和材质/背景对比”的问题只能部分改善。
- 对 `18_sand_hourglass` 这种“场景语义和几何结构不对”的问题效果很弱，需要真正的 VLM 或更强的场景理解模型。

## 8. 推荐的下一版闭环

建议后续采用这个自回归流程：

```text
1. LLM 根据自然语言生成初始 JSON
2. Genesis 跑视频，保存 mp4 + final/middle frames
3. VLM 读取 contact sheet + JSON 摘要
4. VLM 只输出 JSON Patch
5. patch 经过 validator 检查
6. runner 重跑候选 JSON
7. 对比新旧视频指标和人工观感
8. 稳定规则写回 mpm_json_prompt.txt
```

VLM prompt 已经导出在：

```text
genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/vlm_prompts
```

候选 JSON 已经导出在：

```text
genesis-world/test_results/prompt_regression/vlm_autoreg_smooth_f12/candidate_json
```

## 9. 下一步具体建议

1. 接入真正的 VLM，例如 Qwen-VL 或 GPT vision，让它读取 `rerun_comparison_contact_sheet.jpg` 和对应 JSON。
2. 让 VLM 对 `05_sand_pile` 和 `18_sand_hourglass` 再输出第二轮 patch。
3. 对每个视频保存 25%、50%、75% 三个中间帧，而不是只看 final RGB。
4. 给 prompt 加一条规则：hourglass、bowl、box container 这种结构类场景必须明确几何结构，不要只靠两个 box 暗示。
5. 对发射器场景增加可见性规则：粒子颜色必须和地面/背景有明显对比，camera 必须能看到落点和流线。

## 10. 总结

这次实验说明：

- 自回归修正不是玄学，是可以落地成脚本和候选 JSON 的。
- 即使没有真正 VLM，规则模型也能找出一批问题并改善部分场景。
- 最成功的是 `19_bouncy_pair`，通过拉近相机和提高初速度，视频可见性明显提升。
- 最失败的是 `18_sand_hourglass`，说明纯参数微调无法解决语义/几何结构问题。
- 下一步应该接入真正 VLM，让它做几何语义判断，然后只输出局部 JSON patch。

