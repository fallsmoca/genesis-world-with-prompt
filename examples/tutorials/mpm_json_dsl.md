# MPM JSON DSL

This DSL is a safe, declarative layer over Genesis MPM scene construction. It is
designed as an LLM target:

```text
natural language
  -> mpm_json_generate.py + mpm_json_prompt.txt
  -> MPM JSON config
  -> mpm_json_runner.py
  -> Genesis simulation
```

Unlike the older `tests/src/scene_builder.py` pipeline, this flow does not ask
the LLM to generate Python. The LLM only emits a constrained JSON object, and
`mpm_json_runner.py` maps that JSON to whitelisted Genesis APIs.

## Files

- `mpm_json_prompt.txt`: system prompt for the LLM.
- `mpm_json_config.py`: OpenAI-compatible LLM endpoint configuration.
- `mpm_json_llm_client.py`: small LLM client.
- `mpm_json_generate.py`: natural language -> MPM JSON config.
- `mpm_json_runner.py`: MPM JSON config -> Genesis simulation.
- `mpm_scene.example.json`: small generated-style example.
- `mpm_scene.full.example.json`: larger example with emitter and constraints.

## Top-Level Shape

```json
{
  "init": {},
  "scene": {},
  "entities": [],
  "emitters": [],
  "cameras": [],
  "lights": [],
  "build": {},
  "post_build": [],
  "run": {
    "horizon": 1000,
    "render_every": 10,
    "actions": []
  },
  "output": {
    "dir": "/mnt/hdd/gs_dev/genesis-world/test_results",
    "name": "scene_name",
    "fps": 60,
    "record_video": true,
    "save_final_rgb": true
  }
}
```

## Scene Construction Order

1. `init`: calls `gs.init`.
2. `scene`: creates `gs.Scene`.
3. `entities`: adds rigid, tool, MPM, SPH, PBD, or FEM entities.
4. `emitters`: adds particle emitters.
5. `cameras`: adds visualization objects for recording.
6. `lights`: defaults to empty; only explicit `mesh_light` entries are kept.
7. `build`: calls `scene.build`.
8. `post_build`: runs built-scene setup such as constraints or controller gains.
9. `run.actions`: runs step actions before every `scene.step`.
10. `output`: records camera RGB frames and saves video/final image.

Use `post_build` for one-time initial state setup. For example, an MPM ball's
initial velocity should be set after `scene.build` and before the first
simulation step:

```json
"post_build": [
  {
    "type": "set_velocity",
    "entity": "tennis_ball",
    "value": [2.0, 0.0, 1.5]
  }
]
```

For MPM entities, `value` is a velocity vector assigned to all particles in the
entity. Use `run.actions` with `start: 0` and `stop: 1` only when you explicitly
want the velocity applied as a first-step action instead of initial state.

## Supported Constructors

Morphs:

- `plane`
- `box`
- `sphere`
- `cylinder`
- `mesh`
- `mesh_set`
- `urdf`
- `mjcf`

Materials:

- `mpm.elastic`
- `mpm.elastoplastic`
- `mpm.liquid`
- `mpm.muscle`
- `mpm.sand`
- `mpm.snow`
- `rigid`
- `tool`
- `sph.liquid`
- `pbd.liquid`
- `pbd.particle`
- `fem.elastic`
- `fem.muscle`

MPM material parameter notes:

- `model` is valid only for `mpm.elastic` and `mpm.muscle`, with values
  `corotation` or `neohooken`.
- Do not put `model` on `mpm.liquid`, `mpm.sand`, `mpm.snow`, or
  `mpm.elastoplastic`.
- `mpm.liquid` may use parameters such as `E`, `nu`, `rho`, `sampler`, and
  `viscous`.

Surfaces:

- `default`
- `rough`
- `smooth`
- `glass`
- `iron`
- `aluminium`
- `gold`
- `plastic`

`liquid` is not a surface type. Use `mpm.liquid`, `sph.liquid`, or
`pbd.liquid` as the material, and use a visual surface such as `smooth`,
`rough`, or `default`.

