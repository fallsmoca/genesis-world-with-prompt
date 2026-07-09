"""Parser and validator for the Genesis MPM JSON DSL.

This module is the formal boundary between an LLM and the executable runner:

natural language -> LLM raw JSON -> this parser -> normalized JSON AST
-> mpm_json_runner.py -> Genesis.

Keep this module free of Genesis imports so it can reject unsafe or unstable
configs before any simulator state is initialized.
"""

from __future__ import annotations

import json
import math
from copy import deepcopy
from typing import Any


MORPHS = {"plane", "box", "sphere", "cylinder", "mesh", "mesh_set", "urdf", "mjcf"}
MATERIALS = {
    "rigid",
    "tool",
    "fem.elastic",
    "fem.muscle",
    "pbd.liquid",
    "pbd.particle",
    "mpm.elastic",
    "mpm.elastoplastic",
    "mpm.liquid",
    "mpm.muscle",
    "mpm.sand",
    "mpm.snow",
    "sph.liquid",
}
SURFACES = {"default", "rough", "smooth", "glass", "iron", "aluminium", "gold", "plastic"}
SURFACE_ALIASES = {
    "wood": "rough",
    "wooden": "rough",
    "rubber": "rough",
    "rubbery": "rough",
    "matte": "rough",
    "metal": "iron",
    "steel": "iron",
    "silver": "aluminium",
    "aluminum": "aluminium",
    "water": "smooth",
    "liquid": "smooth",
    "fluid": "smooth",
    "mpm.liquid": "smooth",
    "sph.liquid": "smooth",
    "pbd.liquid": "smooth",
}
OPTION_KEYS = {
    "sim_options",
    "mpm_options",
    "sph_options",
    "pbd_options",
    "fem_options",
    "rigid_options",
    "viewer_options",
    "vis_options",
    "show_viewer",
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
ACTION_TYPES = {
    "emit",
    "render",
    "mpm_actuation",
    "set_position",
    "set_velocity",
    "set_qpos",
    "set_dofs_position",
    "set_dofs_kp",
    "set_dofs_kv",
    "set_dofs_force_range",
    "control_dofs_position",
    "control_dofs_velocity",
    "control_dofs_force",
    "ik_control",
    "particle_constraint",
    "remove_particle_constraints",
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

MPM_MATERIALS = {material for material in MATERIALS if material.startswith("mpm.")}
BASE_MPM_MATERIAL_PARAMS = {"E", "nu", "rho", "lam", "mu", "sampler", "use_visual_raycasting"}
MPM_MATERIAL_PARAMS = {
    "mpm.elastic": BASE_MPM_MATERIAL_PARAMS | {"model"},
    "mpm.elastoplastic": BASE_MPM_MATERIAL_PARAMS
    | {"yield_lower", "yield_higher", "use_von_mises", "von_mises_yield_stress"},
    "mpm.liquid": BASE_MPM_MATERIAL_PARAMS | {"viscous"},
    "mpm.muscle": BASE_MPM_MATERIAL_PARAMS | {"model", "n_groups"},
    "mpm.sand": BASE_MPM_MATERIAL_PARAMS | {"friction_angle"},
    "mpm.snow": BASE_MPM_MATERIAL_PARAMS | {"yield_lower", "yield_higher", "use_von_mises", "von_mises_yield_stress"},
}
TOP_LEVEL_KEYS = {
    "init",
    "scene",
    "entities",
    "emitters",
    "cameras",
    "lights",
    "build",
    "post_build",
    "run",
    "output",
    "metadata",
}


class DSLParseError(ValueError):
    """Raised when LLM output cannot be parsed into the safe JSON DSL."""


def strip_markdown_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines:
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def parse_json_response(raw: str) -> dict[str, Any]:
    try:
        data = json.loads(strip_markdown_fence(raw))
    except json.JSONDecodeError as exc:
        raise DSLParseError(f"LLM response is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise DSLParseError("LLM response must be one JSON object.")
    return data


def parse_llm_response(raw: str) -> dict[str, Any]:
    """Parse raw LLM text, normalize it, and reject invalid DSL configs."""
    return parse_config(parse_json_response(raw))


def parse_config(config: dict[str, Any]) -> dict[str, Any]:
    """Return a normalized JSON AST or raise DSLParseError."""
    if not isinstance(config, dict):
        raise DSLParseError("Config must be a JSON object.")
    normalized = sanitize_config(deepcopy(config))
    errors = validate_config(normalized)
    if errors:
        raise DSLParseError("Validation failed:\n  - " + "\n  - ".join(errors))
    return normalized


def sanitize_config(config: dict[str, Any]) -> dict[str, Any]:
    """Normalize common LLM mistakes without changing scene semantics."""
    _ensure_top_level_defaults(config)
    _sanitize_scene_defaults(config)
    _sanitize_entity_placement(config)
    _sanitize_support_placement(config)
    _sanitize_material_params(config)
    _sanitize_surfaces(config)
    _sanitize_cameras(config)
    _sanitize_lights(config)
    _sanitize_render_cameras(config)
    _sanitize_emit_actions(config)
    return config


def validate_config(config: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    for key in config:
        if key not in TOP_LEVEL_KEYS:
            errors.append(f"top-level key {key!r} is unsupported")

    if not isinstance(config.get("init", {}), dict):
        errors.append("init must be an object")

    scene = config.get("scene", {})
    if not isinstance(scene, dict):
        errors.append("scene must be an object")
    else:
        for key, value in scene.items():
            if key not in OPTION_KEYS:
                errors.append(f"scene.{key} is unsupported")
            elif key != "show_viewer" and not isinstance(value, dict):
                errors.append(f"scene.{key} must be an object")

    entities = config.get("entities", [])
    entity_names: set[str] = set()
    if not isinstance(entities, list) or not entities:
        errors.append("entities must be a non-empty array")
    else:
        for i, entity in enumerate(entities):
            path = f"entities[{i}]"
            if not isinstance(entity, dict):
                errors.append(f"{path} must be an object")
                continue
            name = entity.get("name")
            if not isinstance(name, str) or not name:
                errors.append(f"{path}.name must be a non-empty string")
            elif name in entity_names:
                errors.append(f"{path}.name duplicates {name!r}")
            else:
                entity_names.add(name)
            _check_ctor_spec(errors, f"{path}.morph", entity.get("morph"), MORPHS)
            if "material" in entity:
                _check_ctor_spec(errors, f"{path}.material", entity["material"], MATERIALS)
            if "surface" in entity:
                _check_ctor_spec(errors, f"{path}.surface", entity["surface"], SURFACES)
                _check_surface_material_pair(errors, path, entity)

    emitter_names: set[str] = set()
    for i, emitter in enumerate(config.get("emitters", [])):
        path = f"emitters[{i}]"
        if not isinstance(emitter, dict):
            errors.append(f"{path} must be an object")
            continue
        name = emitter.get("name")
        if not isinstance(name, str) or not name:
            errors.append(f"{path}.name must be a non-empty string")
        elif name in emitter_names:
            errors.append(f"{path}.name duplicates {name!r}")
        else:
            emitter_names.add(name)
        _check_ctor_spec(errors, f"{path}.material", emitter.get("material"), MATERIALS)
        if "surface" in emitter:
            _check_ctor_spec(errors, f"{path}.surface", emitter["surface"], SURFACES)

    camera_names: set[str] = set()
    for i, camera in enumerate(config.get("cameras", [])):
        path = f"cameras[{i}]"
        if not isinstance(camera, dict):
            errors.append(f"{path} must be an object")
            continue
        name = camera.get("name")
        if not isinstance(name, str) or not name:
            errors.append(f"{path}.name must be a non-empty string")
        elif name in camera_names:
            errors.append(f"{path}.name duplicates {name!r}")
        else:
            camera_names.add(name)
    if config.get("output", {}) is not False:
        camera_names.add("output_cam")

    for section in ("post_build",):
        actions = config.get(section, [])
        if not isinstance(actions, list):
            errors.append(f"{section} must be an array")
            continue
        for i, action in enumerate(actions):
            if not isinstance(action, dict):
                errors.append(f"{section}[{i}] must be an object")
            else:
                _check_action(errors, f"{section}[{i}]", action, entity_names, emitter_names, camera_names)

    run = config.get("run", {})
    if not isinstance(run, dict):
        errors.append("run must be an object")
    else:
        actions = run.get("actions", [])
        if not isinstance(actions, list):
            errors.append("run.actions must be an array")
        else:
            for i, action in enumerate(actions):
                if not isinstance(action, dict):
                    errors.append(f"run.actions[{i}] must be an object")
                else:
                    _check_action(errors, f"run.actions[{i}]", action, entity_names, emitter_names, camera_names)

    _check_numeric_policy(errors, config)
    _check_mpm_time_step(errors, config)
    _check_mpm_boundaries(errors, config)
    return errors


def _ensure_top_level_defaults(config: dict[str, Any]) -> None:
    config.setdefault("init", {})
    config.setdefault("scene", {})
    config.setdefault("entities", [])
    config.setdefault("emitters", [])
    config.setdefault("cameras", [])
    config.setdefault("lights", [])
    config.setdefault("build", {})
    config.setdefault("post_build", [])
    config.setdefault("run", {"horizon": 300, "actions": []})
    config.setdefault("output", {})


def _sanitize_scene_defaults(config: dict[str, Any]) -> None:
    scene = config.get("scene")
    if not isinstance(scene, dict):
        return
    if any(
        isinstance(entity, dict) and entity.get("material", {}).get("type") in MPM_MATERIALS
        for entity in config.get("entities", [])
    ) or any(
        isinstance(emitter, dict) and emitter.get("material", {}).get("type") in MPM_MATERIALS
        for emitter in config.get("emitters", [])
    ):
        sim_options = scene.setdefault("sim_options", {})
        if isinstance(sim_options, dict):
            sim_options.setdefault("dt", 0.004)
            sim_options.setdefault("substeps", 16)
            sim_options.setdefault("gravity", [0.0, 0.0, -9.81])
        mpm_options = scene.setdefault("mpm_options", {})
        if isinstance(mpm_options, dict):
            mpm_options.setdefault("lower_bound", [-2.0, -2.0, -0.2])
            mpm_options.setdefault("upper_bound", [2.0, 2.0, 3.0])
            mpm_options.setdefault("grid_density", 64)


def _sanitize_entity_placement(config: dict[str, Any]) -> None:
    for entity in config.get("entities", []):
        if not isinstance(entity, dict):
            continue
        morph = entity.get("morph")
        if not isinstance(morph, dict):
            continue
        params = morph.setdefault("params", {})
        if not isinstance(params, dict):
            params = {}
            morph["params"] = params

        placement = entity.get("placement", {})
        if not isinstance(placement, dict):
            placement = {}

        fixed = entity.get("fixed", placement.get("fixed"))
        material_type = entity.get("material", {}).get("type", "rigid")
        if isinstance(fixed, bool) and material_type in {"rigid", "tool"}:
            params["fixed"] = fixed

        center_z = entity.get("center_z", placement.get("center_z"))
        if center_z is not None:
            _set_center_z(morph, params, _float_value(center_z, 0.0))

        top_z = entity.get("top_z", placement.get("top_z"))
        if top_z is not None:
            _place_top_at_z(morph, params, _float_value(top_z, 0.0))

        ground_z = entity.get("ground_z", placement.get("ground_z"))
        if ground_z is not None:
            _place_on_ground_z(morph, params, _float_value(ground_z, 0.0))


def _sanitize_support_placement(config: dict[str, Any]) -> None:
    entities = [entity for entity in config.get("entities", []) if isinstance(entity, dict)]
    by_name = {entity.get("name"): entity for entity in entities if isinstance(entity.get("name"), str)}

    for entity in entities:
        support = entity.get("support", entity.get("on", entity.get("support_entity")))
        if support is None:
            continue
        if isinstance(support, str):
            support_spec = {"entity": support}
        elif isinstance(support, dict):
            support_spec = support
        else:
            continue

        support_name = support_spec.get("entity")
        support_entity = by_name.get(support_name)
        if not isinstance(support_entity, dict):
            continue
        support_aabb = _entity_aabb(support_entity)
        child_aabb = _entity_aabb(entity)
        morph = entity.get("morph")
        if support_aabb is None or child_aabb is None or not isinstance(morph, dict):
            continue

        params = morph.setdefault("params", {})
        if not isinstance(params, dict):
            params = {}
            morph["params"] = params

        clearance = _float_value(support_spec.get("clearance"), 0.01)
        _place_on_ground_z(morph, params, support_aabb[1][2] + clearance)
        child_aabb = _entity_aabb(entity)
        if child_aabb is None:
            continue

        edge = support_spec.get("edge")
        overhang = _float_value(support_spec.get("overhang"), 0.03)
        if edge in {"x+", "+x", "right"}:
            _set_center_component(params, 0, support_aabb[1][0] - _half_extent(child_aabb, 0) + overhang)
        elif edge in {"x-", "-x", "left"}:
            _set_center_component(params, 0, support_aabb[0][0] + _half_extent(child_aabb, 0) - overhang)
        elif edge in {"y+", "+y", "back"}:
            _set_center_component(params, 1, support_aabb[1][1] - _half_extent(child_aabb, 1) + overhang)
        elif edge in {"y-", "-y", "front"}:
            _set_center_component(params, 1, support_aabb[0][1] + _half_extent(child_aabb, 1) - overhang)


def _set_center_z(morph: dict[str, Any], params: dict[str, Any], center_z: float) -> None:
    pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
    pos[2] = center_z
    params["pos"] = pos
    if morph.get("type") == "box" and "lower" in params and "upper" in params:
        lower = _vec3(params.get("lower"))
        upper = _vec3(params.get("upper"))
        if lower is not None and upper is not None:
            height = upper[2] - lower[2]
            lower[2] = center_z - height / 2.0
            upper[2] = center_z + height / 2.0
            params["lower"] = lower
            params["upper"] = upper


def _place_top_at_z(morph: dict[str, Any], params: dict[str, Any], top_z: float) -> None:
    morph_type = morph.get("type")
    if morph_type == "box":
        lower = _vec3(params.get("lower"))
        upper = _vec3(params.get("upper"))
        if lower is not None and upper is not None:
            height = upper[2] - lower[2]
            upper[2] = top_z
            lower[2] = top_z - height
            params["lower"] = lower
            params["upper"] = upper
            params["pos"] = [(lower[i] + upper[i]) / 2.0 for i in range(3)]
            params["size"] = [upper[i] - lower[i] for i in range(3)]
            return
        size = _vec3(params.get("size"))
        if size is not None:
            pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
            pos[2] = top_z - size[2] / 2.0
            params["pos"] = pos
            return

    if morph_type == "cylinder":
        height = _float_value(params.get("height"), 1.0)
        pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
        pos[2] = top_z - height / 2.0
        params["pos"] = pos
        return

    if morph_type == "sphere":
        radius = _float_value(params.get("radius"), 0.5)
        pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
        pos[2] = top_z - radius
        params["pos"] = pos


def _place_on_ground_z(morph: dict[str, Any], params: dict[str, Any], ground_z: float) -> None:
    morph_type = morph.get("type")
    if morph_type == "box":
        lower = _vec3(params.get("lower"))
        upper = _vec3(params.get("upper"))
        if lower is not None and upper is not None:
            height = upper[2] - lower[2]
            lower[2] = ground_z
            upper[2] = ground_z + height
            params["lower"] = lower
            params["upper"] = upper
            params["pos"] = [(lower[i] + upper[i]) / 2.0 for i in range(3)]
            params["size"] = [upper[i] - lower[i] for i in range(3)]
            return
        size = _vec3(params.get("size"))
        if size is not None:
            pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
            pos[2] = ground_z + size[2] / 2.0
            params["pos"] = pos
            return

    if morph_type == "cylinder":
        height = _float_value(params.get("height"), 1.0)
        pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
        pos[2] = ground_z + height / 2.0
        params["pos"] = pos
        return

    if morph_type == "sphere":
        radius = _float_value(params.get("radius"), 0.5)
        pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
        pos[2] = ground_z + radius
        params["pos"] = pos
        return

    if morph_type == "plane":
        pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
        pos[2] = ground_z
        params["pos"] = pos


def _half_extent(aabb: tuple[list[float], list[float]], axis: int) -> float:
    return (aabb[1][axis] - aabb[0][axis]) / 2.0


def _set_center_component(params: dict[str, Any], axis: int, value: float) -> None:
    if "lower" in params and "upper" in params:
        lower = _vec3(params.get("lower"))
        upper = _vec3(params.get("upper"))
        if lower is not None and upper is not None:
            half = (upper[axis] - lower[axis]) / 2.0
            lower[axis] = value - half
            upper[axis] = value + half
            params["lower"] = lower
            params["upper"] = upper
            params["pos"] = [(lower[i] + upper[i]) / 2.0 for i in range(3)]
            params["size"] = [upper[i] - lower[i] for i in range(3)]
            return
    pos = _vec3(params.get("pos")) or [0.0, 0.0, 0.0]
    pos[axis] = value
    params["pos"] = pos


def _check_ctor_spec(errors: list[str], path: str, spec: Any, allowed: set[str]) -> None:
    if not isinstance(spec, dict):
        errors.append(f"{path} must be an object")
        return
    type_name = spec.get("type")
    if type_name not in allowed:
        errors.append(f"{path}.type={type_name!r} is unsupported. Allowed: {sorted(allowed)}")
    if "params" in spec and not isinstance(spec["params"], dict):
        errors.append(f"{path}.params must be an object")


def _sanitize_material_params(config: dict[str, Any]) -> None:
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
        for key in list(params):
            if key not in allowed:
                del params[key]
        if material_type == "mpm.snow" and params.get("use_von_mises") is True:
            params["use_von_mises"] = False


def _sanitize_surfaces(config: dict[str, Any]) -> None:
    for owner in list(config.get("entities", [])) + list(config.get("emitters", [])):
        if not isinstance(owner, dict):
            continue
        surface = owner.get("surface")
        if not isinstance(surface, dict):
            continue
        surface_type = surface.get("type")
        if isinstance(surface_type, str):
            surface["type"] = SURFACE_ALIASES.get(surface_type.lower(), surface_type)

    for entity in config.get("entities", []):
        if not isinstance(entity, dict):
            continue
        material_type = entity.get("material", {}).get("type", "rigid")
        surface = entity.get("surface")
        if not isinstance(surface, dict):
            continue
        params = surface.get("params")
        if not isinstance(params, dict):
            continue
        if material_type in {"rigid", "tool"} and params.get("vis_mode") not in {None, "visual", "collision", "sdf"}:
            params["vis_mode"] = "visual"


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


def _sanitize_render_cameras(config: dict[str, Any]) -> None:
    explicit_camera_names = {
        camera.get("name")
        for camera in config.get("cameras", [])
        if isinstance(camera, dict) and isinstance(camera.get("name"), str)
    }
    output_enabled = config.get("output", {}) is not False
    camera_aliases = {"main", "default", "camera", "output", "output_cam"}

    for action in _iter_actions(config):
        if action.get("type") != "render":
            continue
        cameras = action.get("cameras")
        if not isinstance(cameras, list) or not cameras:
            continue
        unknown = {camera for camera in cameras if camera not in explicit_camera_names}
        if not unknown:
            continue
        if explicit_camera_names:
            if len(explicit_camera_names) == 1 and unknown <= camera_aliases:
                action["cameras"] = [next(iter(explicit_camera_names))]
            continue
        if output_enabled and unknown <= camera_aliases:
            action["cameras"] = ["output_cam"]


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
    velocity = _vec3(value)
    if velocity is None:
        return None, 0.0
    speed = math.sqrt(sum(item * item for item in velocity))
    if speed <= 0.0:
        return [0.0, 0.0, -1.0], 0.0
    return [item / speed for item in velocity], speed


def _check_action(
    errors: list[str],
    path: str,
    action: dict[str, Any],
    entity_names: set[str],
    emitter_names: set[str],
    camera_names: set[str],
) -> None:
    action_type = action.get("type")
    if action_type not in ACTION_TYPES:
        errors.append(f"{path}.type={action_type!r} is unsupported")
        return

    for field in ACTION_REQUIRED_FIELDS[action_type]:
        if field not in action:
            errors.append(f"{path} ({action_type}) is missing required field {field!r}")

    if action_type == "set_velocity" and not any(field in action for field in ("value", "vel", "ang")):
        errors.append(f"{path} (set_velocity) requires either 'value', or 'vel'/'ang'")

    entity = action.get("entity")
    if entity is not None and entity not in entity_names:
        errors.append(f"{path}.entity={entity!r} does not match any entity name")

    rigid_entity = action.get("rigid_entity")
    if rigid_entity is not None and rigid_entity not in entity_names:
        errors.append(f"{path}.rigid_entity={rigid_entity!r} does not match any entity name")

    emitter = action.get("emitter")
    if emitter is not None and emitter not in emitter_names:
        errors.append(f"{path}.emitter={emitter!r} does not match any emitter name")

    camera_list = action.get("cameras")
    if camera_list is not None:
        if not isinstance(camera_list, list):
            errors.append(f"{path}.cameras must be an array of camera names")
        else:
            for camera in camera_list:
                if camera not in camera_names:
                    errors.append(f"{path}.cameras contains unknown camera {camera!r}")


def _check_surface_material_pair(errors: list[str], path: str, entity: dict[str, Any]) -> None:
    material_type = entity.get("material", {}).get("type", "rigid")
    surface_params = entity.get("surface", {}).get("params", {})
    if not isinstance(surface_params, dict):
        return
    vis_mode = surface_params.get("vis_mode")
    if material_type in {"rigid", "tool"} and vis_mode not in {None, "visual", "collision", "sdf"}:
        errors.append(
            f"{path}: material {material_type!r} does not support surface.params.vis_mode={vis_mode!r}; "
            "use 'visual', 'collision', or 'sdf'."
        )


def _check_numeric_policy(errors: list[str], config: dict[str, Any]) -> None:
    _walk_numbers(errors, "", config)

    run = config.get("run", {})
    if isinstance(run, dict):
        horizon = _int_value(run.get("horizon"), 0)
        render_every = _int_value(run.get("render_every"), 0)
        if horizon and not 1 <= horizon <= 1200:
            errors.append("run.horizon must be in [1, 1200] for this parser-controlled demo DSL")
        if render_every and not 1 <= render_every <= 200:
            errors.append("run.render_every must be in [1, 200]")

    output = config.get("output", {})
    if isinstance(output, dict):
        fps = _float_value(output.get("fps"), 0.0)
        render_every = _int_value(output.get("render_every"), 0)
        if fps and not 1 <= fps <= 60:
            errors.append("output.fps must be in [1, 60]")
        if render_every and not 1 <= render_every <= 200:
            errors.append("output.render_every must be in [1, 200]")

    _check_mpm_material_ranges(errors, config)


def _walk_numbers(errors: list[str], path: str, value: Any) -> None:
    if isinstance(value, bool):
        return
    if isinstance(value, (int, float)):
        if not math.isfinite(float(value)):
            errors.append(f"{path or 'config'} contains non-finite number {value!r}")
        return
    if isinstance(value, list):
        for i, item in enumerate(value):
            _walk_numbers(errors, f"{path}[{i}]" if path else f"[{i}]", item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _walk_numbers(errors, f"{path}.{key}" if path else str(key), item)


def _check_mpm_material_ranges(errors: list[str], config: dict[str, Any]) -> None:
    for section, owners in (("entities", config.get("entities", [])), ("emitters", config.get("emitters", []))):
        if not isinstance(owners, list):
            continue
        for i, owner in enumerate(owners):
            if not isinstance(owner, dict):
                continue
            material = owner.get("material")
            if not isinstance(material, dict):
                continue
            material_type = material.get("type")
            if material_type not in MPM_MATERIALS:
                continue
            params = material.get("params", {})
            if not isinstance(params, dict):
                continue
            prefix = f"{section}[{i}].material.params"
            _range(errors, f"{prefix}.E", params.get("E"), 1e3, 1e7)
            _range(errors, f"{prefix}.rho", params.get("rho"), 50, 3000)
            _range(errors, f"{prefix}.nu", params.get("nu"), -0.999, 0.499)
            if material_type == "mpm.sand":
                _range(errors, f"{prefix}.friction_angle", params.get("friction_angle"), 20, 60)
            if material_type == "mpm.muscle":
                _range(errors, f"{prefix}.n_groups", params.get("n_groups"), 1, 16)
            if material_type in {"mpm.elastoplastic", "mpm.snow"}:
                _range(errors, f"{prefix}.yield_lower", params.get("yield_lower"), 0, 0.1)
                _range(errors, f"{prefix}.yield_higher", params.get("yield_higher"), 0, 0.1)
                _range(errors, f"{prefix}.von_mises_yield_stress", params.get("von_mises_yield_stress"), 1e3, 1e5)


def _range(errors: list[str], path: str, value: Any, low: float, high: float) -> None:
    if value is None:
        return
    try:
        number = float(value)
    except (TypeError, ValueError):
        errors.append(f"{path} must be numeric")
        return
    if not low <= number <= high:
        errors.append(f"{path}={number:g} is outside [{low:g}, {high:g}]")


def _check_mpm_time_step(errors: list[str], config: dict[str, Any]) -> None:
    scene = config.get("scene", {})
    if not isinstance(scene, dict):
        return
    sim_options = scene.get("sim_options", {})
    mpm_options = scene.get("mpm_options", {})
    if not isinstance(sim_options, dict) or not isinstance(mpm_options, dict):
        return

    try:
        dt = float(sim_options.get("dt"))
        substeps = int(sim_options.get("substeps"))
        grid_density = float(mpm_options.get("grid_density"))
    except (TypeError, ValueError):
        return
    if dt <= 0 or substeps <= 0 or grid_density <= 0:
        return

    substep_dt = dt / substeps
    suggested_dt = 0.02 / grid_density
    if substep_dt > suggested_dt:
        min_substeps = int(dt / suggested_dt) + 1
        errors.append(
            "scene.sim_options.dt / substeps is too large for MPM stability: "
            f"{substep_dt:.8g} > suggested {suggested_dt:.8g}. "
            f"Increase substeps to at least {min_substeps}, reduce dt, or lower grid_density."
        )


def _check_mpm_boundaries(errors: list[str], config: dict[str, Any]) -> None:
    mpm_entities = [
        (i, entity)
        for i, entity in enumerate(config.get("entities", []))
        if isinstance(entity, dict) and entity.get("material", {}).get("type") in MPM_MATERIALS
    ]
    mpm_emitters = {
        emitter.get("name")
        for emitter in config.get("emitters", [])
        if isinstance(emitter, dict) and emitter.get("material", {}).get("type") in MPM_MATERIALS
    }
    if not mpm_entities and not mpm_emitters:
        return

    bounds = _mpm_inner_bounds(config)
    if bounds is None:
        errors.append("scene.mpm_options.lower_bound, upper_bound, and positive grid_density are required for MPM scenes.")
        return
    inner_lower, inner_upper = bounds

    for i, entity in mpm_entities:
        aabb = _entity_aabb(entity)
        if aabb is None:
            continue
        lower, upper = aabb
        _check_aabb_inside(errors, f"entities[{i}] ({entity.get('name', 'unnamed')})", lower, upper, inner_lower, inner_upper)

    for i, action in enumerate(config.get("run", {}).get("actions", [])):
        if not isinstance(action, dict) or action.get("type") != "emit" or action.get("emitter") not in mpm_emitters:
            continue
        aabb = _emit_action_aabb(action, config)
        if aabb is None:
            continue
        lower, upper = aabb
        _check_aabb_inside(errors, f"run.actions[{i}] emit pos", lower, upper, inner_lower, inner_upper)


def _check_aabb_inside(
    errors: list[str],
    path: str,
    lower: list[float],
    upper: list[float],
    inner_lower: list[float],
    inner_upper: list[float],
) -> None:
    outside = any(lower[i] < inner_lower[i] or upper[i] > inner_upper[i] for i in range(3))
    if outside:
        errors.append(
            f"{path} is outside the padded MPM boundary. "
            f"entity min={_fmt_vec(lower)}, max={_fmt_vec(upper)}, "
            f"usable min={_fmt_vec(inner_lower)}, max={_fmt_vec(inner_upper)}. "
            "Move the entity inward, shrink it, or expand scene.mpm_options.lower_bound/upper_bound."
        )


def _mpm_inner_bounds(config: dict[str, Any]) -> tuple[list[float], list[float]] | None:
    mpm_options = config.get("scene", {}).get("mpm_options", {})
    if not isinstance(mpm_options, dict):
        return None
    lower = _vec3(mpm_options.get("lower_bound"))
    upper = _vec3(mpm_options.get("upper_bound"))
    if lower is None or upper is None:
        return None
    grid_density = _float_value(mpm_options.get("grid_density"), 0.0)
    if grid_density <= 0:
        return None
    padding = 3.0 / grid_density
    return ([item + padding for item in lower], [item - padding for item in upper])


def _entity_aabb(entity: dict[str, Any]) -> tuple[list[float], list[float]] | None:
    morph = entity.get("morph", {})
    if not isinstance(morph, dict):
        return None
    params = morph.get("params", {})
    if not isinstance(params, dict):
        return None
    morph_type = morph.get("type")

    if morph_type == "sphere":
        pos = _vec3(params.get("pos"))
        radius = _float_value(params.get("radius"), -1.0)
        if pos is None or radius < 0:
            return None
        return ([pos[i] - radius for i in range(3)], [pos[i] + radius for i in range(3)])

    if morph_type == "box":
        lower = _vec3(params.get("lower"))
        upper = _vec3(params.get("upper"))
        if lower is not None and upper is not None:
            return (lower, upper)
        pos = _vec3(params.get("pos"))
        size = _vec3(params.get("size"))
        if pos is None or size is None:
            return None
        half = [item / 2.0 for item in size]
        return ([pos[i] - half[i] for i in range(3)], [pos[i] + half[i] for i in range(3)])

    if morph_type == "cylinder":
        pos = _vec3(params.get("pos"))
        radius = _float_value(params.get("radius"), -1.0)
        height = _float_value(params.get("height"), -1.0)
        if pos is None or radius < 0 or height < 0:
            return None
        half_height = height / 2.0
        return (
            [pos[0] - radius, pos[1] - radius, pos[2] - half_height],
            [pos[0] + radius, pos[1] + radius, pos[2] + half_height],
        )

    return None


def _emit_action_aabb(action: dict[str, Any], config: dict[str, Any]) -> tuple[list[float], list[float]] | None:
    params = action.get("params", {})
    if not isinstance(params, dict):
        return None
    pos = _vec3(params.get("pos"))
    if pos is None:
        return None

    shape = params.get("droplet_shape", "circle")
    size = params.get("droplet_size", 0.0)
    direction = _unit_vec3(params.get("direction"))
    speed = _float_value(params.get("speed"), 1.0)
    droplet_length = _float_value(params.get("droplet_length"), speed * _sim_dt(config))

    if shape == "sphere":
        radius = _float_value(size) / 2.0
        extent = [radius, radius, radius]
    elif shape in {"circle", "square"}:
        lateral = _float_value(size) / 2.0
        half_length = droplet_length / 2.0
        extent = [lateral + abs(direction[i]) * half_length for i in range(3)]
    elif shape == "rectangle" and isinstance(size, (list, tuple)) and len(size) == 2:
        lateral = max(_float_value(size[0]), _float_value(size[1])) / 2.0
        half_length = droplet_length / 2.0
        extent = [lateral + abs(direction[i]) * half_length for i in range(3)]
    else:
        lateral = _float_value(size) / 2.0
        extent = [lateral, lateral, lateral]

    return ([pos[i] - extent[i] for i in range(3)], [pos[i] + extent[i] for i in range(3)])


def _vec3(value: Any) -> list[float] | None:
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        return None
    try:
        return [float(item) for item in value]
    except (TypeError, ValueError):
        return None


def _unit_vec3(value: Any, default: list[float] | None = None) -> list[float]:
    vec = _vec3(value)
    if vec is None:
        return default or [0.0, 0.0, -1.0]
    norm = math.sqrt(sum(item * item for item in vec))
    if norm <= 0.0:
        return default or [0.0, 0.0, -1.0]
    return [item / norm for item in vec]


def _float_value(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _int_value(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _sim_dt(config: dict[str, Any]) -> float:
    sim_options = config.get("scene", {}).get("sim_options", {})
    if not isinstance(sim_options, dict):
        return 0.004
    return _float_value(sim_options.get("dt"), 0.004)


def _fmt_vec(value: list[float]) -> str:
    return "[" + ", ".join(f"{item:.6g}" for item in value) + "]"
