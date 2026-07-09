"""Run docx prompt regression for the MPM JSON DSL and the older tests pipeline."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
GS_DEV = ROOT.parent
DOCX_PATH = GS_DEV / "物理场景_prompts整理.docx"
OUT_ROOT = ROOT / "test_results" / "docx_prompt_validation"
RUNNER = ROOT / "examples" / "tutorials" / "mpm_json_runner.py"
AGSIM_PYTHON = GS_DEV / "anaconda3" / "envs" / "agsim" / "bin" / "python"
VIDEO_HORIZON = 300
VIDEO_RENDER_EVERY = 3
VIDEO_FPS = 24
VIDEO_RES = [640, 480]


NORMALIZED_PROMPTS = [
    "A soft ball rolls down a fixed sloped ramp and continues onto the ground.",
    "A rolling ball travels in a straight line across a flat field.",
    "A soft rectangular book starts near the edge of a fixed table, slides off, and falls to the ground.",
    "A small soft block is gently pushed and slides forward across a smooth floor.",
    "A small soft block slides down a smooth fixed metal ramp.",
    "A soft ball falls from a high position toward the ground.",
    "A stream of colorful sand-like particles pours from a box into a rigid container and overflows.",
    "A rectangular soft cart-like block is pushed along a smooth aisle.",
    "A soft ball repeatedly impacts an elastic pad and rebounds.",
    "A vibrant elastic tennis ball is thrown forcefully toward the ground and bounces.",
    "A water-filled soft cube is squeezed by a descending rigid plate.",
    "A water-filled soft towel-like slab is squeezed by a descending rigid plate.",
    "An elastic balloon-like soft ball is pressed down by a descending rigid plate.",
    "A thin fixed needle presses into an inflated soft ball.",
    "A thin fixed pin presses into a liquid-filled soft ball.",
    "A soft elastic cylinder attached near a wall is stretched and released.",
    "A liquid stream pours from above into a rigid cup-shaped box.",
    "A white liquid stream pours into a darker liquid pool.",
    "Raindrop-like liquid particles fall into a shallow liquid pool.",
    "A soft balloon-like ball expands near a fixed hose represented by a cylinder.",
    "A clear liquid stream pours into another liquid pool.",
    "An orange liquid stream pours into a blue liquid pool.",
    "A liquid blob moves in zero gravity inside the MPM domain.",
    "A wet soft bar emits liquid sideways in an arc.",
    "Many small leaf-like soft particles are pushed in one direction by an invisible wind.",
    "A tennis ball hits the ground and bounces back up.",
    "A basketball-like ball is thrown against a fixed wall and bounces back.",
    "Two billiard-like soft balls collide.",
    "Two billiard-like balls collide on a fixed table and separate.",
    "A bowling ball rolls down a lane and hits a row of upright cylinders.",
    "Two tennis balls roll out from opposite pipes on a tabletop and move toward each other.",
    "A large ball rolls down a ramp and hits a smaller ball.",
    "Two toy-car-like soft blocks collide on a track.",
    "A moving stick sweeps into a row of small blocks on a fixed tabletop.",
]


def slugify(text: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "_", text.lower()).strip("_")
    return text[:64] or "scene"


def extract_docx_prompts(path: Path) -> list[dict[str, str]]:
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    rows: list[dict[str, str]] = []
    for table_idx, table in enumerate(root.findall(".//w:tbl", ns), 1):
        for row_idx, tr in enumerate(table.findall("./w:tr", ns), 1):
            cells = []
            for tc in tr.findall("./w:tc", ns):
                text = "".join(t.text or "" for t in tc.findall(".//w:t", ns)).strip()
                cells.append(text)
            if row_idx == 1 or len(cells) < 3:
                continue
            rows.append(
                {
                    "id": f"{len(rows) + 1:02d}",
                    "difficulty": cells[0],
                    "original_prompt": cells[1],
                    "source": cells[2],
                    "table": str(table_idx),
                }
            )
    return rows


def material(type_name: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": type_name, "params": params or {}}


def surface(type_name: str, color: list[float], vis_mode: str | None = None) -> dict[str, Any]:
    params: dict[str, Any] = {"color": color}
    if vis_mode:
        params["vis_mode"] = vis_mode
    return {"type": type_name, "params": params}


def morph(type_name: str, params: dict[str, Any]) -> dict[str, Any]:
    return {"type": type_name, "params": params}


def rigid_box(name: str, pos: list[float], size: list[float], *, fixed: bool = True, color=None, surface_type="default") -> dict:
    return {
        "name": name,
        "fixed": fixed,
        "morph": morph("box", {"pos": pos, "size": size, "fixed": fixed}),
        "material": material("rigid"),
        "surface": surface(surface_type, color or [0.55, 0.55, 0.55, 1.0], "visual"),
    }


def rigid_cylinder(name: str, pos: list[float], radius: float, height: float, *, fixed: bool = True, color=None) -> dict:
    return {
        "name": name,
        "fixed": fixed,
        "morph": morph("cylinder", {"pos": pos, "radius": radius, "height": height, "fixed": fixed}),
        "material": material("rigid"),
        "surface": surface("default", color or [0.6, 0.6, 0.6, 1.0], "visual"),
    }


def mpm_sphere(name: str, pos: list[float], radius: float, *, mat="mpm.elastic", color=None, params=None) -> dict:
    mat_params = params or {"E": 80000, "nu": 0.3, "rho": 600}
    return {
        "name": name,
        "morph": morph("sphere", {"pos": pos, "radius": radius}),
        "material": material(mat, mat_params),
        "surface": surface("rough", color or [0.9, 0.2, 0.2, 1.0], "particle"),
    }


def mpm_box(name: str, pos: list[float], size: list[float], *, mat="mpm.elastic", color=None, params=None) -> dict:
    mat_params = params or {"E": 70000, "nu": 0.3, "rho": 700}
    return {
        "name": name,
        "morph": morph("box", {"pos": pos, "size": size}),
        "material": material(mat, mat_params),
        "surface": surface("rough", color or [0.2, 0.5, 0.9, 1.0], "particle"),
    }


def base_config(name: str) -> dict[str, Any]:
    return {
        "init": {"backend": "gpu", "precision": "32", "logging_level": "info"},
        "scene": {
            "show_viewer": False,
            "sim_options": {"dt": 0.004, "substeps": 8, "gravity": [0.0, 0.0, -9.81]},
            "mpm_options": {"lower_bound": [-3.0, -3.0, -0.2], "upper_bound": [3.0, 3.0, 3.5], "grid_density": 32},
            "viewer_options": {"camera_pos": [2.7, 2.7, 1.8], "camera_lookat": [0.0, 0.0, 0.75], "camera_fov": 42},
            "vis_options": {"visualize_mpm_boundary": False, "rendered_envs_idx": [0]},
        },
        "entities": [
            {"name": "ground", "morph": morph("plane", {}), "material": material("rigid")},
        ],
        "emitters": [],
        "cameras": [
            {
                "name": "output_cam",
                "params": {"pos": [2.7, 2.7, 1.8], "lookat": [0.0, 0.0, 0.75], "fov": 42, "res": VIDEO_RES, "model": "pinhole"},
            }
        ],
        "lights": [],
        "build": {"n_envs": 0},
        "post_build": [],
        "run": {"horizon": VIDEO_HORIZON, "render_every": VIDEO_RENDER_EVERY, "actions": []},
        "output": {
            "dir": str(OUT_ROOT / "mpm_videos"),
            "name": name,
            "fps": VIDEO_FPS,
            "render_every": VIDEO_RENDER_EVERY,
            "record_video": True,
            "save_final_rgb": True,
            "save_config": True,
        },
    }


def add_ramp(config: dict, name="ramp") -> None:
    config["entities"].append(rigid_box(name, [-0.35, 0.0, 0.45], [1.3, 0.55, 0.08], color=[0.45, 0.45, 0.5, 1], surface_type="smooth"))
    config["entities"][-1]["morph"]["params"]["euler"] = [0, 22, 0]


def add_table(config: dict, top_z=0.75, size=(1.1, 0.75, 0.06), surface_type="smooth") -> None:
    config["entities"].append(rigid_box("table", [0, 0, top_z - size[2] / 2], list(size), color=[0.6, 0.42, 0.25, 1], surface_type=surface_type))
    config["entities"][-1]["top_z"] = top_z


def add_wall(config: dict, x=0.65) -> None:
    config["entities"].append(rigid_box("wall", [x, 0, 0.45], [0.06, 1.0, 0.9], color=[0.55, 0.55, 0.6, 1]))


def add_velocity(config: dict, entity: str, value: list[float]) -> None:
    config["post_build"].append({"type": "set_velocity", "entity": entity, "value": value})


def add_press_plate(config: dict, target_z=0.55) -> None:
    config["entities"].append(
        mpm_box(
            "press_plate",
            [0, 0, 1.0],
            [0.7, 0.7, 0.08],
            color=[0.7, 0.7, 0.75, 1],
            params={"E": 300000, "nu": 0.25, "rho": 1200},
        )
    )
    add_velocity(config, "press_plate", [0, 0, -0.9])


def add_emitter(config: dict, name: str, mat_type: str, color: list[float], *, pos=None, direction=None, speed=0.9, size=0.06, stop=150) -> None:
    config["emitters"].append(
        {
            "name": name,
            "material": material(mat_type, {"E": 50000, "nu": 0.3, "rho": 1000} if mat_type == "mpm.liquid" else {"E": 50000, "nu": 0.3, "rho": 1200, "friction_angle": 35}),
            "max_particles": 25000,
            "surface": surface("smooth" if mat_type == "mpm.liquid" else "rough", color, "particle"),
        }
    )
    config["run"]["actions"].append(
        {
            "type": "emit",
            "emitter": name,
            "params": {
                "droplet_shape": "circle",
                "droplet_size": size,
                "pos": pos or [0, 0, 1.35],
                "direction": direction or [0, 0, -1],
                "speed": speed,
            },
            "start": 0,
            "stop": stop,
            "every": 1,
        }
    )


def make_config(case_id: int, name: str) -> dict[str, Any]:
    cfg = base_config(name)
    idx = case_id
    if idx in {1, 5, 32}:
        add_ramp(cfg)
        cfg["entities"].append(mpm_sphere("ball", [-0.75, 0, 0.95], 0.12, color=[0.45, 0.45, 0.45, 1]))
        add_velocity(cfg, "ball", [1.2, 0, -0.2])
        if idx == 32:
            cfg["entities"].append(mpm_sphere("small_ball", [0.35, 0, 0.16], 0.09, color=[0.75, 0.75, 0.75, 1]))
    elif idx in {2, 4, 8, 25}:
        if idx == 25:
            for j in range(6):
                cfg["entities"].append(mpm_box(f"leaf_{j}", [-0.4 + j * 0.14, -0.05, 0.11], [0.12, 0.06, 0.05], color=[0.35, 0.6, 0.2, 1]))
                add_velocity(cfg, f"leaf_{j}", [1.2, 0.25 * ((j % 2) - 0.5), 0])
        elif idx == 2:
            cfg["entities"].append(mpm_sphere("ball", [-0.45, 0, 0.16], 0.14, color=[0.2, 0.5, 0.9, 1]))
            add_velocity(cfg, "ball", [1.0, 0, 0])
        else:
            cfg["entities"].append(mpm_box("block", [-0.45, 0, 0.13], [0.24, 0.18, 0.14], color=[0.2, 0.5, 0.9, 1]))
            add_velocity(cfg, "block", [1.0, 0, 0])
    elif idx == 3:
        add_table(cfg)
        cfg["entities"].append(mpm_box("book", [0.39, 0, 0.80], [0.26, 0.18, 0.04], mat="mpm.elastoplastic", color=[0.1, 0.3, 0.75, 1], params={"E": 500000, "nu": 0.3, "rho": 800}))
        cfg["entities"][-1]["support"] = {"entity": "table", "clearance": 0.02, "edge": "x+", "overhang": 0.04}
        add_velocity(cfg, "book", [1.4, 0, 0])
        cfg["run"]["horizon"] = 240
    elif idx == 6:
        cfg["entities"].append(mpm_sphere("falling_ball", [0, 0, 1.8], 0.16, color=[0.9, 0.9, 0.2, 1]))
    elif idx in {7, 17, 18, 19, 21, 22}:
        cfg["entities"].append(rigid_box("cup_floor", [0, 0, 0.06], [0.7, 0.55, 0.08], color=[0.6, 0.6, 0.65, 1]))
        if idx in {18, 19, 21, 22}:
            cfg["entities"].append(mpm_box("pool", [0, 0, 0.16], [0.55, 0.4, 0.08], mat="mpm.liquid", color=[0.2, 0.35, 0.8, 1], params={"E": 30000, "nu": 0.3, "rho": 1000, "viscous": False}))
        if idx == 7:
            add_emitter(cfg, "sand_stream", "mpm.sand", [0.85, 0.65, 0.25, 1], speed=0.8, size=0.06, stop=170)
        else:
            color = [0.25, 0.45, 1, 1] if idx != 22 else [1.0, 0.45, 0.1, 1]
            add_emitter(cfg, "liquid_stream", "mpm.liquid", color, speed=0.9, size=0.055, stop=160)
    elif idx in {9, 10, 26}:
        cfg["entities"].append(mpm_sphere("ball", [0, 0, 1.3], 0.16, color=[0.9, 0.85, 0.1, 1], params={"E": 180000, "nu": 0.3, "rho": 450}))
        add_velocity(cfg, "ball", [0.45 if idx == 10 else 0, 0, -1.4 if idx == 10 else 0])
        if idx == 9:
            cfg["entities"].append(mpm_box("elastic_pad", [0, 0, 0.12], [0.7, 0.7, 0.12], color=[0.1, 0.7, 0.35, 1], params={"E": 50000, "nu": 0.35, "rho": 700}))
    elif idx in {11, 12, 13}:
        size = [0.5, 0.35, 0.18] if idx != 13 else [0.28, 0.28, 0.28]
        if idx == 13:
            cfg["entities"].append(mpm_sphere("soft_body", [0, 0, 0.38], 0.18, color=[0.95, 0.25, 0.35, 1]))
        else:
            cfg["entities"].append(mpm_box("soft_body", [0, 0, 0.28], size, color=[0.2, 0.55, 0.9, 1], params={"E": 35000, "nu": 0.35, "rho": 900}))
        add_press_plate(cfg)
    elif idx in {14, 15}:
        cfg["entities"].append(mpm_sphere("target", [0, 0, 0.45], 0.2, mat="mpm.elastic" if idx == 14 else "mpm.liquid", color=[0.9, 0.2, 0.35, 1] if idx == 14 else [0.2, 0.45, 1, 1], params={"E": 50000, "nu": 0.35, "rho": 800} if idx == 14 else {"E": 30000, "nu": 0.3, "rho": 1000}))
        cfg["entities"].append(
            mpm_box(
                "pin",
                [0, 0, 0.95],
                [0.05, 0.05, 0.45],
                color=[0.85, 0.85, 0.88, 1],
                params={"E": 400000, "nu": 0.25, "rho": 1200},
            )
        )
        add_velocity(cfg, "pin", [0, 0, -0.9])
    elif idx == 16:
        cfg["entities"].append(rigid_box("wall", [-0.6, 0, 0.4], [0.08, 0.8, 0.8], color=[0.55, 0.55, 0.6, 1]))
        cfg["entities"].append(mpm_box("spring_bar", [-0.15, 0, 0.38], [0.55, 0.08, 0.08], color=[0.2, 0.8, 0.4, 1], params={"E": 150000, "nu": 0.3, "rho": 700}))
        add_velocity(cfg, "spring_bar", [1.0, 0, 0])
    elif idx == 20:
        add_table(cfg)
        cfg["entities"].append(rigid_cylinder("hose", [-0.35, 0, 0.9], 0.04, 0.45, color=[0.1, 0.1, 0.1, 1]))
        cfg["entities"].append(mpm_sphere("balloon", [0, 0, 0.93], 0.18, color=[0.02, 0.02, 0.04, 1], params={"E": 45000, "nu": 0.35, "rho": 500}))
    elif idx == 23:
        cfg["scene"]["sim_options"]["gravity"] = [0, 0, 0]
        cfg["entities"].append(mpm_sphere("liquid_blob", [-0.25, 0, 1.0], 0.22, mat="mpm.liquid", color=[0.2, 0.5, 1, 1], params={"E": 30000, "nu": 0.3, "rho": 1000}))
        add_velocity(cfg, "liquid_blob", [0.7, 0.25, 0.15])
    elif idx == 24:
        cfg["entities"].append(mpm_box("wet_bar", [-0.35, 0, 0.45], [0.55, 0.12, 0.12], color=[0.45, 0.45, 0.55, 1]))
        add_emitter(cfg, "spray", "mpm.liquid", [0.2, 0.5, 1, 1], pos=[-0.15, 0, 0.55], direction=[1, 0.35, 0.25], speed=1.2, size=0.045, stop=120)
    elif idx == 27:
        add_wall(cfg, x=0.65)
        cfg["entities"].append(mpm_sphere("ball", [-0.55, 0, 0.42], 0.16, color=[0.9, 0.45, 0.1, 1], params={"E": 180000, "nu": 0.3, "rho": 600}))
        add_velocity(cfg, "ball", [1.8, 0, 0])
    elif idx in {28, 29, 31}:
        if idx in {29, 31}:
            add_table(cfg)
        cfg["entities"].append(mpm_sphere("ball_a", [-0.45, 0, 0.18 if idx == 28 else 0.92], 0.12, color=[0.1, 0.4, 0.9, 1]))
        cfg["entities"].append(mpm_sphere("ball_b", [0.45, 0, 0.18 if idx == 28 else 0.92], 0.12, color=[0.95, 0.8, 0.1, 1]))
        add_velocity(cfg, "ball_a", [1.1, 0, 0])
        add_velocity(cfg, "ball_b", [-1.1, 0, 0])
    elif idx == 30:
        cfg["entities"].append(mpm_sphere("bowling_ball", [-0.75, 0, 0.18], 0.16, color=[0.08, 0.08, 0.1, 1], params={"E": 200000, "nu": 0.3, "rho": 1200}))
        add_velocity(cfg, "bowling_ball", [1.4, 0, 0])
        for j in range(4):
            cfg["entities"].append(rigid_cylinder(f"pin_{j}", [0.35 + 0.07 * (j % 2), -0.12 + 0.08 * j, 0.22], 0.035, 0.3, fixed=False, color=[0.95, 0.95, 0.9, 1]))
    elif idx == 33:
        cfg["entities"].append(mpm_box("car_a", [-0.45, -0.05, 0.12], [0.28, 0.16, 0.12], color=[0.9, 0.1, 0.1, 1]))
        cfg["entities"].append(mpm_box("car_b", [0.45, 0.05, 0.12], [0.28, 0.16, 0.12], color=[0.1, 0.2, 0.9, 1]))
        add_velocity(cfg, "car_a", [1.1, 0.05, 0])
        add_velocity(cfg, "car_b", [-0.8, -0.05, 0])
    elif idx == 34:
        add_table(cfg)
        cfg["entities"].append(mpm_box("stick", [-0.55, 0, 0.84], [0.45, 0.06, 0.06], color=[0.2, 0.2, 0.2, 1], params={"E": 250000, "nu": 0.25, "rho": 1000}))
        add_velocity(cfg, "stick", [1.4, 0, 0])
        for j in range(4):
            cfg["entities"].append(rigid_box(f"block_{j}", [-0.05 + 0.16 * j, 0, 0.86], [0.08, 0.08, 0.16], fixed=False, color=[0.8, 0.2 + 0.15 * j, 0.2, 1]))
    else:
        cfg["entities"].append(mpm_sphere("ball", [0, 0, 1.0], 0.15))
    cfg["run"]["horizon"] = max(int(cfg["run"].get("horizon", VIDEO_HORIZON)), VIDEO_HORIZON)
    cfg["run"]["render_every"] = VIDEO_RENDER_EVERY
    cfg["output"]["render_every"] = VIDEO_RENDER_EVERY
    cfg["output"]["fps"] = VIDEO_FPS
    return cfg


def make_tests_scene(case_id: int, filename: str) -> dict[str, Any]:
    objects = [
        {"id": "ground", "type": "Plane", "pos": [0, 0, 0], "material": "Rigid"},
    ]
    if case_id in {7, 17, 18, 19, 21, 22, 24}:
        objects.append({"id": "floor_box", "type": "Box", "pos": [0, 0, 0.05], "size": [0.7, 0.5, 0.1], "material": "Rigid", "fixed": True})
        emitters = [{"id": "stream", "pos": [0, 0, 1.2], "direction": [0, 0, -1], "fluid": "MPM.Liquid", "speed": 2.0}]
    else:
        emitters = []
        objects.append({"id": "ball", "type": "Sphere", "pos": [-0.3, 0, 0.8], "radius": 0.15, "material": "MPM.Elastic", "material_params": {"E": 80000, "nu": 0.3, "rho": 600}})
        if case_id in {3, 29, 31, 34}:
            objects.append({"id": "table", "type": "Box", "pos": [0, 0, 0.7], "size": [1.0, 0.7, 0.08], "material": "Rigid", "fixed": True})
        if case_id in {27, 34}:
            objects.append({"id": "wall", "type": "Box", "pos": [0.6, 0, 0.45], "size": [0.08, 0.9, 0.9], "material": "Rigid", "fixed": True})
    scene = {
        "objects": objects,
        "emitters": emitters,
        "simulation": {"dt": 0.005, "gravity": [0, 0, -9.81]},
        "camera": {"view": "corner"},
        "output": {"filename": filename},
    }
    return scene


def run_cmd(cmd: list[str], cwd: Path, timeout: int) -> dict[str, Any]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT)
    env["HOME"] = str(GS_DEV)
    env["XDG_CACHE_HOME"] = str(GS_DEV / ".cache_runtime")
    env["TI_CACHE_HOME"] = str(GS_DEV / ".cache_runtime")
    env["MPLCONFIGDIR"] = "/tmp/mplconfig"
    start = time.time()
    try:
        proc = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True, timeout=timeout)
        return {
            "returncode": proc.returncode,
            "duration_sec": round(time.time() - start, 2),
            "stdout_tail": proc.stdout[-2000:],
            "stderr_tail": proc.stderr[-4000:],
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "returncode": 124,
            "duration_sec": round(time.time() - start, 2),
            "stdout_tail": (exc.stdout or "")[-2000:] if isinstance(exc.stdout, str) else "",
            "stderr_tail": ((exc.stderr or "")[-4000:] if isinstance(exc.stderr, str) else "") + f"\nTimed out after {timeout}s",
        }


def validate_tests_scene(scene: dict[str, Any], output_dir: Path) -> dict[str, Any]:
    sys.path.insert(0, str(GS_DEV / "tests"))
    from src.scene_builder import scene_to_script, validate_scene

    errors = validate_scene(json.loads(json.dumps(scene)))
    if errors:
        return {"ok": False, "stage": "validate", "error": "; ".join(errors)}
    try:
        script = scene_to_script(json.loads(json.dumps(scene)), output_dir=str(output_dir))
    except Exception as exc:
        return {"ok": False, "stage": "script_build", "error": str(exc)}
    return {"ok": True, "stage": "script_build", "script_chars": len(script)}


def write_report(records: list[dict[str, Any]]) -> None:
    lines = [
        "# DOCX 物理场景 Prompt 验证报告",
        "",
        f"- 时间：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 输入文件：`{DOCX_PATH}`",
        f"- 输出目录：`{OUT_ROOT}`",
        f"- 场景数：{len(records)}",
        "",
        "## 总览",
        "",
    ]
    mpm_ok = sum(1 for r in records if r["mpm"]["ok"])
    tests_ok = sum(1 for r in records if r["tests"]["ok"])
    lines += [
        f"- MPM JSON DSL 跑通：{mpm_ok}/{len(records)}",
        f"- tests 旧管线 validate/script-build 跑通：{tests_ok}/{len(records)}",
        f"- 视频参数：`horizon={VIDEO_HORIZON}`, `render_every={VIDEO_RENDER_EVERY}`, `fps={VIDEO_FPS}`, `res={VIDEO_RES[0]}x{VIDEO_RES[1]}`",
        "",
        "## Prompt 与视频 Pair",
        "",
        "| ID | 难度 | 原始 Prompt | 归一化 Prompt | MPM 结果 | 视频 | tests 结果 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in records:
        video = r["mpm"].get("video")
        video_cell = f"`{video}`" if video else "-"
        mpm_cell = "OK" if r["mpm"]["ok"] else f"FAIL: {r['mpm'].get('error_stage', 'run')}"
        tests_cell = "OK" if r["tests"]["ok"] else f"FAIL: {r['tests'].get('stage')}"
        lines.append(
            f"| {r['id']} | {r['difficulty']} | {r['original_prompt']} | {r['normalized_prompt']} | {mpm_cell} | {video_cell} | {tests_cell} |"
        )
    lines += ["", "## 失败详情", ""]
    for r in records:
        if r["mpm"]["ok"] and r["tests"]["ok"]:
            continue
        lines.append(f"### {r['id']} {r['slug']}")
        if not r["mpm"]["ok"]:
            lines.append(f"- MPM: `{r['mpm'].get('error_stage')}`")
            lines.append("```")
            lines.append((r["mpm"].get("stderr_tail") or r["mpm"].get("error") or "")[-2000:])
            lines.append("```")
        if not r["tests"]["ok"]:
            lines.append(f"- tests: `{r['tests'].get('stage')}` {r['tests'].get('error', '')}")
        lines.append("")
    (OUT_ROOT / "docx_prompt_validation_report.md").write_text("\n".join(lines), encoding="utf-8")
    (OUT_ROOT / "records.json").write_text(json.dumps({"records": records}, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    (OUT_ROOT / "mpm_json").mkdir(exist_ok=True)
    (OUT_ROOT / "mpm_videos").mkdir(exist_ok=True)
    (OUT_ROOT / "tests_json").mkdir(exist_ok=True)
    rows = extract_docx_prompts(DOCX_PATH)
    if len(rows) != len(NORMALIZED_PROMPTS):
        raise RuntimeError(f"Prompt count mismatch: docx={len(rows)}, normalized={len(NORMALIZED_PROMPTS)}")

    records = []
    python = str(AGSIM_PYTHON if AGSIM_PYTHON.exists() else Path(sys.executable))
    for i, row in enumerate(rows, 1):
        slug = f"{i:02d}_{slugify(NORMALIZED_PROMPTS[i - 1])[:42]}"
        config = make_config(i, slug)
        config["metadata"] = {
            "original_prompt": row["original_prompt"],
            "normalized_prompt": NORMALIZED_PROMPTS[i - 1],
            "difficulty": row["difficulty"],
            "source": row["source"],
        }
        json_path = OUT_ROOT / "mpm_json" / f"{slug}.json"
        json_path.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")

        run = run_cmd([python, str(RUNNER), str(json_path)], cwd=ROOT, timeout=900)
        video_path = OUT_ROOT / "mpm_videos" / f"{slug}.mp4"
        mpm_result = {
            "ok": run["returncode"] == 0 and video_path.exists() and video_path.stat().st_size > 0,
            "json": str(json_path),
            "video": str(video_path) if video_path.exists() else None,
            **run,
        }
        if not mpm_result["ok"]:
            mpm_result["error_stage"] = "runner"

        tests_scene = make_tests_scene(i, slug)
        tests_json_path = OUT_ROOT / "tests_json" / f"{slug}.json"
        tests_json_path.write_text(json.dumps(tests_scene, indent=2, ensure_ascii=False), encoding="utf-8")
        tests_result = validate_tests_scene(tests_scene, OUT_ROOT / "tests_scripts")
        tests_result["json"] = str(tests_json_path)

        record = {
            **row,
            "slug": slug,
            "normalized_prompt": NORMALIZED_PROMPTS[i - 1],
            "mpm": mpm_result,
            "tests": tests_result,
        }
        records.append(record)
        write_report(records)
        print(f"[{i:02d}/{len(rows)}] {slug} mpm={mpm_result['ok']} tests={tests_result['ok']}")

    write_report(records)


if __name__ == "__main__":
    main()