## Parameter Ranges

The LLM prompt intentionally keeps generated scenes in conservative ranges.
These are not Genesis's absolute physical limits; they are stable defaults for
the JSON DSL.

Scene ranges:

- `sim_options.dt`: `0.001` to `0.005`.
- `sim_options.substeps`: `8` to `32`.
- `mpm_options.grid_density`: `32` to `96`, usually `64`.
- `run.horizon`: `100` to `1200`, usually `300` to `700`.
- `viewer_options.camera_fov`: `20` to `75`.
- `output.fps`: `24` to `60`.

Geometry ranges:

- `sphere.radius`: `0.02` to `0.4`.
- `box.size` components: `0.02` to `1.5`.
- `cylinder.radius`: `0.02` to `0.35`.
- `cylinder.height`: `0.05` to `1.5`.
- RGBA color components: `0` to `1`.

MPM material ranges:

- `E`: overall `1e3` to `1e7`, usually `1e4` to `1e6`.
- `rho`: overall `50` to `3000`, usually `100` to `2000`.
- `nu`: `-1 < nu < 0.5`, usually `0.2` to `0.35`.
- `mpm.liquid`: prefer `E` `1e4` to `1e5`, `rho` `500` to `1500`.
- `mpm.sand.friction_angle`: `20` to `60`, usually `30` to `50`.
- `mpm.muscle.n_groups`: `1` to `16`.

Emitter/action ranges:

- `max_particles`: `1000` to `200000`.
- `droplet_size`: `0.005` to `0.2`.
- `speed`: `0.05` to `5.0`.
- initial MPM velocity components: usually `-5` to `5`.
- action `start`, `stop`, and `every`: nonnegative integers, with `start < stop` when `stop` is present.

## Time Values

Any action value can be a literal number/list, or a small schedule object:

```json
{"type": "constant", "value": [0.0, 0.0, -1.0]}
{"type": "linear", "start": [0.0, 0.0, 0.0], "velocity": [0.0, 0.0, 0.001]}
{"type": "sine", "base": [0.0, 0.0, -1.0], "amplitude": [0.0, 0.35, 0.0], "omega": 0.1}
{"type": "triangle", "base": [0.0, 0.0, 0.55, 1.0, 0.0, 0.0, 0.0], "amplitude": [0.0, 0.0, 0.15, 0.0, 0.0, 0.0, 0.0], "period": 200}
```

## Actions

Common action fields:

- `type`: action type.
- `start`: first step, default `0`.
- `stop`: first excluded step, optional.
- `every`: step interval, default `1`.

Supported action types:

- `emit`
- `render`
- `mpm_actuation`
- `set_position`
- `set_velocity`
- `set_qpos`
- `set_dofs_position`
- `set_dofs_kp`
- `set_dofs_kv`
- `set_dofs_force_range`
- `control_dofs_position`
- `control_dofs_velocity`
- `control_dofs_force`
- `ik_control`
- `particle_constraint`
- `remove_particle_constraints`

For rigid DOF actions, use either `dofs_idx_local` or `joint_names`.

Emit action parameters are passed to Genesis `Emitter.emit`. Use:
`droplet_shape`, `droplet_size`, `pos`, `direction`, `speed`, and optionally
`droplet_length`, `theta`, or `p_size`. Put scheduling fields such as `start`,
`stop`, and `every` on the action itself, not inside `params`.
`droplet_size` is a diameter/width, so boundary checks use roughly
`droplet_size / 2` plus any half-length along the emission direction.
Do not use non-Genesis emitter fields such as `rate`, `velocity`, or
`time_variation` inside `params`.

For render actions, `cameras` must reference camera names defined in the
top-level `cameras` array. If no camera is defined, omit `cameras`; the runner
will create an `output_cam` automatically.

Initial MPM velocity example:

```json
{
  "type": "set_velocity",
  "entity": "soft_ball",
  "value": [1.5, 0.0, 2.0]
}
```

Put that action in `post_build` for initial velocity. The vector is `[vx, vy,
vz]` in world coordinates.

