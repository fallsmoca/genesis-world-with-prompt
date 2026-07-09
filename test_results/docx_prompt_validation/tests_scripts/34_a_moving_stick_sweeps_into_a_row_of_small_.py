"""Auto-generated Genesis scene: 34_a_moving_stick_sweeps_into_a_row_of_small_.mp4"""
import os
if os.name == "nt":
    os.environ["PYOPENGL_PLATFORM"] = "wgl"
    import subprocess as _sp
    _orig = _sp.Popen._get_handles
    def _fix(self, stdin, stdout, stderr):
        return _orig(self,
            stdin if stdin is not None else _sp.DEVNULL,
            stdout if stdout is not None else _sp.DEVNULL,
            stderr if stderr is not None else _sp.DEVNULL)
    _sp.Popen._get_handles = _fix

import genesis as gs

gs.init()

scene = gs.Scene(
    sim_options=gs.options.SimOptions(
        dt=0.002,
        substeps=4,
        gravity=(0, 0, -9.81),
    ),
    mpm_options=gs.options.MPMOptions(
        lower_bound=(-4.3, -4, -1),
        upper_bound=(4.6, 4, 6.8),
        grid_density=32,
    ),
    viewer_options=gs.options.ViewerOptions(
        camera_pos=(0.0, -5.0, 3.5),
        camera_lookat=(0.0, 0.0, 1.5),
        camera_fov=40,
    ),
    show_viewer=False,
)

scene.add_entity(gs.morphs.Plane(pos=(0, 0, 0), fixed=True), material=gs.materials.Rigid())
scene.add_entity(gs.morphs.Sphere(pos=(-0.3, 0, 0.8), radius=0.15, fixed=False), material=gs.materials.MPM.Elastic(E=80000, nu=0.3, rho=600), surface=gs.surfaces.Rough(color=(0.2, 0.5, 0.95, 1.0), vis_mode="particle"))
scene.add_entity(gs.morphs.Box(pos=(0, 0, 0.7), size=(1.0, 0.7, 0.08), fixed=True), material=gs.materials.Rigid())
scene.add_entity(gs.morphs.Box(pos=(0.6, 0, 0.45), size=(0.08, 0.9, 0.9), fixed=True), material=gs.materials.Rigid())


cam = scene.add_camera(
    res=(640, 480),
    pos=(0.0, -5.0, 3.5),
    lookat=(0.0, 0.0, 1.5),
    fov=40,
    GUI=False,
)

scene.build()

cam.start_recording()

horizon = int(0.3 / 0.002)
for step in range(horizon):

    scene.step()
    if step % 2 == 0:
        cam.render()

cam.stop_recording(save_to_filename="/mnt/hdd/gs_dev/genesis-world/test_results/docx_prompt_validation/tests_scripts/34_a_moving_stick_sweeps_into_a_row_of_small_.mp4", fps=24)
print("Saved: /mnt/hdd/gs_dev/genesis-world/test_results/docx_prompt_validation/tests_scripts/34_a_moving_stick_sweeps_into_a_row_of_small_.mp4")
