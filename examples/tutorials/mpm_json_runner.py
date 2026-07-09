"""Run a Genesis MPM scene from a small JSON DSL.

This intentionally exposes a whitelist of Genesis constructors instead of
evaluating Python. It is meant as the stable target language for an LLM: human
language -> JSON -> this runner -> Genesis simulation.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

import genesis as gs


MORPHS = {
    "plane": gs.morphs.Plane,
    "box": gs.morphs.Box,
    "sphere": gs.morphs.Sphere,
    "cylinder": gs.morphs.Cylinder,
    "mesh": gs.morphs.Mesh,
    "mesh_set": gs.morphs.MeshSet,
    "urdf": gs.morphs.URDF,
    "mjcf": gs.morphs.MJCF,
}

MATERIALS = {
    "rigid": gs.materials.Rigid,
    "tool": gs.materials.Tool,
    "fem.elastic": gs.materials.FEM.Elastic,
    "fem.muscle": gs.materials.FEM.Muscle,
    "pbd.liquid": gs.materials.PBD.Liquid,
    "pbd.particle": gs.materials.PBD.Particle,
    "mpm.elastic": gs.materials.MPM.Elastic,
    "mpm.elastoplastic": gs.materials.MPM.ElastoPlastic,
    "mpm.liquid": gs.materials.MPM.Liquid,
    "mpm.muscle": gs.materials.MPM.Muscle,
    "mpm.sand": gs.materials.MPM.Sand,
    "mpm.snow": gs.materials.MPM.Snow,
    "sph.liquid": gs.materials.SPH.Liquid,
}

SURFACES = {
    "default": gs.surfaces.Default,
    "rough": gs.surfaces.Rough,
    "smooth": gs.surfaces.Smooth,
    "glass": gs.surfaces.Glass,
    "iron": gs.surfaces.Iron,
    "aluminium": gs.surfaces.Aluminium,
    "gold": gs.surfaces.Gold,
    "plastic": gs.surfaces.Plastic,
}
CAMERA_PARAM_KEYS = {
    "model",
    "res",
    "pos",
    "lookat",
    "up",
    "fov",
    "aperture",
    "focus_dist",
    "GUI",
    "spp",
    "denoise",
    "near",
    "far",
    "env_idx",
    "debug",
}
LIGHT_PARAM_KEYS = {"pos", "dir", "color", "intensity", "directional", "castshadow", "cutoff", "attenuation"}

OPTION_CLASSES = {
    "sim_options": gs.options.SimOptions,
    "mpm_options": gs.options.MPMOptions,
    "sph_options": gs.options.SPHOptions,
    "pbd_options": gs.options.PBDOptions,
    "fem_options": gs.options.FEMOptions,
    "rigid_options": gs.options.RigidOptions,
    "viewer_options": gs.options.ViewerOptions,
    "vis_options": gs.options.VisOptions,
}

DEFAULT_OUTPUT_DIR = Path("/mnt/hdd/gs_dev/genesis-world/test_results")
DEFAULT_CAMERA_PARAMS = {
    "res": (960, 640),
    "pos": (3.0, 3.0, 2.0),
    "lookat": (0.0, 0.0, 0.5),
    "fov": 40,
    "GUI": False,
}
BASE_MPM_MATERIAL_PARAMS = {"E", "nu", "rho", "lam", "mu", "sampler", "use_visual_raycasting"}
MPM_MATERIAL_PARAMS = {
    "mpm.elastic": BASE_MPM_MATERIAL_PARAMS | {"model"},
    "mpm.elastoplastic": BASE_MPM_MATERIAL_PARAMS
    | {"yield_lower", "yield_higher", "use_von_mises", "von_mises_yield_stress"},
    "mpm.liquid": BASE_MPM_MATERIAL_PARAMS | {"viscous"},
    "mpm.muscle": BASE_MPM_MATERIAL_PARAMS | {"model", "n_groups"},
    "mpm.sand": BASE_MPM_MATERIAL_PARAMS | {"friction_angle"},
    "mpm.snow": BASE_MPM_MATERIAL_PARAMS
    | {"yield_lower", "yield_higher", "use_von_mises", "von_mises_yield_stress"},
}
ACTION_REQUIRED_FIELDS = {
    "emit": ("emitter", "params"),
    "render": (),
    "mpm_actuation": ("entity", "actuation"),
    "set_position": ("entity", "value"),
    "set_velocity": ("entity",),
    "set_qpos": ("entity", "qpos"),
    "set_dofs_position": ("entity", "position"),
    "set_dofs_kp": ("entity", "kp"),
    "set_dofs_kv": ("entity", "kv"),
    "set_dofs_force_range": ("entity", "lower", "upper"),
    "control_dofs_position": ("entity", "position"),
    "control_dofs_velocity": ("entity", "velocity"),
    "control_dofs_force": ("entity", "force"),
    "ik_control": ("entity", "link", "params"),
    "particle_constraint": ("entity", "rigid_entity", "bbox_min", "bbox_max", "stiffness"),
    "remove_particle_constraints": ("entity",),
}


def _as_array(value: Any) -> np.ndarray:
    return np.array(value, dtype=float)


def _resolve_value(value: Any, step: int) -> Any:
    """Resolve literals and tiny schedule objects used by the JSON DSL."""
    if not isinstance(value, dict) or "type" not in value:
        return value

    schedule_type = value["type"]
    if schedule_type == "constant":
        return value.get("value")

    if schedule_type == "linear":
        start = _as_array(value.get("start", 0.0))
        velocity = _as_array(value.get("velocity", 0.0))
        return (start + velocity * step).tolist()

    if schedule_type == "sine":
        base = _as_array(value.get("base", 0.0))
        amplitude = _as_array(value.get("amplitude", 1.0))
        omega = float(value.get("omega", 1.0))
        phase = float(value.get("phase", 0.0))
        return (base + amplitude * np.sin(omega * step + phase)).tolist()

    if schedule_type == "triangle":
        base = _as_array(value.get("base", 0.0))
        amplitude = _as_array(value.get("amplitude", 1.0))
        period = max(1, int(value.get("period", 100)))
        phase = int(value.get("phase", 0))
        wave = 1.0 - abs(((step + phase) % period) - period / 2.0) / (period / 2.0)
        return (base + amplitude * wave).tolist()

    raise ValueError(f"Unsupported value schedule type: {schedule_type!r}")


def _resolve_tree(value: Any, step: int) -> Any:
    if isinstance(value, list):
        return [_resolve_tree(item, step) for item in value]
    if isinstance(value, dict) and "type" not in value:
        return {key: _resolve_tree(item, step) for key, item in value.items()}
    return _resolve_value(value, step)


def _array_params(params: dict[str, Any], keys: tuple[str, ...], step: int) -> dict[str, Any]:
    resolved = _resolve_tree(params, step)
    for key in keys:
        if key in resolved:
            resolved[key] = _as_array(resolved[key])
    return resolved


def _read_json(path: str | Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Top-level JSON value must be an object.")
    return data


def _validate_action_schema(config: dict[str, Any]) -> None:
    errors = []
    for section in ("post_build",):
        actions = config.get(section, [])
        if not isinstance(actions, list):
            errors.append(f"{section} must be an array.")
            continue
        for i, action in enumerate(actions):
            _validate_one_action(errors, f"{section}[{i}]", action)

    run = config.get("run", {})
    actions = run.get("actions", []) if isinstance(run, dict) else []
    if not isinstance(actions, list):
        errors.append("run.actions must be an array.")
    else:
        for i, action in enumerate(actions):
            _validate_one_action(errors, f"run.actions[{i}]", action)

    if errors:
        raise ValueError("Action validation failed:\n  - " + "\n  - ".join(errors))


def _validate_one_action(errors: list[str], path: str, action: Any) -> None:
    if not isinstance(action, dict):
        errors.append(f"{path} must be an object")
        return
    action_type = action.get("type")
    if action_type not in ACTION_REQUIRED_FIELDS:
        errors.append(f"{path}.type={action_type!r} is unsupported")
        return
    for field in ACTION_REQUIRED_FIELDS[action_type]:
        if field not in action:
            errors.append(f"{path} ({action_type}) is missing required field {field!r}")
    if action_type == "set_velocity" and not any(field in action for field in ("value", "vel", "ang")):
        errors.append(f"{path} (set_velocity) requires either 'value', or 'vel'/'ang'")


def _sanitize_config(config: dict[str, Any]) -> None:
    for owner in list(config.get("entities", [])) + list(config.get("emitters", [])):
        if not isinstance(owner, dict):
            continue
        material = owner.get("material")
        if not isinstance(material, dict):
            continue
        material_type = material.get("type")
        allowed = MPM_MATERIAL_PARAMS.get(material_type)
        if allowed is None:
            continue
        params = material.get("params", {})
        if not isinstance(params, dict):
            continue
        removed = []
        for key in list(params):
            if key not in allowed:
                removed.append(key)
                del params[key]
        if material_type == "mpm.snow" and params.get("use_von_mises") is True:
            params["use_von_mises"] = False
            removed.append("use_von_mises=True")
        if removed and gs.logger is not None:
            gs.logger.warning(
                f"Removed unsupported parameters from {material_type}: {', '.join(removed)}."
            )
    _sanitize_cameras(config)
    _sanitize_lights(config)
    _sanitize_emit_actions(config)


def _sanitize_cameras(config: dict[str, Any]) -> None:
    for camera in config.get("cameras", []):
        if not isinstance(camera, dict):
            continue
        params = camera.setdefault("params", {})
        if not isinstance(params, dict):
            params = {}
            camera["params"] = params
        camera_type = camera.get("type")
        if camera_type and "model" not in params:
            params["model"] = "pinhole" if camera_type == "perspective" else camera_type
        for key in CAMERA_PARAM_KEYS:
            if key in camera and key not in params:
                params[key] = camera[key]


def _sanitize_lights(config: dict[str, Any]) -> None:
    sanitized_lights: list[dict[str, Any]] = []
    for light in config.get("lights", []):
        if not isinstance(light, dict):
            continue
        params = light.setdefault("params", {})
        if not isinstance(params, dict):
            params = {}
            light["params"] = params

        light_type = light.get("type", "light")
        if light_type in {"directional", "directional_light"}:
            light["type"] = "light"
            params.setdefault("directional", True)
            params.setdefault("pos", light.get("pos"))
            params.setdefault("dir", light.get("dir", light.get("direction", [0.0, 0.0, -1.0])))
        elif light_type in {"point", "point_light"}:
            light["type"] = "light"
            params.setdefault("directional", False)
            params.setdefault("pos", light.get("pos", [0.0, 0.0, 2.0]))
            params.setdefault("dir", light.get("dir", light.get("direction", [0.0, 0.0, -1.0])))

        for key in LIGHT_PARAM_KEYS:
            if key in light and key not in params:
                params[key] = light[key]
        if "direction" in light and "dir" not in params:
            params["dir"] = light["direction"]
        if light.get("type") == "mesh_light":
            sanitized_lights.append(light)
    config["lights"] = sanitized_lights


def _sanitize_emit_actions(config: dict[str, Any]) -> None:
    for action in _iter_actions(config):
        if action.get("type") != "emit":
            continue
        params = action.get("params")
        if not isinstance(params, dict):
            continue
        for key in ("start", "stop", "every"):
            if key in params and key not in action:
                action[key] = params.pop(key)
        velocity = params.pop("velocity", None)
        if velocity is not None and "direction" not in params:
            direction, speed = _direction_speed_from_velocity(velocity)
            if direction is not None:
                params["direction"] = direction
                params.setdefault("speed", speed)
        for key in ("rate", "time_variation"):
            params.pop(key, None)
        params.setdefault("droplet_shape", "circle")


def _iter_actions(config: dict[str, Any]) -> list[dict[str, Any]]:
    actions: list[dict[str, Any]] = []
    for action in config.get("post_build", []):
        if isinstance(action, dict):
            actions.append(action)
    run = config.get("run", {})
    if isinstance(run, dict):
        for action in run.get("actions", []):
            if isinstance(action, dict):
                actions.append(action)
    return actions


def _direction_speed_from_velocity(value: Any) -> tuple[list[float] | None, float]:
    try:
        velocity = [float(item) for item in value]
    except (TypeError, ValueError):
        return None, 0.0
    if len(velocity) != 3:
        return None, 0.0
    speed = math.sqrt(sum(item * item for item in velocity))
    if speed <= 0.0:
        return [0.0, 0.0, -1.0], 0.0
    return [item / speed for item in velocity], speed


def _ctor(mapping: dict[str, Any], spec: dict[str, Any], kind: str) -> Any:
    type_name = spec.get("type")
    if type_name not in mapping:
        raise ValueError(f"Unsupported {kind} type: {type_name!r}. Allowed: {sorted(mapping)}")
    params = spec.get("params", {})
    if not isinstance(params, dict):
        raise ValueError(f"{kind}.params must be an object.")
    return mapping[type_name](**params)


def _optional_ctor(mapping: dict[str, Any], spec: dict[str, Any] | None, kind: str) -> Any | None:
    if spec is None:
        return None
    return _ctor(mapping, spec, kind)


def _make_options(config: dict[str, Any]) -> dict[str, Any]:
    kwargs = {}
    for key, cls in OPTION_CLASSES.items():
        if key in config:
            params = config[key] or {}
            if not isinstance(params, dict):
                raise ValueError(f"{key} must be an object.")
            kwargs[key] = cls(**params)
    return kwargs


def _init_genesis(config: dict[str, Any], *, force_cpu: bool) -> None:
    init_cfg = dict(config.get("init", {}))
    if force_cpu:
        init_cfg["backend"] = gs.cpu
    elif init_cfg.get("backend") == "cpu":
        init_cfg["backend"] = gs.cpu
    elif init_cfg.get("backend") == "gpu":
        init_cfg["backend"] = gs.gpu
    elif "backend" in init_cfg:
        raise ValueError("init.backend must be either 'cpu' or 'gpu'.")
    gs.init(**init_cfg)


def _add_entities(scene: gs.Scene, config: dict[str, Any]) -> dict[str, Any]:
    entities = {}
    for entity_spec in config.get("entities", []):
        name = entity_spec.get("name")
        if not name:
            raise ValueError("Every entity must have a non-empty name.")
        morph = _ctor(MORPHS, entity_spec["morph"], "morph")
        material = _optional_ctor(MATERIALS, entity_spec.get("material"), "material")
        surface = _optional_ctor(SURFACES, entity_spec.get("surface"), "surface")
        _sanitize_surface_for_material(name, material, surface)
        entities[name] = scene.add_entity(
            morph=morph,
            material=material,
            surface=surface,
            vis_mode=entity_spec.get("vis_mode"),
            visualize_contact=entity_spec.get("visualize_contact", False),
            name=name,
        )
    return entities


def _sanitize_surface_for_material(name: str, material: Any | None, surface: Any | None) -> None:
    if surface is None or surface.vis_mode is None:
        return

    effective_material = material or gs.materials.Rigid()
    if isinstance(effective_material, (gs.materials.Rigid, gs.materials.Tool, gs.materials.Kinematic)):
        if surface.vis_mode not in ("visual", "collision", "sdf"):
            gs.logger.warning(
                f"Entity '{name}' uses material {effective_material} with unsupported surface.vis_mode="
                f"'{surface.vis_mode}'. Falling back to 'visual'."
            )
            surface.vis_mode = "visual"


def _add_emitters(scene: gs.Scene, config: dict[str, Any]) -> dict[str, Any]:
    emitters = {}
    for emitter_spec in config.get("emitters", []):
        name = emitter_spec.get("name")
        if not name:
            raise ValueError("Every emitter must have a non-empty name.")
        emitters[name] = scene.add_emitter(
            material=_ctor(MATERIALS, emitter_spec["material"], "material"),
            max_particles=emitter_spec.get("max_particles", 20000),
            surface=_optional_ctor(SURFACES, emitter_spec.get("surface"), "surface"),
        )
    return emitters


def _add_cameras(scene: gs.Scene, config: dict[str, Any]) -> dict[str, Any]:
    cameras = {}
    for camera_spec in config.get("cameras", []):
        name = camera_spec.get("name")
        if not name:
            raise ValueError("Every camera must have a non-empty name.")
        params = dict(camera_spec.get("params", {}))
        cameras[name] = scene.add_camera(**params)
    return cameras


def _ensure_output_cameras(scene: gs.Scene, config: dict[str, Any], cameras: dict[str, Any]) -> dict[str, Any]:
    output_cfg = config.get("output", {})
    if output_cfg is False:
        return cameras
    if cameras:
        return cameras

    camera_params = dict(DEFAULT_CAMERA_PARAMS)
    camera_params.update(output_cfg.get("camera", {}))
    cameras["output_cam"] = scene.add_camera(**camera_params)
    return cameras


def _add_lights(scene: gs.Scene, config: dict[str, Any]) -> None:
    for light_spec in config.get("lights", []):
        light_type = light_spec.get("type", "light")
        params = dict(light_spec.get("params", {}))
        if light_type == "light":
            scene.add_light(**params)
        elif light_type == "mesh_light":
            morph = _ctor(MORPHS, light_spec["morph"], "morph")
            scene.add_mesh_light(morph=morph, **params)
        else:
            raise ValueError("light.type must be either 'light' or 'mesh_light'.")


def _entity(entities: dict[str, Any], name: str) -> Any:
    if name not in entities:
        raise ValueError(f"Unknown entity {name!r}. Known entities: {sorted(entities)}")
    return entities[name]


def _dofs_idx(entity: Any, action: dict[str, Any]) -> Any:
    if "dofs_idx_local" in action:
        return action["dofs_idx_local"]
    if "joint_names" in action:
        return [entity.get_joint(name).dofs_idx_local[0] for name in action["joint_names"]]
    return None


def _link_idx(entity: Any, action: dict[str, Any]) -> int:
    if "link_idx" in action:
        return int(action["link_idx"])
    if "link_name" in action:
        return int(entity.get_link(action["link_name"]).idx)
    return int(entity.links[0].idx)


def _slice_value(value: Any, action: dict[str, Any]) -> Any:
    if "value_slice" not in action:
        return value
    start, stop = action["value_slice"]
    return value[start:stop]


def _run_action(
    step: int,
    action: dict[str, Any],
    emitters: dict[str, Any],
    entities: dict[str, Any],
    cameras: dict[str, Any],
) -> None:
    action_type = action.get("type")

    if action_type == "emit":
        emitter = emitters[action["emitter"]]
        params = _array_params(dict(action.get("params", {})), ("pos", "direction"), step)
        emitter.emit(**params)
        return

    if action_type == "render":
        camera_names = action.get("cameras") or list(cameras.keys())
        for name in camera_names:
            cameras[name].render()
        return

    entity = _entity(entities, action["entity"]) if "entity" in action else None

    if action_type == "mpm_actuation":
        entity.set_actuation(_resolve_tree(action["actuation"], step), envs_idx=action.get("envs_idx"))
    elif action_type == "set_position":
        value = _resolve_tree(action["value"], step)
        if action.get("envs_idx") is None:
            entity.set_position(value)
        else:
            entity.set_position(value, envs_idx=action.get("envs_idx"))
    elif action_type == "set_velocity":
        if "vel" in action or "ang" in action:
            kwargs = _array_params(
                {"vel": action.get("vel"), "ang": action.get("ang")},
                ("vel", "ang"),
                step,
            )
            kwargs = {key: value for key, value in kwargs.items() if value is not None}
            entity.set_velocity(**kwargs)
        else:
            value = _resolve_tree(action["value"], step)
            if action.get("envs_idx") is None:
                entity.set_velocity(value)
            else:
                entity.set_velocity(value, envs_idx=action.get("envs_idx"))
    elif action_type == "set_qpos":
        entity.set_qpos(
            _resolve_tree(action["qpos"], step),
            qs_idx_local=action.get("qs_idx_local"),
            envs_idx=action.get("envs_idx"),
            zero_velocity=action.get("zero_velocity", True),
            skip_forward=action.get("skip_forward", False),
        )
    elif action_type == "set_dofs_position":
        entity.set_dofs_position(
            _resolve_tree(action["position"], step),
            _dofs_idx(entity, action),
            envs_idx=action.get("envs_idx"),
            zero_velocity=action.get("zero_velocity", True),
        )
    elif action_type == "set_dofs_kp":
        entity.set_dofs_kp(_resolve_tree(action["kp"], step), _dofs_idx(entity, action), envs_idx=action.get("envs_idx"))
    elif action_type == "set_dofs_kv":
        entity.set_dofs_kv(_resolve_tree(action["kv"], step), _dofs_idx(entity, action), envs_idx=action.get("envs_idx"))
    elif action_type == "set_dofs_force_range":
        entity.set_dofs_force_range(
            _resolve_tree(action["lower"], step),
            _resolve_tree(action["upper"], step),
            _dofs_idx(entity, action),
            envs_idx=action.get("envs_idx"),
        )
    elif action_type == "control_dofs_position":
        entity.control_dofs_position(
            _resolve_tree(action["position"], step),
            _dofs_idx(entity, action),
            envs_idx=action.get("envs_idx"),
        )
    elif action_type == "control_dofs_velocity":
        entity.control_dofs_velocity(
            _resolve_tree(action["velocity"], step),
            _dofs_idx(entity, action),
            envs_idx=action.get("envs_idx"),
        )
    elif action_type == "control_dofs_force":
        entity.control_dofs_force(
            _resolve_tree(action["force"], step),
            _dofs_idx(entity, action),
            envs_idx=action.get("envs_idx"),
        )
    elif action_type == "ik_control":
        link = entity.get_link(action["link"])
        ik_params = _array_params(dict(action.get("params", {})), ("pos", "quat", "local_point", "init_qpos"), step)
        qpos = entity.inverse_kinematics(link=link, **ik_params)
        entity.control_dofs_position(_slice_value(qpos, action), _dofs_idx(entity, action), envs_idx=action.get("envs_idx"))
    elif action_type == "particle_constraint":
        rigid = _entity(entities, action["rigid_entity"])
        mask = entity.get_particles_in_bbox(action["bbox_min"], action["bbox_max"])
        entity.set_particle_constraints(mask, _link_idx(rigid, action), stiffness=action["stiffness"])
    elif action_type == "remove_particle_constraints":
        entity.remove_particle_constraints()
    elif action_type == "reset":
        raise ValueError("The 'reset' action is only supported at run_config level.")
    else:
        raise ValueError(f"Unsupported action type: {action_type!r}")


def _run_actions(
    step: int,
    actions: list[dict[str, Any]],
    emitters: dict[str, Any],
    entities: dict[str, Any],
    cameras: dict[str, Any],
) -> None:
    for action in actions:
        every = action.get("every", 1)
        start = action.get("start", 0)
        stop = action.get("stop")
        if step < start or (stop is not None and step >= stop) or (step - start) % every != 0:
            continue
        _run_action(step, action, emitters, entities, cameras)


def _to_numpy_image(rgb: Any) -> np.ndarray:
    if isinstance(rgb, tuple):
        rgb = rgb[0]
    if hasattr(rgb, "detach"):
        rgb = rgb.detach()
    if hasattr(rgb, "cpu"):
        rgb = rgb.cpu().numpy()
    rgb = np.asarray(rgb)
    if rgb.ndim == 4:
        rgb = rgb[0]
    if np.issubdtype(rgb.dtype, np.floating):
        rgb = np.clip(rgb, 0.0, 1.0)
        rgb = (rgb * 255).astype(np.uint8)
    else:
        rgb = rgb.astype(np.uint8, copy=False)
    return rgb


def _prepare_output(config: dict[str, Any]) -> dict[str, Any]:
    output_cfg = config.get("output", {})
    if output_cfg is False:
        return {"enabled": False}
    if not isinstance(output_cfg, dict):
        raise ValueError("output must be an object or false.")

    out_dir = Path(output_cfg.get("dir", DEFAULT_OUTPUT_DIR))
    out_dir.mkdir(parents=True, exist_ok=True)
    name = output_cfg.get("name") or f"mpm_scene_{time.strftime('%Y%m%d_%H%M%S')}"
    video = output_cfg.get("video", str(out_dir / f"{name}.mp4"))
    final_rgb = output_cfg.get("final_rgb", str(out_dir / f"{name}_final.png"))
    config_json = output_cfg.get("config_json", str(out_dir / f"{name}.json"))
    return {
        "enabled": output_cfg.get("enabled", True),
        "dir": out_dir,
        "name": name,
        "video": video,
        "final_rgb": final_rgb,
        "config_json": config_json,
        "fps": int(output_cfg.get("fps", 60)),
        "render_every": int(output_cfg.get("render_every", config.get("run", {}).get("render_every", 1))),
        "cameras": output_cfg.get("cameras"),
        "record_video": output_cfg.get("record_video", True),
        "save_final_rgb": output_cfg.get("save_final_rgb", True),
        "save_config": output_cfg.get("save_config", True),
    }


def _selected_cameras(cameras: dict[str, Any], output_cfg: dict[str, Any]) -> dict[str, Any]:
    names = output_cfg.get("cameras")
    if names is None:
        return cameras
    return {name: cameras[name] for name in names}


def run_config(config: dict[str, Any], *, force_cpu: bool = False, show_viewer: bool | None = None) -> None:
    from mpm_json_parser import parse_config

    config = parse_config(config)
    _sanitize_config(config)
    _validate_action_schema(config)
    _init_genesis(config, force_cpu=force_cpu)

    scene_cfg = dict(config.get("scene", {}))
    scene_kwargs = _make_options(scene_cfg)
    if show_viewer is not None:
        scene_kwargs["show_viewer"] = show_viewer
    elif "show_viewer" in scene_cfg:
        scene_kwargs["show_viewer"] = scene_cfg["show_viewer"]

    scene = gs.Scene(**scene_kwargs)
    entities = _add_entities(scene, config)
    emitters = _add_emitters(scene, config)
    cameras = _add_cameras(scene, config)
    cameras = _ensure_output_cameras(scene, config, cameras)
    _add_lights(scene, config)

    build_cfg = dict(config.get("build", {}))
    scene.build(**build_cfg)
    _run_actions(0, list(config.get("post_build", [])), emitters, entities, cameras)

    output_cfg = _prepare_output(config)
    output_cameras = _selected_cameras(cameras, output_cfg) if output_cfg["enabled"] else {}
    if output_cfg["enabled"] and output_cfg["save_config"]:
        Path(output_cfg["config_json"]).parent.mkdir(parents=True, exist_ok=True)
        Path(output_cfg["config_json"]).write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved config JSON: {output_cfg['config_json']}")
    if output_cfg["enabled"] and output_cfg["record_video"]:
        for camera in output_cameras.values():
            camera.start_recording()

    run_cfg = config.get("run", {})
    horizon = int(run_cfg.get("horizon", 1000))
    actions = list(run_cfg.get("actions", []))
    render_every = run_cfg.get("render_every") or (output_cfg.get("render_every") if output_cfg["enabled"] else None)
    final_rgb = None

    for step in range(horizon):
        _run_actions(step, actions, emitters, entities, cameras)
        scene.step()
        if render_every and step % int(render_every) == 0:
            render_cameras = output_cameras if output_cfg["enabled"] else cameras
            for camera in render_cameras.values():
                final_rgb = camera.render()[0]

    if output_cfg["enabled"]:
        if final_rgb is None and output_cameras:
            final_rgb = next(iter(output_cameras.values())).render()[0]
        if output_cfg["record_video"]:
            for i, camera in enumerate(output_cameras.values()):
                video_path = output_cfg["video"]
                if len(output_cameras) > 1:
                    stem = Path(video_path).with_suffix("")
                    suffix = Path(video_path).suffix or ".mp4"
                    video_path = f"{stem}_cam{i}{suffix}"
                camera.stop_recording(save_to_filename=video_path, fps=output_cfg["fps"])
                print(f"Saved video: {video_path}")
        if output_cfg["save_final_rgb"] and final_rgb is not None:
            Image.fromarray(_to_numpy_image(final_rgb)).save(output_cfg["final_rgb"])
            print(f"Saved final RGB: {output_cfg['final_rgb']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("config", help="Path to an MPM scene JSON file.")
    parser.add_argument("-c", "--cpu", action="store_true", help="Force Genesis CPU backend.")
    parser.add_argument("-v", "--vis", action="store_true", default=None, help="Force viewer on.")
    parser.add_argument("-nv", "--no-vis", action="store_false", dest="vis", help="Force viewer off.")
    args = parser.parse_args()

    run_config(_read_json(args.config), force_cpu=args.cpu, show_viewer=args.vis)


if __name__ == "__main__":
    main()