## Output

`mpm_json_runner.py` saves rendered results by default. If the JSON does not
define any camera, the runner creates an `output_cam` automatically.

Default output directory:

```text
/mnt/hdd/gs_dev/genesis-world/test_results
```

Output fields:

- `dir`: directory for generated files.
- `name`: basename used for generated files.
- `video`: optional explicit mp4 path.
- `final_rgb`: optional explicit final png path.
- `fps`: video fps, default `60`.
- `render_every`: render cadence, default `1`.
- `record_video`: save mp4, default `true`.
- `save_final_rgb`: save final RGB frame, default `true`.
- `enabled`: set `false` to disable output.

Example:

```json
"output": {
  "dir": "/mnt/hdd/gs_dev/genesis-world/test_results",
  "name": "soft_ball_fall",
  "fps": 60,
  "record_video": true,
  "save_final_rgb": true
}
```

## Pipeline Usage

### 1. Configure LLM API

The generator reads OpenAI-compatible environment variables:

```bash
export LLM_API_KEY="..."
export LLM_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export LLM_MODEL="qwen3.6-plus-2026-04-02"
```

`LLM_BASE_URL` and `LLM_MODEL` have defaults in `mpm_json_config.py`, but the API
key must be supplied through `LLM_API_KEY` or `DASHSCOPE_API_KEY`.

### 2. Generate JSON From Natural Language

```bash
cd /mnt/hdd/gs_dev/genesis-world
PYTHONPATH=. /mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python \
  examples/tutorials/mpm_json_generate.py \
  --scene "a red soft ball falls onto a rigid ground plane and bounces" \
  --output /mnt/hdd/gs_dev/genesis-world/test_results/json/mpm_ball.json
```

This calls the LLM, validates the returned JSON, and writes:

```text
/mnt/hdd/gs_dev/genesis-world/test_results/json/mpm_ball.json
```

If `--output` is omitted, the generator writes a timestamped JSON file under:

```text
/mnt/hdd/gs_dev/genesis-world/test_results/json/
```

### 3. Run The Generated Scene

```bash
PYTHONPATH=. /mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python \
  examples/tutorials/mpm_json_runner.py /mnt/hdd/gs_dev/genesis-world/test_results/json/mpm_ball.json -nv
```

You can also generate and run in one command:

```bash
PYTHONPATH=. /mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python \
  examples/tutorials/mpm_json_generate.py \
  --scene "a stream of sand pours onto a soft elastic cube" \
  --output /mnt/hdd/gs_dev/genesis-world/test_results/json/mpm_sand_cube.json \
  --run -nv
```

### Web LLM Mode

If you do not want to use an API key, generate a prompt file:

```bash
PYTHONPATH=. /mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python \
  examples/tutorials/mpm_json_generate.py \
  --scene "water pours from above into a soft bowl" \
  --prompt-out /mnt/hdd/gs_dev/genesis-world/test_results/prompts/mpm_prompt.txt \
  --no-api
```

Paste the prompt into a web LLM, save the returned JSON to:

```text
/mnt/hdd/gs_dev/genesis-world/test_results/json/mpm_response.txt
```

then validate and convert it:

```bash
PYTHONPATH=. /mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python \
  examples/tutorials/mpm_json_generate.py \
  --scene "water pours from above into a soft bowl" \
  --response /mnt/hdd/gs_dev/genesis-world/test_results/json/mpm_response.txt \
  --output /mnt/hdd/gs_dev/genesis-world/test_results/json/mpm_water.json
```

Then run:

```bash
cd /mnt/hdd/gs_dev/genesis-world
PYTHONPATH=. /mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python examples/tutorials/mpm_json_runner.py examples/tutorials/mpm_scene.example.json
```

Force CPU or viewer:

```bash
PYTHONPATH=. /mnt/hdd/gs_dev/anaconda3/envs/agsim/bin/python examples/tutorials/mpm_json_runner.py -c -nv examples/tutorials/mpm_scene.example.json
```
