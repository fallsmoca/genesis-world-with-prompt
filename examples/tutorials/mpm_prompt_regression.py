"""Run a 20-prompt regression suite for the MPM JSON DSL pipeline."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
RESULTS_ROOT = ROOT / "test_results"

SCENES = [
    ("soft_ball_drop", "a red soft elastic ball drops onto a rigid ground plane and bounces"),
    ("tennis_ball_throw", "a yellow MPM elastic tennis ball is thrown forward and upward, then bounces on the ground"),
    ("two_soft_balls_collide", "two soft rubber balls move toward each other and collide above a flat floor"),
    ("water_pour_box", "blue MPM liquid pours from above into a small rigid open box"),
    ("sand_pile", "a stream of tan MPM sand pours onto the ground and forms a small pile"),
    ("snowball_fall", "a white MPM snowball falls onto a rigid plane and deforms slightly"),
    ("clay_cube_drop", "a red elastoplastic clay cube falls onto the floor and dents"),
    ("jelly_cube_slide", "a green soft jelly cube starts with horizontal velocity and slides across a smooth floor"),
    ("liquid_splash_ball", "a small blue MPM liquid sphere falls and splashes near a rigid obstacle"),
    ("sand_on_soft_cube", "sand pours onto a soft elastic cube resting on the ground"),
    ("water_stream_plate", "a narrow water stream hits a tilted rigid plate and deflects downward"),
    ("three_colored_balls", "three small colored MPM elastic balls fall from different heights onto a plane"),
    ("soft_cylinder_roll", "a soft elastic cylinder starts with horizontal velocity and rolls across a floor"),
    ("liquid_into_bowl", "MPM liquid pours into a simple rigid bowl represented by a box container"),
    ("snow_pile_obstacle", "snow particles fall around a central rigid cylinder obstacle"),
    ("elastic_block_wall", "a soft elastic block is launched sideways into a rigid wall"),
    ("viscous_drop", "a viscous MPM liquid droplet slowly falls onto the floor"),
    ("sand_hourglass", "a thin stream of sand falls through a small opening between two rigid boxes"),
    ("bouncy_pair", "two bouncy elastic balls with initial velocities bounce and separate"),
    ("mixed_material_demo", "a soft elastic ball, a clay cube, and a sand stream interact in one simple scene"),
]


def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower())
    value = re.sub(r"_+", "_", value).strip("_")
    return value[:80] or "scene"


def run_cmd(cmd: list[str], *, cwd: Path, timeout: int) -> dict[str, Any]:
    start = time.time()
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT)
    try:
        proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
        return {
            "cmd": cmd,
            "returncode": proc.returncode,
            "duration_sec": round(time.time() - start, 3),
            "stdout": proc.stdout,
            "stderr": proc.stderr,
        }
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return {
            "cmd": cmd,
            "returncode": 124,
            "duration_sec": round(time.time() - start, 3),
            "stdout": stdout,
            "stderr": stderr + f"\nTimed out after {timeout} seconds.",
        }


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def prepare_for_batch(config: dict[str, Any], *, name: str, out_dir: Path, max_horizon: int) -> dict[str, Any]:
    config = json.loads(json.dumps(config))
    scene = config.setdefault("scene", {})
    if isinstance(scene, dict):
        scene["show_viewer"] = False

    run = config.setdefault("run", {})
    if isinstance(run, dict):
        horizon = int(run.get("horizon", max_horizon))
        run["horizon"] = max(1, min(horizon, max_horizon))
        run.setdefault("render_every", 1)

    output = config.setdefault("output", {})
    if not isinstance(output, dict):
        output = {}
        config["output"] = output
    output.update(
        {
            "dir": str(out_dir),
            "name": name,
            "fps": 60,
            "record_video": True,
            "save_final_rgb": True,
            "save_config": True,
            "render_every": 1,
        }
    )
    return config


def extract_saved_paths(stdout: str) -> dict[str, str]:
    paths: dict[str, str] = {}
    for line in stdout.splitlines():
        if line.startswith("Saved config JSON:"):
            paths["saved_config"] = line.split(":", 1)[1].strip()
        elif line.startswith("Saved video:"):
            paths["video"] = line.split(":", 1)[1].strip()
        elif line.startswith("Saved final RGB:"):
            paths["final_rgb"] = line.split(":", 1)[1].strip()
    return paths


def zh_status(record: dict[str, Any]) -> str:
    return "通过" if record.get("ok") else "失败"


def zh_notes(notes: str) -> str:
    translations = {
        "Generation or validation failed.": "生成或验证失败。",
        "Simulation failed or video was not created.": "模拟失败，或没有成功生成视频。",
        "Generated, validated, simulated, and saved video.": "已完成生成、验证、模拟，并保存视频。",
        "Generated, validated, simulated, and saved video after dropping renderer-dependent ordinary lights.": (
            "丢弃依赖特定渲染器的普通灯光后，已完成生成、验证、模拟，并保存视频。"
        ),
    }
    return translations.get(notes, notes)


def write_report(run_dir: Path, records: list[dict[str, Any]]) -> None:
    lines = [
        "# MPM Prompt 回归测试报告",
        "",
        f"运行目录：`{run_dir}`",
        f"生成时间：`{time.strftime('%Y-%m-%d %H:%M:%S')}`",
        "",
        "## 汇总",
        "",
        "| # | 场景 | 状态 | Prompt（原始场景描述） | JSON | 视频 | 最终 RGB | 备注 |",
        "|---:|---|---|---|---|---|---|---|",
    ]
    for record in records:
        status = zh_status(record)
        prompt = record["prompt"].replace("|", "\\|")
        json_path = record.get("run_json") or record.get("raw_json") or ""
        video = record.get("video", "")
        final_rgb = record.get("final_rgb", "")
        notes = zh_notes(record.get("notes", "")).replace("\n", "<br>").replace("|", "\\|")
        lines.append(
            f"| {record['index']} | `{record['slug']}` | {status} | {prompt} | `{json_path}` | `{video}` | `{final_rgb}` | {notes} |"
        )

    lines += ["", "## 详细日志", ""]
    for record in records:
        lines += [
            f"### {record['index']:02d}. {record['slug']}",
            "",
            f"Prompt（原始场景描述）：{record['prompt']}",
            "",
            f"状态：{zh_status(record)}",
            "",
            f"原始 JSON：`{record.get('raw_json', '')}`",
            f"运行 JSON：`{record.get('run_json', '')}`",
            f"视频：`{record.get('video', '')}`",
            f"最终 RGB：`{record.get('final_rgb', '')}`",
            "",
        ]
        if record.get("notes"):
            lines += ["备注：", "", zh_notes(record["notes"]), ""]
        if record.get("generate_stderr"):
            lines += ["生成阶段 stderr：", "", "```text", record["generate_stderr"][-4000:], "```", ""]
        if record.get("run_stderr"):
            lines += ["模拟阶段 stderr：", "", "```text", record["run_stderr"][-4000:], "```", ""]

    (run_dir / "regression_report.md").write_text("\n".join(lines), encoding="utf-8")
    jsonl_path = run_dir / "regression_records.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run MPM JSON prompt regression scenes.")
    parser.add_argument("--limit", type=int, default=len(SCENES), help="Number of scenes to run.")
    parser.add_argument("--start", type=int, default=0, help="Zero-based scene start index.")
    parser.add_argument("--run-dir", default=None, help="Output directory for this regression run.")
    parser.add_argument("--max-horizon", type=int, default=180, help="Clamp each generated scene horizon.")
    parser.add_argument("--timeout", type=int, default=900, help="Per-command timeout in seconds.")
    parser.add_argument("--generate-only", action="store_true", help="Generate and validate JSON but do not run videos.")
    args = parser.parse_args()

    stamp = time.strftime("%Y%m%d_%H%M%S")
    run_dir = Path(args.run_dir) if args.run_dir else RESULTS_ROOT / "prompt_regression" / stamp
    raw_dir = run_dir / "raw_json"
    json_dir = run_dir / "json"
    video_dir = run_dir / "videos"
    run_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)
    json_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    selected = SCENES[args.start : args.start + args.limit]
    records: list[dict[str, Any]] = []
    for offset, (slug, prompt) in enumerate(selected, start=args.start + 1):
        name = f"{offset:02d}_{slugify(slug)}"
        raw_json = raw_dir / f"{name}.json"
        run_json = json_dir / f"{name}.json"
        record: dict[str, Any] = {
            "index": offset,
            "slug": slug,
            "prompt": prompt,
            "raw_json": str(raw_json),
            "run_json": str(run_json),
        }

        print(f"[{offset:02d}] generating {slug}: {prompt}", flush=True)
        generate_cmd = [
            sys.executable,
            "examples/tutorials/mpm_json_generate.py",
            "--scene",
            prompt,
            "--output",
            str(raw_json),
        ]
        gen = run_cmd(generate_cmd, cwd=ROOT, timeout=args.timeout)
        record["generate_returncode"] = gen["returncode"]
        record["generate_duration_sec"] = gen["duration_sec"]
        record["generate_stdout"] = gen["stdout"]
        record["generate_stderr"] = gen["stderr"]
        if gen["returncode"] != 0:
            record["ok"] = False
            record["notes"] = "Generation or validation failed."
            records.append(record)
            write_report(run_dir, records)
            continue

        try:
            config = prepare_for_batch(load_json(raw_json), name=name, out_dir=video_dir, max_horizon=args.max_horizon)
            write_json(run_json, config)
        except Exception as exc:
            record["ok"] = False
            record["notes"] = f"Failed to prepare JSON for batch run: {exc}"
            records.append(record)
            write_report(run_dir, records)
            continue

        if args.generate_only:
            record["ok"] = True
            record["notes"] = "Generate-only mode; simulation not run."
            records.append(record)
            write_report(run_dir, records)
            continue

        print(f"[{offset:02d}] running {slug}", flush=True)
        run_cmd_args = [
            sys.executable,
            "examples/tutorials/mpm_json_runner.py",
            str(run_json),
            "-nv",
        ]
        run = run_cmd(run_cmd_args, cwd=ROOT, timeout=args.timeout)
        record["run_returncode"] = run["returncode"]
        record["run_duration_sec"] = run["duration_sec"]
        record["run_stdout"] = run["stdout"]
        record["run_stderr"] = run["stderr"]
        record.update(extract_saved_paths(run["stdout"]))
        record["video"] = record.get("video", str(video_dir / f"{name}.mp4"))
        record["final_rgb"] = record.get("final_rgb", str(video_dir / f"{name}_final.png"))
        record["ok"] = run["returncode"] == 0 and Path(record["video"]).exists()
        if not record["ok"]:
            record["notes"] = "Simulation failed or video was not created."
        else:
            record["notes"] = "Generated, validated, simulated, and saved video."
        records.append(record)
        write_report(run_dir, records)

    write_report(run_dir, records)
    passed = sum(1 for record in records if record.get("ok"))
    print(f"Completed {len(records)} scenes: {passed} passed, {len(records) - passed} failed.")
    print(f"Report: {run_dir / 'regression_report.md'}")


if __name__ == "__main__":
    main()
