"""Autoregressive visual/physics tuner for MPM JSON regression outputs.

This script is intentionally lightweight: it does not require a VLM runtime.
It analyzes saved JSON configs, final RGB frames, and video file metadata, then
produces candidate JSON patches for the next simulation round. It also exports
VLM prompt files so the same loop can be upgraded to a real vision-language
judge when an API/runtime is available.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RUN_DIR = ROOT / "test_results" / "prompt_regression" / "run_20_long_smooth_f12"
DEFAULT_OUT_DIR = ROOT / "test_results" / "prompt_regression" / "vlm_autoreg_smooth_f12"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def deep_copy(data: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps(data))


def vector_norm(value: Any) -> float:
    if not isinstance(value, list):
        return 0.0
    try:
        return math.sqrt(sum(float(item) * float(item) for item in value))
    except (TypeError, ValueError):
        return 0.0


def scale_vector(value: Any, factor: float, max_norm: float) -> Any:
    if not isinstance(value, list) or not value:
        return value
    try:
        vec = [float(item) for item in value]
    except (TypeError, ValueError):
        return value
    norm = math.sqrt(sum(item * item for item in vec))
    if norm <= 0.0:
        return value
    if norm >= max_norm:
        return value
    factor = min(factor, max_norm / norm)
    return [round(item * factor, 4) for item in vec]


def get_run_video_stats(config: dict[str, Any], video_path: Path) -> dict[str, Any]:
    run = config.get("run", {}) if isinstance(config.get("run"), dict) else {}
    output = config.get("output", {}) if isinstance(config.get("output"), dict) else {}
    horizon = int(run.get("horizon", 0) or 0)
    render_every = int(output.get("render_every") or run.get("render_every") or 1)
    fps = float(output.get("fps", 0) or 0)
    frames = math.ceil(horizon / render_every) if horizon and render_every else 0
    duration = frames / fps if fps else 0.0
    size_kb = round(video_path.stat().st_size / 1024, 1) if video_path.exists() else 0.0
    return {
        "horizon": horizon,
        "render_every": render_every,
        "fps": fps,
        "expected_frames": frames,
        "expected_duration_sec": round(duration, 3),
        "video_size_kb": size_kb,
    }


def analyze_final_rgb(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"exists": False}

    image = Image.open(path).convert("RGB")
    arr = np.asarray(image).astype(np.float32)
    height, width = arr.shape[:2]

    border = np.concatenate(
        [
            arr[: max(1, height // 20), :, :].reshape(-1, 3),
            arr[-max(1, height // 20) :, :, :].reshape(-1, 3),
            arr[:, : max(1, width // 20), :].reshape(-1, 3),
            arr[:, -max(1, width // 20) :, :].reshape(-1, 3),
        ],
        axis=0,
    )
    background = np.median(border, axis=0)
    color_dist = np.linalg.norm(arr - background[None, None, :], axis=2)
    mask = color_dist > 28.0

    foreground_fraction = float(mask.mean())
    brightness = float(arr.mean() / 255.0)
    contrast = float(arr.std() / 255.0)

    if mask.any():
        ys, xs = np.nonzero(mask)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        center = [float(xs.mean() / width), float(ys.mean() / height)]
        bbox_area_fraction = float(((xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1)) / (width * height))
    else:
        bbox = None
        center = None
        bbox_area_fraction = 0.0

    return {
        "exists": True,
        "width": width,
        "height": height,
        "foreground_fraction": round(foreground_fraction, 5),
        "bbox_area_fraction": round(bbox_area_fraction, 5),
        "brightness": round(brightness, 5),
        "contrast": round(contrast, 5),
        "foreground_center": [round(center[0], 4), round(center[1], 4)] if center else None,
        "foreground_bbox": bbox,
    }


def classify_scene(name: str, config: dict[str, Any]) -> set[str]:
    text = name.lower() + " " + json.dumps(config, ensure_ascii=False).lower()
    tags: set[str] = set()
    has_emitters = bool(config.get("emitters"))
    run_actions = config.get("run", {}).get("actions", []) if isinstance(config.get("run"), dict) else []
    post_build = config.get("post_build", [])
    has_emit_actions = any(isinstance(action, dict) and action.get("type") == "emit" for action in run_actions)
    has_velocity_actions = any(
        isinstance(action, dict) and action.get("type") == "set_velocity"
        for action in list(run_actions if isinstance(run_actions, list) else [])
        + list(post_build if isinstance(post_build, list) else [])
    )
    if has_emitters or has_emit_actions:
        tags.add("emitter")
    if has_velocity_actions:
        tags.add("collision")
    for tag, words in {
        "collision": ["collide", "bounce", "wall", "thrown", "launched", "throw", "roll"],
        "granular": ["sand", "snow"],
        "liquid": ["liquid", "water", "viscous"],
        "closeup_needed": ["hourglass", "pile", "bowl", "box"],
    }.items():
        if any(word in text for word in words):
            tags.add(tag)
    return tags


def camera_entries(config: dict[str, Any]) -> list[dict[str, Any]]:
    entries = []
    for camera in config.get("cameras", []):
        if isinstance(camera, dict):
            entries.append(camera)
    viewer_options = config.get("scene", {}).get("viewer_options")
    if isinstance(viewer_options, dict):
        entries.append({"name": "__viewer_options__", "params": viewer_options})
    return entries


def get_camera_value(camera: dict[str, Any], key: str) -> Any:
    params = camera.get("params")
    if isinstance(params, dict) and key in params:
        return params[key]
    aliases = {"pos": "camera_pos", "lookat": "camera_lookat", "fov": "camera_fov"}
    return camera.get(key, camera.get(aliases.get(key, key)))


def set_camera_value(camera: dict[str, Any], key: str, value: Any) -> None:
    if camera.get("name") == "__viewer_options__":
        aliases = {"pos": "camera_pos", "lookat": "camera_lookat", "fov": "camera_fov"}
        camera["params"][aliases.get(key, key)] = value
        return
    params = camera.setdefault("params", {})
    if isinstance(params, dict):
        params[key] = value
    camera[key] = value


def move_camera_closer(config: dict[str, Any], factor: float = 0.72) -> list[str]:
    patches: list[str] = []
    for camera in camera_entries(config):
        pos = get_camera_value(camera, "pos")
        lookat = get_camera_value(camera, "lookat")
        fov = get_camera_value(camera, "fov")
        if isinstance(pos, list) and isinstance(lookat, list) and len(pos) == 3 and len(lookat) == 3:
            new_pos = [round(float(lookat[i]) + (float(pos[i]) - float(lookat[i])) * factor, 4) for i in range(3)]
            set_camera_value(camera, "pos", new_pos)
            patches.append(f"{camera.get('name', 'camera')}: camera pos {pos} -> {new_pos}")
        if isinstance(fov, (int, float)) and float(fov) > 30:
            new_fov = max(30, float(fov) - 5)
            set_camera_value(camera, "fov", new_fov)
            patches.append(f"{camera.get('name', 'camera')}: camera fov {fov} -> {new_fov}")
    return patches


def tune_emitters(config: dict[str, Any], *, size_factor: float = 1.2, speed_factor: float = 1.2) -> list[str]:
    patches: list[str] = []
    run = config.get("run", {})
    if not isinstance(run, dict):
        return patches
    horizon = int(run.get("horizon", 0) or 0)
    for action in run.get("actions", []):
        if not isinstance(action, dict) or action.get("type") != "emit":
            continue
        params = action.get("params")
        if not isinstance(params, dict):
            continue
        if isinstance(params.get("droplet_size"), (int, float)):
            old = float(params["droplet_size"])
            new = min(0.08, max(old, old * size_factor))
            params["droplet_size"] = round(new, 4)
            patches.append(f"{action.get('emitter')}: droplet_size {old} -> {new:.4f}")
        if isinstance(params.get("speed"), (int, float)):
            old = float(params["speed"])
            new = min(1.6, max(old, old * speed_factor))
            params["speed"] = round(new, 4)
            patches.append(f"{action.get('emitter')}: speed {old} -> {new:.4f}")
        if horizon and isinstance(action.get("stop"), int) and action["stop"] < horizon - 20:
            old = action["stop"]
            new = min(horizon - 20, old + 100)
            action["stop"] = new
            patches.append(f"{action.get('emitter')}: stop {old} -> {new}")
    return patches


def tune_velocities(config: dict[str, Any], factor: float = 1.35, max_norm: float = 3.5) -> list[str]:
    patches: list[str] = []
    for section in ("post_build", "run"):
        actions = config.get(section, [])
        if section == "run" and isinstance(config.get("run"), dict):
            actions = config["run"].get("actions", [])
        if not isinstance(actions, list):
            continue
        for action in actions:
            if not isinstance(action, dict) or action.get("type") != "set_velocity":
                continue
            if "value" in action:
                old = action["value"]
                new = scale_vector(old, factor, max_norm)
                action["value"] = new
                if new != old:
                    patches.append(f"{action.get('entity')}: set_velocity {old} -> {new}")
            if "vel" in action:
                old = action["vel"]
                new = scale_vector(old, factor, max_norm)
                action["vel"] = new
                if new != old:
                    patches.append(f"{action.get('entity')}: vel {old} -> {new}")
    return patches


def tune_duration(config: dict[str, Any], min_frames: int = 60) -> list[str]:
    patches: list[str] = []
    run = config.setdefault("run", {})
    output = config.setdefault("output", {})
    if not isinstance(run, dict) or not isinstance(output, dict):
        return patches
    render_every = int(output.get("render_every") or run.get("render_every") or 10)
    horizon = int(run.get("horizon", 0) or 0)
    target_horizon = min(900, max(horizon, min_frames * render_every))
    if target_horizon > horizon:
        run["horizon"] = target_horizon
        patches.append(f"run.horizon {horizon} -> {target_horizon}")
    if render_every > 10:
        run["render_every"] = 10
        output["render_every"] = 10
        patches.append(f"render_every {render_every} -> 10")
    return patches


def score_and_recommend(name: str, config: dict[str, Any], image_metrics: dict[str, Any], video_stats: dict[str, Any]) -> tuple[list[str], list[str]]:
    tags = classify_scene(name, config)
    reasons: list[str] = []
    recommendations: list[str] = []

    fg = float(image_metrics.get("foreground_fraction", 0.0) or 0.0)
    bbox_area = float(image_metrics.get("bbox_area_fraction", 0.0) or 0.0)
    center = image_metrics.get("foreground_center")
    duration = float(video_stats.get("expected_duration_sec", 0.0) or 0.0)
    frames = int(video_stats.get("expected_frames", 0) or 0)
    size_kb = float(video_stats.get("video_size_kb", 0.0) or 0.0)

    if fg < 0.018 or bbox_area < 0.025:
        reasons.append("final RGB 前景占比偏低，主体可能太小或相机太远")
        recommendations.append("拉近 output camera，减小 fov，必要时增大发射粒子尺寸或实体尺寸")
    if center and (center[0] < 0.25 or center[0] > 0.75 or center[1] < 0.18 or center[1] > 0.82):
        reasons.append(f"前景中心偏离画面中心：{center}")
        recommendations.append("调整 camera lookat 到主要交互区域")
    if frames < 48 or duration < 4.0:
        reasons.append(f"视频帧数/时长偏低：{frames} frames, {duration:.2f}s")
        recommendations.append("增加 horizon 或降低 render_every，保持 fps=12")
    if size_kb < 180:
        reasons.append(f"mp4 文件较小：{size_kb:.1f} KB，可能运动量/可见粒子较少")
        recommendations.append("增加初始速度、发射速度、发射持续时间，或拉近相机")
    if "emitter" in tags and size_kb < 300:
        reasons.append("发射器场景的视频体积偏低，粒子流可能不够明显")
        recommendations.append("提高 droplet_size/speed/stop，保证有足够粒子进入画面")
    if "collision" in tags and size_kb < 220:
        reasons.append("碰撞/弹跳类场景运动可见性偏弱")
        recommendations.append("提高 set_velocity，降低相机距离，确保碰撞发生在画面中心")
    if not reasons:
        reasons.append("自动指标没有发现明显问题")
        recommendations.append("保持当前初始设定，仅在需要更高画质时提升 grid_density 或分辨率")

    return reasons, recommendations


def build_candidate(name: str, config: dict[str, Any], reasons: list[str], image_metrics: dict[str, Any], video_stats: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    candidate = deep_copy(config)
    patches: list[str] = []
    text = " ".join(reasons).lower() + " " + name.lower()

    reason_text = " ".join(reasons)
    if "前景占比偏低" in reason_text or "文件较小" in reason_text or "中心偏离" in reason_text or "hourglass" in name:
        patches.extend(move_camera_closer(candidate, factor=0.72))
    if "发射器场景" in reason_text:
        patches.extend(tune_emitters(candidate, size_factor=1.25, speed_factor=1.2))
    if "碰撞" in reason_text:
        patches.extend(tune_velocities(candidate, factor=1.35, max_norm=3.5))
    if "视频帧数/时长偏低" in reason_text:
        patches.extend(tune_duration(candidate, min_frames=60))

    output = candidate.setdefault("output", {})
    if isinstance(output, dict):
        output["name"] = name + "_candidate"

    if not patches:
        patches.append("no JSON changes proposed")
    return candidate, patches


def write_vlm_prompt(path: Path, name: str, config_path: Path, final_rgb: Path, metrics: dict[str, Any], reasons: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = f"""你是一个用于 Genesis MPM JSON DSL 的视觉-物理评审模型。

