# MPM JSON DSL Debug Improvements

Run directory: `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5`

Main report with all 20 prompts, JSON paths, video paths, final RGB paths, and stderr snippets:
`/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/regression_report.md`

## Batch Setup

- Regression harness: `/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_prompt_regression.py`
- Scene count: 20 natural-language prompts
- Pipeline: natural language prompt -> LLM JSON -> validation/sanitization -> Genesis MPM runner -> mp4/png/json outputs
- Debug horizon: 5 steps per scene, for fast smoke videos
- Output videos: `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos`
- Final result after fixes: 20 passed, 0 failed

## Debugged Prompt Cases

The regression set covers these scene families:

1. soft elastic ball drop
2. tennis ball with initial velocity
3. two soft balls colliding
4. liquid pouring into a rigid box
5. sand stream forming a pile
6. snowball falling and deforming
7. elastoplastic clay cube drop
8. jelly cube sliding with initial velocity
9. liquid sphere splashing near an obstacle
10. sand falling onto a soft cube
11. water stream hitting a tilted plate
12. three colored elastic balls
13. soft cylinder rolling/sliding
14. liquid into a simple box bowl
15. snow around a cylinder obstacle
16. elastic block launched into a wall
17. viscous liquid droplet
18. hourglass-style sand stream
19. two bouncy balls separating
20. mixed elastic, elastoplastic, and sand scene

Each prompt and its generated video path are recorded in `regression_report.md`.

## Problems Found And Fixes

### 1. MPM Boundary Violations

Earlier generated scenes sometimes placed MPM objects or emit droplets too close to the padded solver boundary.

Fix:
- The prompt now states explicit usable-boundary logic: padding is `3 / grid_density`, and every MPM entity or emit droplet AABB must fit inside `[lower_bound + padding, upper_bound - padding]`.
- The validator reports boundary failures with entity min/max and usable min/max.

Result:
- The 20-scene batch did not fail on boundary placement after prompt tightening.

### 2. Unsupported Surface Types

The LLM sometimes used `surface.type = "liquid"` for liquid materials.

Fix:
- The prompt now explicitly says liquid behavior belongs in `material.type = "mpm.liquid"`, not in `surface.type`.
- Allowed surfaces are constrained to `default`, `rough`, `smooth`, `glass`, `iron`, `aluminium`, `gold`, and `plastic`.

Result:
- Liquid scenes validate with supported surfaces.

### 3. Unsupported Material Parameters

The LLM sometimes attached parameters like `model` to `mpm.liquid`, which Genesis does not accept.

Fix:
- Material parameter ranges and allowed fields are now written directly into `mpm_json_prompt.txt`.
- The generator/runner sanitization removes unsupported material parameters before running.

Result:
- Liquid, sand, snow, elastic, and elastoplastic prompts all generated runnable configs in the regression run.

### 4. Action Shape Errors

Some generated actions used missing or wrong fields, such as `post_build` actions without `value`, or emit parameters placed at the wrong level.

Fix:
- The DSL prompt now requires explicit action forms.
- Emit action sanitization moves timing fields into the action level, converts `velocity` into `direction + speed`, removes unsupported fields such as `rate`, and sets a default droplet shape when missing.

Result:
- Emit scenes such as water pouring, sand pile, snow obstacle, and hourglass sand ran successfully.

### 5. Camera Name And Parameter Drift

The LLM sometimes referenced camera names that were not defined, or used `type: "perspective"` instead of Genesis camera params.

Fix:
- Camera sanitization moves top-level camera keys into `params`.
- `type: "perspective"` is normalized to `params.model = "pinhole"`.
- Validation catches unknown camera names in render actions.

Result:
- All rendered regression scenes produced final RGB images and videos.

### 6. Renderer-Dependent Lights

The 20th prompt originally failed because the LLM generated a directional light. The runner accepted ordinary `light` schema, but `scene.add_light` failed under the current render path with:

`This method is only supported by BatchRenderer. Please use 'add_mesh_light' when using RayTracer.`

Fix:
- The prompt now says default MPM JSON scenes must use `"lights": []`.
- Ordinary, directional, point, spot, ambient, and sun lights are disallowed for default scenes.
- `mpm_json_generate.py` and `mpm_json_runner.py` now drop ordinary renderer-dependent lights and keep only explicit `mesh_light`.

Result:
- The 20th mixed-material scene reran successfully and produced:
  `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5/videos/20_mixed_material_demo.mp4`

## Code Changes

- `/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_prompt.txt`
  - Added stricter numeric ranges and valid parameter constraints.
  - Added explicit MPM boundary placement rules.
  - Tightened material/surface/emitter/action/camera/light instructions.

- `/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_generate.py`
  - Added sanitization for camera and light drift.
  - Drops ordinary lights by default, preserving only explicit `mesh_light`.

- `/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_runner.py`
  - Mirrors camera/light sanitization at runtime so direct JSON runs are protected.
  - Drops ordinary lights before scene construction.

- `/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_prompt_regression.py`
  - Adds a 20-prompt regression suite.
  - Saves raw JSON, runnable JSON, mp4, final RGB, and markdown/jsonl logs.

- `/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_dsl.md`
  - Documents the stricter numeric ranges and DSL constraints.

## Re-run Command

Use this command to repeat the 20-scene debug batch:

```bash
cd /mnt/hdd/gs_dev/genesis-world
HOME=/mnt/hdd/gs_dev \
MPLCONFIGDIR=/mnt/hdd/gs_dev/.cache/matplotlib \
XDG_CACHE_HOME=/mnt/hdd/gs_dev/.cache \
PYTHONPATH=/mnt/hdd/gs_dev/genesis-world \
/mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python examples/tutorials/mpm_prompt_regression.py \
  --limit 20 \
  --max-horizon 5 \
  --timeout 240 \
  --run-dir /mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/run_20_h5
```

For longer videos, increase `--max-horizon`.