请查看 final RGB 图像，并结合 JSON 初始设定，判断这个场景是否需要修正初始物理参数。重点检查：

1. 主体是否太小、太远、太暗或偏离画面中心。
2. 粒子/液体/沙/雪是否足够可见。
3. 弹跳、碰撞、滑动、倾倒等动作是否应该提高初始速度或延长 horizon。
4. camera pos/lookat/fov 是否需要调整。
5. emitter droplet_size/speed/stop/every 是否需要调整。
6. MPM bounds、初始高度、物体半径/尺寸是否合理。

场景：{name}
JSON 文件：{config_path}
final RGB：{final_rgb}

自动指标：
```json
{json.dumps(metrics, ensure_ascii=False, indent=2)}
```

规则模型初步判断：
{chr(10).join('- ' + item for item in reasons)}

请只输出 JSON：
{{
  "verdict": "keep|revise",
  "problems": ["..."],
  "patch_suggestions": [
    {{"path": "cameras[0].params.fov", "old": 40, "new": 35, "reason": "..."}}
  ],
  "next_prompt_rule": "..."
}}
"""
    path.write_text(text, encoding="utf-8")


def write_report(out_dir: Path, records: list[dict[str, Any]], model_status: str) -> None:
    lines = [
        "# VLM / 自回归物理初始参数修正实验报告",
        "",
        f"生成时间：`{time.strftime('%Y-%m-%d %H:%M:%S')}`",
        f"输出目录：`{out_dir}`",
        "",
        "## 实验目的",
        "",
        "本实验尝试在已有 20 个 MPM JSON DSL 视频结果上增加一个自回归修正环节：先看输出结果，再反过来修改下一轮 JSON 的初始物理参数、相机和视频设置。",
        "",
        "目标不是改 Genesis runner 的物理核心，而是判断 LLM 生成的初始设定是否足够好，并给出下一轮可执行的 JSON 候选。",
        "",
        "## 模型接入状态",
        "",
        model_status,
        "",
        "本轮实际运行的是一个轻量级视觉/物理规则评审器：读取 final RGB、视频文件大小和 JSON 参数，生成修正建议。同时为每个场景导出了可直接给 VLM 使用的 prompt 文件。",
        "",
        "## 判定指标",
        "",
        "- `foreground_fraction`：final RGB 中与边界背景颜色差异较大的像素比例，粗略衡量主体是否可见。",
        "- `bbox_area_fraction`：前景包围盒占画面比例，粗略衡量主体是否太小。",
        "- `video_size_kb`：mp4 文件大小，作为运动量/粒子可见性的弱代理。",
        "- `expected_frames` 和 `expected_duration_sec`：由 `horizon/render_every/fps` 推算出的视频帧数和播放时间。",
        "",
        "## 结果总表",
        "",
        "| # | 场景 | 前景占比 | bbox占比 | 帧数 | 时长 | mp4 KB | 结论 | 候选 JSON | VLM prompt |",
        "|---:|---|---:|---:|---:|---:|---:|---|---|---|",
    ]

    for idx, record in enumerate(records, start=1):
        metrics = record["image_metrics"]
        video = record["video_stats"]
        verdict = "建议修正" if record["needs_revision"] else "可保持"
        lines.append(
            "| "
            f"{idx} | `{record['name']}` | "
            f"{metrics.get('foreground_fraction', 0)} | "
            f"{metrics.get('bbox_area_fraction', 0)} | "
            f"{video.get('expected_frames', 0)} | "
            f"{video.get('expected_duration_sec', 0)} | "
            f"{video.get('video_size_kb', 0)} | "
            f"{verdict} | `{record['candidate_json']}` | `{record['vlm_prompt']}` |"
        )

    lines += ["", "## 场景级分析", ""]
    for idx, record in enumerate(records, start=1):
        lines += [
            f"### {idx:02d}. {record['name']}",
            "",
            f"原始 JSON：`{record['source_json']}`",
            f"final RGB：`{record['final_rgb']}`",
            f"候选 JSON：`{record['candidate_json']}`",
            "",
            "自动发现的问题：",
            "",
        ]
        lines += [f"- {item}" for item in record["reasons"]]
        lines += ["", "建议方向：", ""]
        lines += [f"- {item}" for item in record["recommendations"]]
        lines += ["", "已写入候选 JSON 的 patch：", ""]
        lines += [f"- {item}" for item in record["patches"]]
        lines += ["", "指标：", "", "```json", json.dumps({"image": record["image_metrics"], "video": record["video_stats"]}, indent=2, ensure_ascii=False), "```", ""]

    needs_revision = [record for record in records if record["needs_revision"]]
    lines += [
        "## 总结",
        "",
        f"- 共分析 `{len(records)}` 个场景。",
        f"- 自动规则认为 `{len(needs_revision)}` 个场景值得进入下一轮修正。",
        "- 当前最常见的问题不是 JSON 语法，而是视觉与物理初始设定：主体太小、相机太远、粒子流不够明显、碰撞速度偏弱或视频帧数偏少。",
        "- VLM 最适合接在这个环节：它不需要重新生成整个场景，只需要根据图像和 JSON 输出少量 patch。",
        "",
        "## 下一步建议",
        "",
        "1. 把 `vlm_prompts/` 里的 prompt 交给 Qwen-VL、GPT-4o/4.1 vision 或其他 VLM，要求只返回 JSON patch。",
        "2. 将 VLM patch 应用到 `candidate_json/`，再重跑一轮 20 个视频。",
        "3. 对比新旧 contact sheet、mp4 大小、前景占比和人工观感，确认哪些规则真的提升了物理可读性。",
        "4. 稳定后把高置信规则写回 `mpm_json_prompt.txt`，低置信规则保留在自回归修正器里。",
    ]

    (out_dir / "autoreg_physics_report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze MPM outputs and propose autoregressive JSON fixes.")
    parser.add_argument("--run-dir", type=Path, default=DEFAULT_RUN_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()

    run_dir = args.run_dir
    out_dir = args.out_dir
    videos_dir = run_dir / "videos"
    candidate_dir = out_dir / "candidate_json"
    candidate_video_dir = out_dir / "candidate_videos"
    prompt_dir = out_dir / "vlm_prompts"
    out_dir.mkdir(parents=True, exist_ok=True)
    candidate_dir.mkdir(parents=True, exist_ok=True)
    candidate_video_dir.mkdir(parents=True, exist_ok=True)
    prompt_dir.mkdir(parents=True, exist_ok=True)

    model_status = (
        "当前 Python 环境未安装 `openai` 包，也没有本地 VLM mp4/image 推理后端；因此本轮没有直接调用外部 VLM。"
        "脚本已导出 VLM prompt，可在有 Qwen-VL / GPT vision / 其他 VLM API 时接入。"
    )

    records: list[dict[str, Any]] = []
    for json_path in sorted(videos_dir.glob("*.json")):
        name = json_path.stem
        config = load_json(json_path)
        final_rgb = videos_dir / f"{name}_final.png"
        video_path = videos_dir / f"{name}.mp4"
        image_metrics = analyze_final_rgb(final_rgb)
        video_stats = get_run_video_stats(config, video_path)
        reasons, recommendations = score_and_recommend(name, config, image_metrics, video_stats)
        candidate, patches = build_candidate(name, config, reasons, image_metrics, video_stats)
        output = candidate.setdefault("output", {})
        if isinstance(output, dict):
            output["dir"] = str(candidate_video_dir)
            output["save_config"] = True
            output["record_video"] = True
            output["save_final_rgb"] = True
        candidate_path = candidate_dir / f"{name}_candidate.json"
        write_json(candidate_path, candidate)

        metrics = {"image_metrics": image_metrics, "video_stats": video_stats}
        vlm_prompt_path = prompt_dir / f"{name}_vlm_prompt.txt"
        write_vlm_prompt(vlm_prompt_path, name, json_path, final_rgb, metrics, reasons)

        needs_revision = not (len(reasons) == 1 and reasons[0] == "自动指标没有发现明显问题")
        records.append(
            {
                "name": name,
                "source_json": str(json_path),
                "final_rgb": str(final_rgb),
                "video": str(video_path),
                "candidate_json": str(candidate_path),
                "vlm_prompt": str(vlm_prompt_path),
                "image_metrics": image_metrics,
                "video_stats": video_stats,
                "reasons": reasons,
                "recommendations": recommendations,
                "patches": patches,
                "needs_revision": needs_revision,
            }
        )

    write_json(out_dir / "autoreg_records.json", {"records": records})
    write_report(out_dir, records, model_status)
    print(f"Wrote report: {out_dir / 'autoreg_physics_report.md'}")
    print(f"Wrote candidates: {candidate_dir}")
    print(f"Wrote VLM prompts: {prompt_dir}")


if __name__ == "__main__":
    main()
